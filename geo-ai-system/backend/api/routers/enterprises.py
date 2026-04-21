"""
企业管理 API
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter()


class EnterpriseCreate(BaseModel):
    """创建企业请求"""
    name: str = Field(..., min_length=1, max_length=200, description="企业名称")
    industry: Optional[str] = Field(None, max_length=100, description="所属行业")
    description: Optional[str] = Field(None, description="企业简介")
    website: Optional[str] = Field(None, max_length=500, description="官网网址")
    contact_name: Optional[str] = Field(None, max_length=100, description="联系人")
    contact_phone: Optional[str] = Field(None, max_length=50, description="联系电话")
    contact_email: Optional[str] = Field(None, max_length=200, description="联系邮箱")


class EnterpriseUpdate(BaseModel):
    """更新企业请求"""
    name: Optional[str] = Field(None, max_length=200)
    industry: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    website: Optional[str] = Field(None, max_length=500)
    contact_name: Optional[str] = Field(None, max_length=100)
    contact_phone: Optional[str] = Field(None, max_length=50)
    contact_email: Optional[str] = Field(None, max_length=200)
    status: Optional[bool] = Field(None, description="启用状态")


class EnterpriseResponse(BaseModel):
    """企业响应"""
    id: int
    name: str
    industry: Optional[str]
    description: Optional[str]
    website: Optional[str]
    contact_name: Optional[str]
    contact_phone: Optional[str]
    contact_email: Optional[str]
    logo_url: Optional[str]
    status: bool
    created_at: datetime
    updated_at: datetime


# 模拟数据存储
enterprises_db = []


@router.post("", response_model=EnterpriseResponse, status_code=201)
async def create_enterprise(enterprise: EnterpriseCreate):
    """创建企业"""
    new_enterprise = {
        "id": len(enterprises_db) + 1,
        **enterprise.dict(),
        "logo_url": None,
        "status": True,
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow()
    }
    enterprises_db.append(new_enterprise)
    return new_enterprise


@router.get("", response_model=List[EnterpriseResponse])
async def list_enterprises(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[bool] = None,
    keyword: Optional[str] = None
):
    """获取企业列表"""
    result = enterprises_db

    if status is not None:
        result = [e for e in result if e["status"] == status]

    if keyword:
        result = [e for e in result if keyword.lower() in e["name"].lower()]

    return result[skip:skip + limit]


@router.get("/{enterprise_id}", response_model=EnterpriseResponse)
async def get_enterprise(enterprise_id: int = Path(..., ge=1)):
    """获取企业详情"""
    for enterprise in enterprises_db:
        if enterprise["id"] == enterprise_id:
            return enterprise
    raise HTTPException(status_code=404, detail="企业不存在")


@router.put("/{enterprise_id}", response_model=EnterpriseResponse)
async def update_enterprise(
    enterprise_update: EnterpriseUpdate,
    enterprise_id: int = Path(..., ge=1)
):
    """更新企业信息"""
    for enterprise in enterprises_db:
        if enterprise["id"] == enterprise_id:
            update_data = enterprise_update.dict(exclude_unset=True)
            for key, value in update_data.items():
                enterprise[key] = value
            enterprise["updated_at"] = datetime.utcnow()
            return enterprise
    raise HTTPException(status_code=404, detail="企业不存在")


@router.delete("/{enterprise_id}")
async def delete_enterprise(enterprise_id: int = Path(..., ge=1)):
    """删除企业"""
    for i, enterprise in enumerate(enterprises_db):
        if enterprise["id"] == enterprise_id:
            enterprises_db.pop(i)
            return {"message": "企业已删除"}
    raise HTTPException(status_code=404, detail="企业不存在")


@router.get("/{enterprise_id}/stats")
async def get_enterprise_stats(enterprise_id: int = Path(..., ge=1)):
    """获取企业统计数据"""
    # 模拟统计数据
    return {
        "enterprise_id": enterprise_id,
        "total_keywords": 15,
        "active_tasks": 3,
        "total_exposure": 12580,
        "avg_rank": 4.2,
        "platforms": {
            "deepseek": {"rank": 3, "exposure": 3560},
            "doubao": {"rank": 5, "exposure": 2890},
            "wenxin": {"rank": 4, "exposure": 3120},
            "tongyi": {"rank": 2, "exposure": 1250},
            "yuanbao": {"rank": 6, "exposure": 1760}
        }
    }
