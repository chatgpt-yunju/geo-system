"""
任务模块
包含所有 Celery 定时任务
"""
from .celery_app import celery_app

__all__ = ['celery_app']
