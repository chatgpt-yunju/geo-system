"""
平台配置 API
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Path
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter()


class PlatformCreate(BaseModel):
    """创建平台配置"""
    name: str = Field(..., max_length=100, description="平台名称")
    platform_type: str = Field(..., description="类型: deepseek/doubao/wenxin/tongyi/yuanbao")
    api_base_url: Optional[str] = Field(None, max_length=500)
    api_key: str = Field(..., description="API Key (将被加密存储)")
    rate_limit: int = Field(100, description="每分钟请求限制")


class PlatformUpdate(BaseModel):
    """更新平台配置"""
    name: Optional[str] = Field(None, max_length=100)
    api_base_url: Optional[str] = Field(None, max_length=500)
    api_key: Optional[str] = Field(None)
    rate_limit: Optional[int] = None
    status: Optional[bool] = None


class PlatformResponse(BaseModel):
    """平台响应"""
    id: int
    name: str
    platform_type: str
    api_base_url: Optional[str]
    rate_limit: int
    status: bool
    created_at: datetime


# 模拟数据
platforms_db = []


@router.post("", response_model=PlatformResponse, status_code=201)
async def create_platform(platform: PlatformCreate):
    """创建平台配置"""
    new_platform = {
        "id": len(platforms_db) + 1,
        "name": platform.name,
        "platform_type": platform.platform_type,
        "api_base_url": platform.api_base_url,
        "rate_limit": platform.rate_limit,
        "status": True,
        "created_at": datetime.utcnow()
    }
    platforms_db.append(new_platform)
    return new_platform


@router.get("", response_model=List[PlatformResponse])
async def list_platforms(status: Optional[bool] = None):
    """获取平台列表"""
    result = platforms_db
    if status is not None:
        result = [p for p in result if p["status"] == status]
    return result


@router.get("/{platform_id}", response_model=PlatformResponse)
async def get_platform(platform_id: int = Path(..., ge=1)):
    """获取平台详情"""
    for platform in platforms_db:
        if platform["id"] == platform_id:
            return platform
    raise HTTPException(status_code=404, detail="平台不存在")


@router.put("/{platform_id}", response_model=PlatformResponse)
async def update_platform(
    platform_update: PlatformUpdate,
    platform_id: int = Path(..., ge=1)
):
    """更新平台配置"""
    for platform in platforms_db:
        if platform["id"] == platform_id:
            update_data = platform_update.dict(exclude_unset=True)
            for key, value in update_data.items():
                platform[key] = value
            return platform
    raise HTTPException(status_code=404, detail="平台不存在")


@router.post("/{platform_id}/test")
async def test_platform_connection(platform_id: int = Path(..., ge=1)):
    """测试平台连接"""
    # 模拟连接测试
    return {
        "platform_id": platform_id,
        "status": "connected",
        "response_time_ms": 120,
        "message": "连接成功"
    }
