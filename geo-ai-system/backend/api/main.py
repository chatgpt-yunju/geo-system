"""
FastAPI 主应用入口
AI GEO 系统 RESTful API
"""
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import os

from .routers import enterprises, keywords, tasks, platforms, reports, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时执行
    print("AI GEO 系统启动中...")
    yield
    # 关闭时执行
    print("AI GEO 系统关闭中...")


# 创建 FastAPI 应用
app = FastAPI(
    title="AI GEO 系统 API",
    description="AI 搜索推荐优化系统后端 API",
    version="1.0.0",
    lifespan=lifespan
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境需要限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 安全认证配置
security = HTTPBearer()


async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """验证 JWT Token"""
    # 简化实现，实际需要验证 JWT
    if credentials.credentials != "test-token":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证令牌"
        )
    return credentials.credentials


# 注册路由
app.include_router(
    enterprises.router,
    prefix="/api/v1/enterprises",
    tags=["企业管理"]
)

app.include_router(
    keywords.router,
    prefix="/api/v1/keywords",
    tags=["关键词管理"]
)

app.include_router(
    tasks.router,
    prefix="/api/v1/tasks",
    tags=["任务管理"]
)

app.include_router(
    platforms.router,
    prefix="/api/v1/platforms",
    tags=["平台配置"]
)

app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["数据报表"]
)

app.include_router(
    dashboard.router,
    prefix="/api/v1/dashboard",
    tags=["数据看板"]
)


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "AI GEO 系统 API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/api/v1/status")
async def system_status():
    """系统状态"""
    return {
        "version": "1.0.0",
        "api_version": "v1",
        "status": "operational",
        "supported_platforms": [
            "deepseek",
            "doubao",
            "wenxin",
            "tongyi",
            "yuanbao"
        ]
    }
