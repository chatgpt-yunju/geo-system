"""
任务管理 API
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from datetime import datetime

router = APIRouter()


class TaskCreate(BaseModel):
    """创建任务请求"""
    enterprise_id: int = Field(..., description="企业ID")
    platform_id: int = Field(..., description="平台ID")
    task_type: str = Field("feed", description="类型: feed/validate/optimize")
    name: str = Field(..., max_length=200, description="任务名称")
    description: Optional[str] = Field(None, description="任务描述")
    content_template: Optional[str] = Field(None, description="内容模板")
    scheduled_at: Optional[datetime] = Field(None, description="计划执行时间")


class TaskResponse(BaseModel):
    """任务响应"""
    id: int
    enterprise_id: int
    platform_id: int
    task_type: str
    name: str
    description: Optional[str]
    status: str
    progress: float
    total_items: int
    completed_items: int
    failed_items: int
    scheduled_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime


# 模拟数据
tasks_db = []


@router.post("", response_model=TaskResponse, status_code=201)
async def create_task(task: TaskCreate):
    """创建任务"""
    new_task = {
        "id": len(tasks_db) + 1,
        **task.dict(),
        "status": "pending",
        "progress": 0.0,
        "total_items": 0,
        "completed_items": 0,
        "failed_items": 0,
        "started_at": None,
        "completed_at": None,
        "created_at": datetime.utcnow()
    }
    tasks_db.append(new_task)
    return new_task


@router.get("", response_model=List[TaskResponse])
async def list_tasks(
    enterprise_id: Optional[int] = None,
    status: Optional[str] = None,
    task_type: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """获取任务列表"""
    result = tasks_db

    if enterprise_id:
        result = [t for t in result if t["enterprise_id"] == enterprise_id]

    if status:
        result = [t for t in result if t["status"] == status]

    if task_type:
        result = [t for t in result if t["task_type"] == task_type]

    return result[skip:skip + limit]


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int = Path(..., ge=1)):
    """获取任务详情"""
    for task in tasks_db:
        if task["id"] == task_id:
            return task
    raise HTTPException(status_code=404, detail="任务不存在")


@router.post("/{task_id}/execute")
async def execute_task(task_id: int = Path(..., ge=1)):
    """立即执行任务"""
    for task in tasks_db:
        if task["id"] == task_id:
            task["status"] = "running"
            task["started_at"] = datetime.utcnow()
            return {"message": "任务已开始执行", "task_id": task_id}
    raise HTTPException(status_code=404, detail="任务不存在")


@router.post("/{task_id}/cancel")
async def cancel_task(task_id: int = Path(..., ge=1)):
    """取消任务"""
    for task in tasks_db:
        if task["id"] == task_id:
            if task["status"] in ["pending", "running"]:
                task["status"] = "cancelled"
                return {"message": "任务已取消", "task_id": task_id}
            raise HTTPException(status_code=400, detail="任务无法取消")
    raise HTTPException(status_code=404, detail="任务不存在")


@router.get("/{task_id}/logs")
async def get_task_logs(
    task_id: int = Path(..., ge=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100)
):
    """获取任务日志"""
    return {
        "task_id": task_id,
        "logs": [
            {
                "level": "info",
                "message": "任务创建成功",
                "timestamp": datetime.utcnow().isoformat()
            },
            {
                "level": "info",
                "message": "开始执行内容投喂",
                "timestamp": datetime.utcnow().isoformat()
            }
        ][skip:skip + limit]
    }
