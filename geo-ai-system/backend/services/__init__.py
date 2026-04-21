"""
AI 平台服务模块
提供多平台 AI 客户端的统一管理
"""
from .base_client import BaseAIClient, AIClientFactory, FeedResult, QueryResult, FeedResultStatus, RateLimit
from .deepseek_client import DeepSeekClient
from .doubao_client import DoubaoClient
from .wenxin_client import WenxinClient
from .tongyi_client import TongyiClient
from .yuanbao_client import YuanbaoClient

# 注册所有平台客户端
AIClientFactory.register("deepseek", DeepSeekClient)
AIClientFactory.register("doubao", DoubaoClient)
AIClientFactory.register("wenxin", WenxinClient)
AIClientFactory.register("tongyi", TongyiClient)
AIClientFactory.register("yuanbao", YuanbaoClient)

__all__ = [
    "BaseAIClient",
    "AIClientFactory",
    "FeedResult",
    "QueryResult",
    "FeedResultStatus",
    "RateLimit",
    "DeepSeekClient",
    "DoubaoClient",
    "WenxinClient",
    "TongyiClient",
    "YuanbaoClient",
]
