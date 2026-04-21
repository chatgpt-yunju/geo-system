"""
任务调度器
管理AI平台内容投喂任务的创建、执行和监控
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from enum import Enum
import asyncio
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class TaskType(Enum):
    FEED = "feed"           # 内容投喂
    VALIDATE = "validate"   # 效果验证
    OPTIMIZE = "optimize"   # 内容优化
    BATCH = "batch"         # 批量任务


class TaskPriority(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class TaskConfig:
    """任务配置"""
    task_type: TaskType
    platforms: List[str]
    content: str
    metadata: Optional[Dict] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    scheduled_at: Optional[datetime] = None
    retry_count: int = 3
    retry_delay: int = 60  # 秒


class TaskScheduler:
    """
    GEO 任务调度器
    负责任务的创建、调度、执行和监控
    """

    def __init__(self, ai_client_factory, db_session):
        self.factory = ai_client_factory
        self.db = db_session
        self.active_tasks: Dict[int, asyncio.Task] = {}
        self.task_queue: List[TaskConfig] = []

    async def create_feed_task(
        self,
        enterprise_id: int,
        keyword_ids: List[int],
        platforms: List[str],
        priority: TaskPriority = TaskPriority.MEDIUM,
        scheduled_at: Optional[datetime] = None
    ) -> Dict:
        """
        创建内容投喂任务

        Args:
            enterprise_id: 企业ID
            keyword_ids: 关键词ID列表
            platforms: 目标平台列表
            priority: 任务优先级
            scheduled_at: 计划执行时间

        Returns:
            Dict: 任务信息
        """
        task_info = {
            "type": TaskType.Feed,
            "enterprise_id": enterprise_id,
            "keyword_ids": keyword_ids,
            "platforms": platforms,
            "priority": priority.value,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "scheduled_at": scheduled_at or datetime.utcnow()
        }

        # 如果立即执行
        if scheduled_at is None or scheduled_at <= datetime.utcnow():
            asyncio.create_task(self._execute_feed_task(task_info))

        return task_info

    async def create_validate_task(
        self,
        keyword_id: int,
        platforms: List[str],
        scheduled_at: Optional[datetime] = None
    ) -> Dict:
        """
        创建效果验证任务
        """
        task_info = {
            "type": TaskType.VALIDATE,
            "keyword_id": keyword_id,
            "platforms": platforms,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "scheduled_at": scheduled_at or datetime.utcnow()
        }

        if scheduled_at is None or scheduled_at <= datetime.utcnow():
            asyncio.create_task(self._execute_validate_task(task_info))

        return task_info

    async def batch_create_tasks(
        self,
        configs: List[TaskConfig]
    ) -> List[Dict]:
        """
        批量创建任务
        """
        tasks = []
        for config in configs:
            task = await self._create_task_from_config(config)
            tasks.append(task)
        return tasks

    async def _execute_feed_task(self, task_info: Dict):
        """执行投喂任务"""
        task_info["status"] = "running"
        task_info["started_at"] = datetime.utcnow()

        results = []

        for platform in task_info["platforms"]:
            try:
                # 获取平台客户端
                client = await self.factory.create(platform, "api_key")

                # 获取企业内容
                content = await self._get_enterprise_content(
                    task_info["enterprise_id"],
                    platform
                )

                # 执行投喂
                result = await client.feed_content(
                    content,
                    {"task_id": task_info.get("id"), "platform": platform}
                )

                results.append({
                    "platform": platform,
                    "status": "success" if result.status.value == "success" else "failed",
                    "result": result
                })

            except Exception as e:
                logger.error(f"Feed task failed for {platform}: {e}")
                results.append({
                    "platform": platform,
                    "status": "failed",
                    "error": str(e)
                })

        task_info["status"] = "completed"
        task_info["completed_at"] = datetime.utcnow()
        task_info["results"] = results

        # 保存结果到数据库
        await self._save_task_result(task_info)

    async def _execute_validate_task(self, task_info: Dict):
        """执行验证任务"""
        task_info["status"] = "running"
        task_info["started_at"] = datetime.utcnow()

        keyword = await self._get_keyword(task_info["keyword_id"])
        results = []

        for platform in task_info["platforms"]:
            try:
                client = await self.factory.create(platform, "api_key")

                # 查询关键词表现
                result = await client.query_keyword(keyword["text"])

                results.append({
                    "platform": platform,
                    "keyword": keyword["text"],
                    "is_mentioned": result.is_mentioned,
                    "rank": result.rank,
                    "citation_text": result.citation_text
                })

            except Exception as e:
                logger.error(f"Validate task failed for {platform}: {e}")
                results.append({
                    "platform": platform,
                    "status": "failed",
                    "error": str(e)
                })

        task_info["status"] = "completed"
        task_info["completed_at"] = datetime.utcnow()
        task_info["results"] = results

        await self._save_task_result(task_info)

    async def schedule_recurring_tasks(self):
        """
        调度周期性任务
        - 每日自动投喂
        - 每日效果验证
        """
        while True:
            now = datetime.utcnow()

            # 每天凌晨执行自动投喂
            if now.hour == 2 and now.minute == 0:
                await self._run_daily_feed()

            # 每天下午执行效果验证
            if now.hour == 14 and now.minute == 0:
                await self._run_daily_validate()

            await asyncio.sleep(60)  # 每分钟检查一次

    async def _run_daily_feed(self):
        """执行每日自动投喂"""
        logger.info("Starting daily feed task")

        # 获取所有活跃的企业和关键词
        enterprises = await self._get_active_enterprises()

        for enterprise in enterprises:
            await self.create_feed_task(
                enterprise_id=enterprise["id"],
                keyword_ids=enterprise["keyword_ids"],
                platforms=enterprise["platforms"]
            )

    async def _run_daily_validate(self):
        """执行每日效果验证"""
        logger.info("Starting daily validation task")

        # 获取所有活跃关键词
        keywords = await self._get_active_keywords()

        for keyword in keywords:
            await self.create_validate_task(
                keyword_id=keyword["id"],
                platforms=keyword["platforms"]
            )

    async def get_task_status(self, task_id: int) -> Dict:
        """获取任务状态"""
        return {
            "task_id": task_id,
            "status": "completed",  # 从数据库查询
            "progress": 100,
            "results": []
        }

    async def cancel_task(self, task_id: int) -> bool:
        """取消任务"""
        if task_id in self.active_tasks:
            task = self.active_tasks[task_id]
            task.cancel()
            del self.active_tasks[task_id]
            return True
        return False

    # 数据库操作（简化实现）
    async def _get_enterprise_content(self, enterprise_id: int, platform: str) -> str:
        """获取企业的平台特定内容"""
        # 实际实现需要从数据库查询并生成
        return f"Enterprise {enterprise_id} content for {platform}"

    async def _get_keyword(self, keyword_id: int) -> Dict:
        """获取关键词信息"""
        return {"id": keyword_id, "text": f"keyword_{keyword_id}"}

    async def _get_active_enterprises(self) -> List[Dict]:
        """获取活跃企业列表"""
        return []

    async def _get_active_keywords(self) -> List[Dict]:
        """获取活跃关键词列表"""
        return []

    async def _save_task_result(self, task_info: Dict):
        """保存任务结果到数据库"""
        logger.info(f"Task {task_info.get('id')} completed with status: {task_info['status']}")

    async def _create_task_from_config(self, config: TaskConfig) -> Dict:
        """从配置创建任务"""
        return {"config": config, "id": 0}
