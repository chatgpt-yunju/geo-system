"""
关键词管理 API
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter()


class KeywordCreate(BaseModel):
    """创建关键词请求"""
    enterprise_id: int = Field(..., description="企业ID")
    keyword: str = Field(..., min_length=1, max_length=200, description="关键词")
    keyword_type: str = Field("product", description="类型: brand/product/industry")
    priority: int = Field(2, ge=1, le=4, description="优先级 1-4")
    platforms: List[str] = Field(default=[], description="目标平台列表")
    target_rank: int = Field(1, ge=1, description="目标排名")


class KeywordUpdate(BaseModel):
    """更新关键词请求"""
    keyword: Optional[str] = Field(None, max_length=200)
    keyword_type: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=4)
    platforms: Optional[List[str]] = None
    target_rank: Optional[int] = Field(None, ge=1)
    status: Optional[str] = None


class KeywordResponse(BaseModel):
    """关键词响应"""
    id: int
    enterprise_id: int
    keyword: str
    keyword_type: str
    priority: int
    platforms: List[str]
    target_rank: int
    current_rank: Optional[int]
    search_volume: Optional[int]
    status: str
    created_at: datetime
    updated_at: datetime


# 模拟数据
keywords_db = []


@router.post("", response_model=KeywordResponse, status_code=201)
async def create_keyword(keyword: KeywordCreate):
    """创建关键词"""
    new_keyword = {
        "id": len(keywords_db) + 1,
        **keyword.dict(),
        "current_rank": None,
        "search_volume": None,
        "status": "active",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    keywords_db.append(new_keyword)
    return new_keyword


@router.get("", response_model=List[KeywordResponse])
async def list_keywords(
    enterprise_id: Optional[int] = None,
    status: Optional[str] = None,
    priority: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """获取关键词列表"""
    result = keywords_db

    if enterprise_id:
        result = [k for k in result if k["enterprise_id"] == enterprise_id]

    if status:
        result = [k for k in result if k["status"] == status]

    if priority:
        result = [k for k in result if k["priority"] == priority]

    return result[skip:skip + limit]


@router.get("/{keyword_id}", response_model=KeywordResponse)
async def get_keyword(keyword_id: int = Path(..., ge=1)):
    """获取关键词详情"""
    for keyword in keywords_db:
        if keyword["id"] == keyword_id:
            return keyword
    raise HTTPException(status_code=404, detail="关键词不存在")


@router.put("/{keyword_id}", response_model=KeywordResponse)
async def update_keyword(
    keyword_update: KeywordUpdate,
    keyword_id: int = Path(..., ge=1)
):
    """更新关键词"""
    for keyword in keywords_db:
        if keyword["id"] == keyword_id:
            update_data = keyword_update.dict(exclude_unset=True)
            for key, value in update_data.items():
                keyword[key] = value
            keyword["updated_at"] = datetime.utcnow()
            return keyword
    raise HTTPException(status_code=404, detail="关键词不存在")


@router.delete("/{keyword_id}")
async def delete_keyword(keyword_id: int = Path(..., ge=1)):
    """删除关键词"""
    for i, keyword in enumerate(keywords_db):
        if keyword["id"] == keyword_id:
            keywords_db.pop(i)
            return {"message": "关键词已删除"}
    raise HTTPException(status_code=404, detail="关键词不存在")


@router.get("/{keyword_id}/rankings")
async def get_keyword_rankings(
    keyword_id: int = Path(..., ge=1),
    days: int = Query(30, ge=1, le=90)
):
    """获取关键词排名趋势"""
    return {
        "keyword_id": keyword_id,
        "period_days": days,
        "platforms": {
            "deepseek": {
                "current_rank": 3,
                "trend": [5, 4, 3, 3, 2, 3, 3][:days]
            },
            "doubao": {
                "current_rank": 5,
                "trend": [8, 7, 6, 5, 5, 5, 4][:days]
            },
            "wenxin": {
                "current_rank": 4,
                "trend": [3, 3, 4, 4, 4, 4, 4][:days]
            }
        }
    }
