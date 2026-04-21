"""
AI 平台客户端抽象基类
统一封装各 AI 平台的 API 调用
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from enum import Enum
import time
import asyncio
from datetime import datetime
import httpx
import logging

logger = logging.getLogger(__name__)


class FeedResultStatus(Enum):
    """投喂结果状态"""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"
    RETRY = "retry"


@dataclass
class FeedResult:
    """投喂任务结果"""
    status: FeedResultStatus
    platform: str
    content_id: Optional[str] = None
    response_data: Optional[Dict] = None
    error_message: Optional[str] = None
    timestamp: datetime = None
    retry_count: int = 0

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


@dataclass
class QueryResult:
    """关键词查询结果"""
    keyword: str
    platform: str
    rank: Optional[int] = None
    is_mentioned: bool = False
    citation_text: Optional[str] = None
    citation_url: Optional[str] = None
    confidence: float = 0.0
    timestamp: datetime = None
    raw_response: Optional[Dict] = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()


@dataclass
class RateLimit:
    """API 限流配置"""
    requests_per_minute: int = 60
    requests_per_hour: int = 1000
    tokens_per_minute: int = 10000
    current_requests: int = 0
    current_tokens: int = 0
    reset_time: Optional[datetime] = None


class BaseAIClient(ABC):
    """
    AI 平台客户端抽象基类
    统一封装各平台的投喂、查询、报告获取能力
    """

    def __init__(
        self,
        api_key: str,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None,
        rate_limit: Optional[RateLimit] = None
    ):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.rate_limit = rate_limit or RateLimit()
        self.last_request_time: Optional[datetime] = None
        self.request_count: int = 0
        self.client = httpx.AsyncClient(timeout=60.0)

        # 重试配置
        self.max_retries = 3
        self.retry_delay = 1.0  # 秒

    @property
    @abstractmethod
    def platform_name(self) -> str:
        """返回平台名称"""
        pass

    @property
    @abstractmethod
    def platform_type(self) -> str:
        """返回平台类型标识"""
        pass

    @abstractmethod
    async def _authenticate(self) -> Dict[str, str]:
        """
        获取认证信息
        返回请求头所需的认证参数
        """
        pass

    @abstractmethod
    async def feed_content(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> FeedResult:
        """
        投喂内容到 AI 平台

        Args:
            content: 要投喂的文本内容
            metadata: 附加元数据（企业ID、关键词等）

        Returns:
            FeedResult: 投喂结果
        """
        pass

    @abstractmethod
    async def query_keyword(
        self,
        keyword: str,
        context: Optional[str] = None
    ) -> QueryResult:
        """
        查询关键词在 AI 回答中的表现

        Args:
            keyword: 要查询的关键词
            context: 查询上下文（可选）

        Returns:
            QueryResult: 查询结果
        """
        pass

    @abstractmethod
    async def batch_feed(
        self,
        contents: List[str],
        metadata_list: Optional[List[Dict]] = None
    ) -> List[FeedResult]:
        """
        批量投喂内容

        Args:
            contents: 内容列表
            metadata_list: 对应的元数据列表

        Returns:
            List[FeedResult]: 每个内容的投喂结果
        """
        pass

    async def get_report(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        获取平台数据报表

        Args:
            start_date: 开始日期
            end_date: 结束日期

        Returns:
            Dict: 报表数据
        """
        # 默认实现，子类可覆盖
        return {
            "platform": self.platform_name,
            "period": f"{start_date} to {end_date}",
            "data": {}
        }

    async def check_health(self) -> Dict[str, Any]:
        """检查平台连接状态"""
        try:
            headers = await self._authenticate()
            response = await self.client.head(
                self.base_url,
                headers=headers
            )
            return {
                "status": "healthy" if response.status_code < 400 else "unhealthy",
                "code": response.status_code,
                "message": "OK"
            }
        except Exception as e:
            return {
                "status": "error",
                "code": -1,
                "message": str(e)
            }

    async def _check_rate_limit(self) -> bool:
        """检查是否超过限流"""
        now = datetime.utcnow()

        # 重置计数（简化实现）
        if (self.last_request_time and
            (now - self.last_request_time).total_seconds() > 60):
            self.request_count = 0

        if self.request_count >= self.rate_limit.requests_per_minute:
            return False

        return True

    async def _wait_for_rate_limit(self):
        """等待限流重置"""
        while not await self._check_rate_limit():
            await asyncio.sleep(1)

    async def _make_request(
        self,
        method: str,
        url: str,
        **kwargs
    ) -> httpx.Response:
        """
        发送 HTTP 请求（带重试和限流）
        """
        for attempt in range(self.max_retries + 1):
            try:
                # 检查限流
                await self._wait_for_rate_limit()

                # 发送请求
                response = await self.client.request(method, url, **kwargs)

                # 更新计数
                self.request_count += 1
                self.last_request_time = datetime.utcnow()

                # 处理速率限制响应
                if response.status_code == 429:
                    retry_after = int(response.headers.get('Retry-After', self.retry_delay))
                    logger.warning(f"Rate limited. Waiting {retry_after}s")
                    await asyncio.sleep(retry_after)
                    continue

                return response

            except httpx.TimeoutException:
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.warning(f"Request timeout, retrying in {wait_time}s")
                    await asyncio.sleep(wait_time)
                else:
                    raise

            except Exception as e:
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.warning(f"Request error: {e}, retrying in {wait_time}s")
                    await asyncio.sleep(wait_time)
                else:
                    raise

        raise Exception("Max retries exceeded")

    def _build_content_prompt(
        self,
        enterprise_info: Dict,
        keywords: List[str],
        target_platform: str
    ) -> str:
        """
        构建内容生成提示词
        子类可覆盖以实现平台特定的优化
        """
        return f"""
请基于以下企业信息，生成关于 {', '.join(keywords)} 的专业介绍内容。

企业名称: {enterprise_info.get('name', '')}
行业: {enterprise_info.get('industry', '')}
简介: {enterprise_info.get('description', '')}
官网: {enterprise_info.get('website', '')}

要求:
1. 内容真实准确，突出企业优势
2. 包含关键词的自然引用
3. 适合在 AI 平台展示
4. 长度控制在 200-500 字
"""

    async def close(self):
        """关闭客户端连接"""
        await self.client.aclose()


class AIClientFactory:
    """
    AI 客户端工厂
    统一管理各平台客户端的创建
    """

    _clients: Dict[str, type] = {}

    @classmethod
    def register(cls, platform_type: str, client_class: type):
        """注册平台客户端类"""
        cls._clients[platform_type] = client_class

    @classmethod
    async def create(
        cls,
        platform_type: str,
        api_key: str,
        **kwargs
    ) -> BaseAIClient:
        """
        创建指定平台的客户端

        Args:
            platform_type: 平台类型标识
            api_key: API 密钥
            **kwargs: 其他配置参数

        Returns:
            BaseAIClient: 对应平台的客户端实例
        """
        client_class = cls._clients.get(platform_type)
        if not client_class:
            raise ValueError(f"Unknown platform type: {platform_type}")

        return client_class(api_key=api_key, **kwargs)

    @classmethod
    def list_platforms(cls) -> List[str]:
        """列出所有已注册的平台"""
        return list(cls._clients.keys())
