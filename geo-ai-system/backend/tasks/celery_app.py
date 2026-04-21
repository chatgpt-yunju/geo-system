"""
Celery 任务配置
定时任务调度 - 自动投喂、效果验证、报表生成
"""
from celery import Celery
from celery.schedules import crontab
from datetime import timedelta

# 创建 Celery 应用
celery_app = Celery(
    'geo_tasks',
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0',
    include=['tasks.feed_tasks', 'tasks.validate_tasks', 'tasks.report_tasks']
)

# Celery 配置
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='Asia/Shanghai',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 任务超时时间 1小时
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
)

# 定时任务配置
celery_app.conf.beat_schedule = {
    # 每日凌晨2点自动投喂
    'daily-auto-feed': {
        'task': 'tasks.feed_tasks.auto_feed_task',
        'schedule': crontab(hour=2, minute=0),
    },
    # 每日下午2点执行效果验证
    'daily-validate': {
        'task': 'tasks.validate_tasks.validate_ranking_task',
        'schedule': crontab(hour=14, minute=0),
    },
    # 每周一凌晨生成周报
    'weekly-report': {
        'task': 'tasks.report_tasks.generate_weekly_report',
        'schedule': crontab(hour=3, minute=0, day_of_week=1),
    },
    # 每月1号生成月报
    'monthly-report': {
        'task': 'tasks.report_tasks.generate_monthly_report',
        'schedule': crontab(hour=4, minute=0, day_of_month=1),
    },
    # 每小时检查任务状态
    'hourly-task-check': {
        'task': 'tasks.feed_tasks.check_pending_tasks',
        'schedule': timedelta(hours=1),
    },
}

@celery_app.task(bind=True)
def debug_task(self):
    """调试用任务"""
    print(f'Request: {self.request!r}')
    return 'Debug task completed'
