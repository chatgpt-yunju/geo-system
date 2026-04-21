"""
数据报表 API
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from datetime import datetime, date

router = APIRouter()


class ReportCreate(BaseModel):
    """创建报表"""
    enterprise_id: int = Field(..., description="企业ID")
    report_type: str = Field(..., description="类型: daily/weekly/monthly")
    start_date: date = Field(..., description="开始日期")
    end_date: date = Field(..., description="结束日期")


class ReportResponse(BaseModel):
    """报表响应"""
    id: int
    enterprise_id: int
    report_type: str
    start_date: date
    end_date: date
    total_keywords: int
    top3_keywords: int
    top10_keywords: int
    total_exposure: int
    avg_rank: Optional[float]
    created_at: datetime


# 模拟数据
reports_db = []


@router.post("", response_model=ReportResponse, status_code=201)
async def create_report(report: ReportCreate):
    """生成报表"""
    new_report = {
        "id": len(reports_db) + 1,
        **report.dict(),
        "total_keywords": 15,
        "top3_keywords": 5,
        "top10_keywords": 12,
        "total_exposure": 12580,
        "avg_rank": 4.2,
        "created_at": datetime.utcnow()
    }
    reports_db.append(new_report)
    return new_report


@router.get("", response_model=List[ReportResponse])
async def list_reports(
    enterprise_id: Optional[int] = None,
    report_type: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """获取报表列表"""
    result = reports_db
    if enterprise_id:
        result = [r for r in result if r["enterprise_id"] == enterprise_id]
    if report_type:
        result = [r for r in result if r["report_type"] == report_type]
    return result[skip:skip + limit]


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(report_id: int = Path(..., ge=1)):
    """获取报表详情"""
    for report in reports_db:
        if report["id"] == report_id:
            return report
    raise HTTPException(status_code=404, detail="报表不存在")


@router.get("/{report_id}/detail")
async def get_report_detail(report_id: int = Path(..., ge=1)):
    """获取详细报表数据"""
    return {
        "report_id": report_id,
        "platform_breakdown": {
            "deepseek": {
                "total_exposure": 3560,
                "avg_rank": 3.2,
                "growth": "+15%"
            },
            "doubao": {
                "total_exposure": 2890,
                "avg_rank": 4.8,
                "growth": "+8%"
            },
            "wenxin": {
                "total_exposure": 3120,
                "avg_rank": 3.9,
                "growth": "+12%"
            },
            "tongyi": {
                "total_exposure": 1250,
                "avg_rank": 5.1,
                "growth": "+5%"
            },
            "yuanbao": {
                "total_exposure": 1760,
                "avg_rank": 4.5,
                "growth": "+10%"
            }
        },
        "keyword_performance": [
            {"keyword": "AI营销", "rank": 2, "exposure": 2500},
            {"keyword": "智能客服", "rank": 3, "exposure": 1800},
            {"keyword": "数据分析", "rank": 5, "exposure": 1500}
        ]
    }


@router.get("/{report_id}/export")
async def export_report(
    report_id: int = Path(..., ge=1),
    format: str = Query("pdf", description="导出格式: pdf/excel")
):
    """导出报表"""
    return {
        "report_id": report_id,
        "format": format,
        "download_url": f"/api/v1/reports/{report_id}/download?format={format}",
        "message": "报表生成中，请稍后下载"
    }
