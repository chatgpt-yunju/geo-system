"""
数据看板 API
"""
from typing import Dict, List
from fastapi import APIRouter
from datetime import datetime, timedelta

router = APIRouter()


@router.get("/overview")
async def get_overview():
    """获取数据总览"""
    return {
        "total_enterprises": 25,
        "total_keywords": 156,
        "active_tasks": 8,
        "total_exposure_24h": 4580,
        "period_comparison": {
            "exposure_change": "+18.5%",
            "rank_improvement": "+2.3",
            "new_mentions": 45
        },
        "platform_distribution": {
            "deepseek": {"percentage": 28, "exposure": 1282},
            "doubao": {"percentage": 22, "exposure": 1008},
            "wenxin": {"percentage": 24, "exposure": 1099},
            "tongyi": {"percentage": 14, "exposure": 641},
            "yuanbao": {"percentage": 12, "exposure": 550}
        }
    }


@router.get("/trends")
async def get_trends(days: int = 30):
    """获取趋势数据"""
    dates = []
    for i in range(days):
        dates.append((datetime.utcnow() - timedelta(days=days-i-1)).strftime("%Y-%m-%d"))

    return {
        "dates": dates,
        "exposure_trend": [3200, 3350, 3100, 3600, 3800, 4100, 4580][:days],
        "rank_trend": [5.2, 5.0, 4.8, 4.5, 4.3, 4.0, 3.8][:days],
        "platform_trends": {
            "deepseek": [800, 900, 950, 1100, 1200, 1250, 1282][:days],
            "doubao": [600, 650, 700, 800, 900, 950, 1008][:days],
            "wenxin": [700, 750, 800, 900, 1000, 1050, 1099][:days]
        }
    }


@router.get("/realtime")
async def get_realtime_data():
    """获取实时数据"""
    return {
        "last_update": datetime.utcnow().isoformat(),
        "active_feeding_tasks": 3,
        "pending_validation": 5,
        "success_rate": 94.5,
        "queue_length": 12,
        "recent_activities": [
            {
                "type": "feed",
                "enterprise": "示例科技",
                "platform": "deepseek",
                "status": "success",
                "time": "2分钟前"
            },
            {
                "type": "validate",
                "enterprise": "示例科技",
                "platform": "doubao",
                "status": "success",
                "time": "5分钟前"
            }
        ]
    }


@router.get("/alerts")
async def get_alerts():
    """获取系统告警"""
    return {
        "alerts": [
            {
                "level": "warning",
                "message": "deepseek API 响应延迟升高",
                "time": "10分钟前",
                "acknowledged": False
            },
            {
                "level": "info",
                "message": "3个关键词排名进入前3",
                "time": "30分钟前",
                "acknowledged": True
            }
        ],
        "unacknowledged_count": 1
    }


@router.get("/ranking-distribution")
async def get_ranking_distribution():
    """获取排名分布"""
    return {
        "ranking_distribution": {
            "top3": {
                "count": 45,
                "percentage": 28.8,
                "label": "前3名"
            },
            "top10": {
                "count": 78,
                "percentage": 50.0,
                "label": "4-10名"
            },
            "top20": {
                "count": 22,
                "percentage": 14.1,
                "label": "11-20名"
            },
            "not_ranked": {
                "count": 11,
                "percentage": 7.1,
                "label": "未排名"
            }
        }
    }
