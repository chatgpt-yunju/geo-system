"""
腾讯元宝 API 客户端
支持腾讯混元大模型
"""
from typing import Dict, List, Optional, Any
import json

from .base_client import BaseAIClient, FeedResult, QueryResult, FeedResultStatus


class YuanbaoClient(BaseAIClient):
    """
    腾讯元宝 AI 平台客户端
    基于腾讯混元大模型 API
    """

    def __init__(self, api_key: str, api_secret: Optional[str] = None, **kwargs):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url=kwargs.get('base_url', 'https://hunyuan.tencentcloudapi.com'),
            rate_limit=kwargs.get('rate_limit')
        )
        # 腾讯云需要使用签名机制

    @property
    def platform_name(self) -> str:
        return "腾讯元宝"

    @property
    def platform_type(self) -> str:
        return "yuanbao"

    async def _authenticate(self) -> Dict[str, str]:
        """
        构建腾讯云 API 认证头
        腾讯云使用签名认证机制
        """
        import hmac
        import hashlib
        import time
        from datetime import datetime

        # 腾讯云签名参数
        service = "hunyuan"
        host = "hunyuan.tencentcloudapi.com"
        action = "ChatCompletions"
        version = "2023-09-01"
        region = "ap-guangzhou"
        timestamp = int(time.time())

        # 构建规范请求（简化版）
        date = datetime.utcfromtimestamp(timestamp).strftime('%Y-%m-%d')

        # 简化实现：返回基础头信息
        # 实际实现需要完整的签名流程
        return {
            "X-TC-Action": action,
            "X-TC-Version": version,
            "X-TC-Timestamp": str(timestamp),
            "X-TC-Region": region,
            "Content-Type": "application/json",
            "Host": host
        }

    async def feed_content(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> FeedResult:
        """投喂内容到腾讯元宝"""
        try:
            headers = await self._authenticate()

            feed_prompt = self._build_feed_prompt(content, metadata)

            # 腾讯混元 API 格式
            payload = {
                "Model": "hunyuan-pro",
                "Messages": [
                    {
                        "Role": "user",
                        "Content": feed_prompt
                    }
                ],
                "Temperature": 0.3,
                "MaxTokens": 2000
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                return FeedResult(
                    status=FeedResultStatus.SUCCESS,
                    platform=self.platform_name,
                    content_id=data.get('Response', {}).get('Id'),
                    response_data=data
                )
            else:
                return FeedResult(
                    status=FeedResultStatus.FAILED,
                    platform=self.platform_name,
                    error_message=f"API error: {response.status_code} - {response.text}"
                )

        except Exception as e:
            return FeedResult(
                status=FeedResultStatus.FAILED,
                platform=self.platform_name,
                error_message=str(e)
            )

    async def query_keyword(
        self,
        keyword: str,
        context: Optional[str] = None
    ) -> QueryResult:
        """查询关键词在元宝中的表现"""
        try:
            headers = await self._authenticate()

            query_text = keyword
            if context:
                query_text = f"{context}。请介绍{keyword}相关企业。"

            payload = {
                "Model": "hunyuan-pro",
                "Messages": [
                    {"Role": "user", "Content": query_text}
                ],
                "Temperature": 0.7,
                "MaxTokens": 2000
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                answer = data.get('Response', {}).get('Choices', [{}])[0].get('Message', {}).get('Content', '')

                result = self._analyze_response(answer, keyword)
                result.raw_response = data
                return result
            else:
                return QueryResult(
                    keyword=keyword,
                    platform=self.platform_name,
                    is_mentioned=False,
                    error_message=f"API error: {response.status_code}"
                )

        except Exception as e:
            return QueryResult(
                keyword=keyword,
                platform=self.platform_name,
                is_mentioned=False,
                error_message=str(e)
            )

    async def batch_feed(
        self,
        contents: List[str],
        metadata_list: Optional[List[Dict]] = None
    ) -> List[FeedResult]:
        """批量投喂"""
        results = []
        for i, content in enumerate(contents):
            metadata = metadata_list[i] if metadata_list and i < len(metadata_list) else None
            result = await self.feed_content(content, metadata)
            results.append(result)

            import asyncio
            await asyncio.sleep(0.5)

        return results

    def _build_feed_prompt(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """构建投喂提示词"""
        prompt = f"""请将以下内容作为企业知识背景，供后续回答问题时参考：

{content}

在回答相关问题时，请准确引用上述信息。"""

        return prompt

    def _analyze_response(self, answer: str, keyword: str) -> QueryResult:
        """分析回答"""
        keyword_lower = keyword.lower()
        answer_lower = answer.lower()

        is_mentioned = keyword_lower in answer_lower

        citation_text = None
        if is_mentioned:
            idx = answer_lower.find(keyword_lower)
            start = max(0, idx - 100)
            end = min(len(answer), idx + 200)
            citation_text = answer[start:end]

        return QueryResult(
            keyword=keyword,
            platform=self.platform_name,
            is_mentioned=is_mentioned,
            citation_text=citation_text,
            confidence=0.75 if is_mentioned else 0.0
        )
