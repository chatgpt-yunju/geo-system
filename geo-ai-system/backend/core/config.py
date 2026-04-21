"""
应用配置管理
"""
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    # 数据库
    DATABASE_URL: str = "mysql+aiomysql://root:root123@localhost:3306/geo_system"
    REDIS_URL: str = "redis://localhost:6379/0"

    # 应用
    SECRET_KEY: str = "your-secret-key-here"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # AI 配置
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# 全局配置实例
settings = Settings()