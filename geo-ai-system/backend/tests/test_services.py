"""
AI 平台服务测试
"""
import pytest
import asyncio
from unittest.mock import Mock, patch

from services.base_client import AIClientFactory, FeedResult, FeedResultStatus
from services.deepseek_client import DeepSeekClient
from services.doubao_client import DoubaoClient


class TestAIClientFactory:
    """测试 AI 客户端工厂"""

    def test_register_platform(self):
        """测试注册平台"""
        mock_client = Mock()
        AIClientFactory.register("test_platform", mock_client)
        assert "test_platform" in AIClientFactory.list_platforms()


class TestDeepSeekClient:
    """测试 DeepSeek 客户端"""

    @pytest.fixture
    def client(self):
        return DeepSeekClient(api_key="test_key")

    @pytest.mark.asyncio
    async def test_platform_name(self, client):
        """测试平台名称"""
        assert client.platform_name == "DeepSeek"

    @pytest.mark.asyncio
    async def test_platform_type(self, client):
        """测试平台类型"""
        assert client.platform_type == "deepseek"


class TestDoubaoClient:
    """测试豆包客户端"""

    @pytest.fixture
    def client(self):
        return DoubaoClient(api_key="test_key")

    @pytest.mark.asyncio
    async def test_platform_name(self, client):
        """测试平台名称"""
        assert client.platform_name == "豆包"


class TestFeedResult:
    """测试投喂结果"""

    def test_feed_result_creation(self):
        """测试创建投喂结果"""
        result = FeedResult(
            status=FeedResultStatus.SUCCESS,
            platform="DeepSeek",
            content_id="12345"
        )
        assert result.status == FeedResultStatus.SUCCESS
        assert result.platform == "DeepSeek"
        assert result.content_id == "12345"
