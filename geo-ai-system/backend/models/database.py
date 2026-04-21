"""
数据库模型定义
AI GEO 系统核心数据模型
"""
from datetime import datetime
from enum import Enum
from typing import Optional, List

from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime,
    Boolean, ForeignKey, Float, Enum as SQLEnum, JSON, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker, Session
from sqlalchemy.pool import QueuePool

Base = declarative_base()

class PlatformType(str, Enum):
    """AI 平台类型"""
    DEEPSEEK = "deepseek"
    DOUBAO = "doubao"
    WENXIN = "wenxin"
    TONGYI = "tongyi"
    YUANBAO = "yuanbao"

class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"

class KeywordPriority(int, Enum):
    """关键词优先级"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class Enterprise(Base):
    """企业信息表"""
    __tablename__ = "enterprises"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, comment="企业名称")
    industry = Column(String(100), comment="所属行业")
    description = Column(Text, comment="企业简介")
    website = Column(String(500), comment="官网网址")
    contact_name = Column(String(100), comment="联系人")
    contact_phone = Column(String(50), comment="联系电话")
    contact_email = Column(String(200), comment="联系邮箱")
    logo_url = Column(String(500), comment="企业 Logo")
    status = Column(Boolean, default=True, comment="启用状态")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系
    keywords = relationship("Keyword", back_populates="enterprise")
    tasks = relationship("Task", back_populates="enterprise")
    reports = relationship("Report", back_populates="enterprise")

    __table_args__ = (
        Index('idx_enterprise_name', 'name'),
        Index('idx_enterprise_status', 'status'),
    )


class Keyword(Base):
    """关键词表"""
    __tablename__ = "keywords"

    id = Column(Integer, primary_key=True, index=True)
    enterprise_id = Column(Integer, ForeignKey("enterprises.id"), nullable=False)
    keyword = Column(String(200), nullable=False, comment="关键词")
    keyword_type = Column(String(50), comment="关键词类型: brand/product/industry")
    priority = Column(Integer, default=KeywordPriority.MEDIUM, comment="优先级")
    platforms = Column(JSON, comment="目标平台列表")
    target_rank = Column(Integer, default=1, comment="目标排名")
    current_rank = Column(Integer, comment="当前排名")
    search_volume = Column(Integer, comment="搜索量预估")
    status = Column(String(50), default="active", comment="状态: active/paused/completed")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系
    enterprise = relationship("Enterprise", back_populates="keywords")
    task_items = relationship("TaskItem", back_populates="keyword")
    rankings = relationship("Ranking", back_populates="keyword")

    __table_args__ = (
        Index('idx_keyword_enterprise', 'enterprise_id'),
        Index('idx_keyword_status', 'status'),
        Index('idx_keyword_priority', 'priority'),
    )


class Platform(Base):
    """AI 平台配置表"""
    __tablename__ = "platforms"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True, comment="平台名称")
    platform_type = Column(SQLEnum(PlatformType), nullable=False, comment="平台类型")
    api_base_url = Column(String(500), comment="API 基础地址")
    api_key_encrypted = Column(String(500), comment="加密的 API Key")
    api_secret_encrypted = Column(String(500), comment="加密的 API Secret")
    rate_limit = Column(Integer, default=100, comment="每分钟请求限制")
    status = Column(Boolean, default=True, comment="启用状态")
    config = Column(JSON, comment="额外配置参数")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系
    tasks = relationship("Task", back_populates="platform")

    __table_args__ = (
        Index('idx_platform_type', 'platform_type'),
        Index('idx_platform_status', 'status'),
    )


class Task(Base):
    """投喂任务表"""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    enterprise_id = Column(Integer, ForeignKey("enterprises.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    task_type = Column(String(50), default="feed", comment="任务类型: feed/validate/optimize")
    name = Column(String(200), comment="任务名称")
    description = Column(Text, comment="任务描述")
    content_template = Column(Text, comment="内容模板")
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    progress = Column(Float, default=0, comment="进度百分比")
    total_items = Column(Integer, default=0, comment="总项目数")
    completed_items = Column(Integer, default=0, comment="已完成数")
    failed_items = Column(Integer, default=0, comment="失败数")
    scheduled_at = Column(DateTime, comment="计划执行时间")
    started_at = Column(DateTime, comment="开始执行时间")
    completed_at = Column(DateTime, comment="完成时间")
    error_message = Column(Text, comment="错误信息")
    result_data = Column(JSON, comment="执行结果")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系
    enterprise = relationship("Enterprise", back_populates="tasks")
    platform = relationship("Platform", back_populates="tasks")
    task_items = relationship("TaskItem", back_populates="task")

    __table_args__ = (
        Index('idx_task_enterprise', 'enterprise_id'),
        Index('idx_task_platform', 'platform_id'),
        Index('idx_task_status', 'status'),
        Index('idx_task_scheduled', 'scheduled_at'),
    )


class TaskItem(Base):
    """任务明细表"""
    __tablename__ = "task_items"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    keyword_id = Column(Integer, ForeignKey("keywords.id"), comment="关联关键词")
    content = Column(Text, comment="投喂内容")
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    response_data = Column(JSON, comment="平台响应数据")
    error_message = Column(Text, comment="错误信息")
    retry_count = Column(Integer, default=0, comment="重试次数")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联关系
    task = relationship("Task", back_populates="task_items")
    keyword = relationship("Keyword", back_populates="task_items")

    __table_args__ = (
        Index('idx_taskitem_task', 'task_id'),
        Index('idx_taskitem_status', 'status'),
    )


class Ranking(Base):
    """排名监控表"""
    __tablename__ = "rankings"

    id = Column(Integer, primary_key=True, index=True)
    keyword_id = Column(Integer, ForeignKey("keywords.id"), nullable=False)
    platform_id = Column(Integer, ForeignKey("platforms.id"), nullable=False)
    keyword_text = Column(String(200), comment="查询的关键词")
    rank_position = Column(Integer, comment="排名位置")
    is_featured = Column(Boolean, default=False, comment="是否被推荐")
    citation_text = Column(Text, comment="引用内容")
    citation_url = Column(String(500), comment="引用链接")
    search_date = Column(DateTime, default=datetime.utcnow, comment="查询日期")
    response_data = Column(JSON, comment="完整响应数据")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联关系
    keyword = relationship("Keyword", back_populates="rankings")

    __table_args__ = (
        Index('idx_ranking_keyword', 'keyword_id'),
        Index('idx_ranking_platform', 'platform_id'),
        Index('idx_ranking_date', 'search_date'),
        Index('idx_ranking_position', 'rank_position'),
    )


class Report(Base):
    """数据报表表"""
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    enterprise_id = Column(Integer, ForeignKey("enterprises.id"), nullable=False)
    report_type = Column(String(50), comment="报表类型: daily/weekly/monthly")
    start_date = Column(DateTime, comment="统计开始日期")
    end_date = Column(DateTime, comment="统计结束日期")
    total_keywords = Column(Integer, default=0, comment="关键词总数")
    top3_keywords = Column(Integer, default=0, comment="排名前3的关键词数")
    top10_keywords = Column(Integer, default=0, comment="排名前10的关键词数")
    total_exposure = Column(Integer, default=0, comment="总曝光量")
    avg_rank = Column(Float, comment="平均排名")
    platform_stats = Column(JSON, comment="各平台统计数据")
    data_json = Column(JSON, comment="详细数据 JSON")
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联关系
    enterprise = relationship("Enterprise", back_populates="reports")

    __table_args__ = (
        Index('idx_report_enterprise', 'enterprise_id'),
        Index('idx_report_type', 'report_type'),
        Index('idx_report_date', 'start_date', 'end_date'),
    )


class OperationLog(Base):
    """操作日志表"""
    __tablename__ = "operation_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, comment="操作用户ID")
    action = Column(String(100), nullable=False, comment="操作类型")
    resource_type = Column(String(50), comment="资源类型")
    resource_id = Column(Integer, comment="资源ID")
    details = Column(JSON, comment="操作详情")
    ip_address = Column(String(50), comment="IP地址")
    user_agent = Column(String(500), comment="用户代理")
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index('idx_log_user', 'user_id'),
        Index('idx_log_action', 'action'),
        Index('idx_log_created', 'created_at'),
    )


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(200), unique=True)
    password_hash = Column(String(200), nullable=False)
    full_name = Column(String(100))
    role = Column(String(50), default="user", comment="角色: admin/user")
    is_active = Column(Boolean, default=True)
    last_login = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        Index('idx_user_username', 'username'),
        Index('idx_user_email', 'email'),
    )


# 数据库连接配置
def get_engine(database_url: str = None):
    """获取数据库引擎"""
    if database_url is None:
        database_url = "mysql+aiomysql://geo_user:geo_pass@localhost/geo_system"

    return create_engine(
        database_url,
        pool_size=5,
        max_overflow=10,
        pool_timeout=30,
        pool_recycle=3600,
        poolclass=QueuePool,
        echo=False
    )


def get_session(engine) -> Session:
    """获取数据库会话"""
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return SessionLocal()


def init_db(engine):
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)
