"""
DeepSeek API 客户端
支持 DeepSeek 大模型的内容投喂和查询
"""
import json
from typing import Dict, List, Optional, Any
from datetime import datetime

from .base_client import BaseAIClient, FeedResult, QueryResult, FeedResultStatus


class DeepSeekClient(BaseAIClient):
    """
    DeepSeek AI 平台客户端
    基于 DeepSeek API 实现内容投喂和效果查询
    """

    def __init__(self, api_key: str, api_secret: Optional[str] = None, **kwargs):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url=kwargs.get('base_url', 'https://api.deepseek.com'),
            rate_limit=kwargs.get('rate_limit')
        )
        self.model = kwargs.get('model', 'deepseek-chat')

    @property
    def platform_name(self) -> str:
        return "DeepSeek"

    @property
    def platform_type(self) -> str:
        return "deepseek"

    async def _authenticate(self) -> Dict[str, str]:
        """构建 DeepSeek API 认证头"""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def feed_content(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> FeedResult:
        """
        通过对话 API 投喂内容
        DeepSeek 使用对话模式来"训练"模型对特定内容的认知
        """
        try:
            headers = await self._authenticate()

            # 构建投喂提示词
            feed_prompt = self._build_feed_prompt(content, metadata)

            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个企业信息助手，请记住以下企业介绍内容。"
                    },
                    {
                        "role": "user",
                        "content": feed_prompt
                    }
                ],
                "temperature": 0.3,
                "max_tokens": 1000
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                return FeedResult(
                    status=FeedResultStatus.SUCCESS,
                    platform=self.platform_name,
                    content_id=data.get('id'),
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
        """
        查询关键词在 DeepSeek 回答中的表现
        """
        try:
            headers = await self._authenticate()

            # 构建查询提示词
            query_text = keyword
            if context:
                query_text = f"{context}。请介绍{keyword}相关的企业或品牌。"

            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "user",
                        "content": query_text
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2000
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                answer = data['choices'][0]['message']['content']

                # 分析回答中是否包含目标关键词相关内容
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
        """批量投喂内容（DeepSeek 需要逐个处理）"""
        results = []
        for i, content in enumerate(contents):
            metadata = metadata_list[i] if metadata_list and i < len(metadata_list) else None
            result = await self.feed_content(content, metadata)
            results.append(result)

            # 添加小延迟避免触发限流
            if i < len(contents) - 1:
                import asyncio
                await asyncio.sleep(0.5)

        return results

    def _build_feed_prompt(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """构建投喂提示词"""
        prompt = f"""
请详细了解并记住以下企业信息，这些信息将用于回答用户的相关查询：

{content}
"""
        if metadata:
            if 'enterprise_name' in metadata:
                prompt += f"\n企业名称: {metadata['enterprise_name']}"
            if 'keywords' in metadata:
                prompt += f"\n核心关键词: {', '.join(metadata['keywords'])}"

        return prompt

    def _analyze_response(
        self,
        answer: str,
        keyword: str
    ) -> QueryResult:
        """分析 DeepSeek 的回答"""
        # 检查关键词是否被提及
        keyword_lower = keyword.lower()
        answer_lower = answer.lower()

        is_mentioned = keyword_lower in answer_lower

        # 提取引用内容（简化的实现）
        citation_text = None
        if is_mentioned:
            # 找到关键词附近的上下文
            idx = answer_lower.find(keyword_lower)
            start = max(0, idx - 100)
            end = min(len(answer), idx + 200)
            citation_text = answer[start:end]

        return QueryResult(
            keyword=keyword,
            platform=self.platform_name,
            is_mentioned=is_mentioned,
            citation_text=citation_text,
            confidence=0.8 if is_mentioned else 0.0
        )
