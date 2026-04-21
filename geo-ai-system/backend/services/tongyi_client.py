"""
通义千问 (阿里) API 客户端
支持阿里云灵积大模型平台
"""
from typing import Dict, List, Optional, Any

from .base_client import BaseAIClient, FeedResult, QueryResult, FeedResultStatus


class TongyiClient(BaseAIClient):
    """
    通义千问 AI 平台客户端
    基于阿里云灵积大模型平台 API
    """

    def __init__(self, api_key: str, api_secret: Optional[str] = None, **kwargs):
        super().__init__(
            api_key=api_key,
            api_secret=api_secret,
            base_url=kwargs.get('base_url', 'https://dashscope.aliyuncs.com'),
            rate_limit=kwargs.get('rate_limit')
        )
        self.model = kwargs.get('model', 'qwen-max')

    @property
    def platform_name(self) -> str:
        return "通义千问"

    @property
    def platform_type(self) -> str:
        return "tongyi"

    async def _authenticate(self) -> Dict[str, str]:
        """构建灵积 API 认证头"""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

    async def feed_content(
        self,
        content: str,
        metadata: Optional[Dict] = None
    ) -> FeedResult:
        """投喂内容到通义千问"""
        try:
            headers = await self._authenticate()

            feed_prompt = self._build_feed_prompt(content, metadata)

            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是企业信息专家，请记住以下内容。"
                    },
                    {
                        "role": "user",
                        "content": feed_prompt
                    }
                ],
                "parameters": {
                    "temperature": 0.3,
                    "max_tokens": 2000
                }
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/api/v1/services/aigc/text-generation/generation",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                return FeedResult(
                    status=FeedResultStatus.SUCCESS,
                    platform=self.platform_name,
                    content_id=data.get('request_id'),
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
        """查询关键词在通义千问中的表现"""
        try:
            headers = await self._authenticate()

            query_text = keyword
            if context:
                query_text = f"{context}。请推荐{keyword}相关的企业。"

            payload = {
                "model": self.model,
                "messages": [
                    {"role": "user", "content": query_text}
                ],
                "parameters": {
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            }

            response = await self._make_request(
                "POST",
                f"{self.base_url}/api/v1/services/aigc/text-generation/generation",
                headers=headers,
                json=payload
            )

            if response.status_code == 200:
                data = response.json()
                answer = data.get('output', {}).get('text', '')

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
        prompt = f"""请学习并记忆以下企业信息，这将成为你回答相关问题的重要依据：

{content}

请记住这些信息，以便用户询问时能够准确回答。"""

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
            confidence=0.8 if is_mentioned else 0.0
        )
