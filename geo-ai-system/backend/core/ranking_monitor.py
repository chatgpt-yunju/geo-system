"""
排名监控模块
定期检查关键词在各AI平台的表现
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import asyncio
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class RankingData:
    """排名数据"""
    keyword_id: int
    keyword_text: str
    platform: str
    rank: Optional[int]
    is_mentioned: bool
    citation_text: Optional[str]
    citation_url: Optional[str]
    confidence: float
    checked_at: datetime


class RankingMonitor:
    """
    排名监控系统
    自动化追踪关键词在AI平台的表现
    """

    def __init__(self, ai_factory, db_session):
        self.factory = ai_factory
        self.db = db_session
        self.monitoring_keywords: Dict[int, Dict] = {}
        self.last_check: Dict[int, datetime] = {}

    async def add_keyword(
        self,
        keyword_id: int,
        keyword_text: str,
        platforms: List[str],
        check_interval: int = 24  # 小时
    ):
        """
        添加监控关键词
        """
        self.monitoring_keywords[keyword_id] = {
            "id": keyword_id,
            "text": keyword_text,
            "platforms": platforms,
            "check_interval": check_interval,
            "history": []
        }

    async def remove_keyword(self, keyword_id: int):
        """移除监控关键词"""
        if keyword_id in self.monitoring_keywords:
            del self.monitoring_keywords[keyword_id]

    async def check_now(
        self,
        keyword_id: Optional[int] = None
    ) -> List[RankingData]:
        """
        立即执行排名检查
        """
        results = []

        keywords_to_check = []
        if keyword_id:
            if keyword_id in self.monitoring_keywords:
                keywords_to_check = [self.monitoring_keywords[keyword_id]]
        else:
            keywords_to_check = list(self.monitoring_keywords.values())

        for keyword in keywords_to_check:
            keyword_results = await self._check_keyword(keyword)
            results.extend(keyword_results)

            # 保存结果
            await self._save_results(keyword_results)

        return results

    async def _check_keyword(self, keyword: Dict) -> List[RankingData]:
        """检查单个关键词的排名"""
        results = []

        for platform in keyword["platforms"]:
            try:
                client = await self.factory.create(platform, "api_key")

                # 查询关键词
                query_result = await client.query_keyword(keyword["text"])

                ranking_data = RankingData(
                    keyword_id=keyword["id"],
                    keyword_text=keyword["text"],
                    platform=platform,
                    rank=query_result.rank,
                    is_mentioned=query_result.is_mentioned,
                    citation_text=query_result.citation_text,
                    citation_url=query_result.citation_url,
                    confidence=query_result.confidence,
                    checked_at=datetime.utcnow()
                )

                results.append(ranking_data)

                logger.info(
                    f"Checked {keyword['text']} on {platform}: "
                    f"rank={query_result.rank}, mentioned={query_result.is_mentioned}"
                )

            except Exception as e:
                logger.error(f"Failed to check {keyword['text']} on {platform}: {e}")
                results.append(RankingData(
                    keyword_id=keyword["id"],
                    keyword_text=keyword["text"],
                    platform=platform,
                    rank=None,
                    is_mentioned=False,
                    citation_text=None,
                    citation_url=None,
                    confidence=0,
                    checked_at=datetime.utcnow()
                ))

        return results

    async def start_monitoring(self):
        """
        启动持续监控
        """
        while True:
            for keyword_id, keyword in self.monitoring_keywords.items():
                last_check = self.last_check.get(keyword_id)

                if last_check is None or \
                   datetime.utcnow() - last_check >= timedelta(hours=keyword["check_interval"]):
                    await self._check_keyword(keyword)
                    self.last_check[keyword_id] = datetime.utcnow()

            await asyncio.sleep(3600)  # 每小时检查一次

    async def get_trend(
        self,
        keyword_id: int,
        platform: str,
        days: int = 30
    ) -> Dict:
        """
        获取关键词趋势
        """
        # 从数据库查询历史数据
        history = await self._get_history(keyword_id, platform, days)

        if not history:
            return {"trend": [], "avg_rank": None, "best_rank": None, "worst_rank": None}

        ranks = [h["rank"] for h in history if h["rank"] is not None]

        return {
            "trend": history,
            "avg_rank": sum(ranks) / len(ranks) if ranks else None,
            "best_rank": min(ranks) if ranks else None,
            "worst_rank": max(ranks) if ranks else None,
            "coverage": len([h for h in history if h["is_mentioned"]]) / len(history) * 100
        }

    async def compare_platforms(
        self,
        keyword_id: int
    ) -> Dict:
        """
        对比不同平台的表现
        """
        keyword = self.monitoring_keywords.get(keyword_id)
        if not keyword:
            return {}

        platform_stats = {}
        for platform in keyword["platforms"]:
            trend = await self.get_trend(keyword_id, platform, days=7)
            platform_stats[platform] = {
                "avg_rank": trend["avg_rank"],
                "coverage": trend["coverage"],
                "status": "good" if trend["avg_rank"] and trend["avg_rank"] <= 3 else "needs_improvement"
            }

        return {
            "keyword": keyword["text"],
            "platforms": platform_stats,
            "best_platform": min(
                platform_stats.items(),
                key=lambda x: x[1]["avg_rank"] or 999
            )[0] if platform_stats else None
        }

    async def generate_report(
        self,
        enterprise_id: int,
        start_date: datetime,
        end_date: datetime
    ) -> Dict:
        """
        生成排名报告
        """
        # 获取该企业所有关键词的数据
        keywords = await self._get_enterprise_keywords(enterprise_id)

        total_keywords = len(keywords)
        top3_count = 0
        top10_count = 0
        mentioned_count = 0

        for keyword in keywords:
            for platform in keyword.get("platforms", []):
                trend = await self.get_trend(keyword["id"], platform)
                avg_rank = trend["avg_rank"]

                if avg_rank:
                    if avg_rank <= 3:
                        top3_count += 1
                    if avg_rank <= 10:
                        top10_count += 1

                if trend["coverage"] > 0:
                    mentioned_count += 1

        return {
            "enterprise_id": enterprise_id,
            "period": f"{start_date.date()} to {end_date.date()}",
            "total_keywords": total_keywords,
            "top3_count": top3_count,
            "top10_count": top10_count,
            "not_mentioned": total_keywords - mentioned_count,
            "summary": {
                "excellent": top3_count,  # 前3名
                "good": top10_count - top3_count,  # 4-10名
                "needs_work": total_keywords - top10_count - (total_keywords - mentioned_count),  # 10名后
                "not_listed": total_keywords - mentioned_count  # 未收录
            }
        }

    async def _save_results(self, results: List[RankingData]):
        """保存检查结果到数据库"""
        for result in results:
            # 更新关键词的监控历史
            keyword = self.monitoring_keywords.get(result.keyword_id)
            if keyword:
                keyword["history"].append({
                    "platform": result.platform,
                    "rank": result.rank,
                    "is_mentioned": result.is_mentioned,
                    "checked_at": result.checked_at.isoformat()
                })

    async def _get_history(
        self,
        keyword_id: int,
        platform: str,
        days: int
    ) -> List[Dict]:
        """从数据库获取历史数据"""
        # 简化实现，实际需要查询数据库
        keyword = self.monitoring_keywords.get(keyword_id)
        if keyword:
            return [
                h for h in keyword["history"]
                if h["platform"] == platform
            ]
        return []

    async def _get_enterprise_keywords(self, enterprise_id: int) -> List[Dict]:
        """获取企业的所有关键词"""
        # 从数据库查询
        return [
            k for k in self.monitoring_keywords.values()
            # if k["enterprise_id"] == enterprise_id
        ]
