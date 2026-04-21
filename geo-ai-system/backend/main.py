"""
Geo AI System - 主入口文件
一个基于地理空间数据的智能分析系统
"""
import uvicorn
from core.config import settings
import api.main

if __name__ == "__main__":
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )