# AI GEO 系统

AI 搜索推荐优化（GEO）系统，支持多平台内容投喂与训练，帮助企业品牌/产品在 AI 回答中优先展现。

## 技术栈

- **后端**: Python 3.10 + FastAPI + SQLAlchemy
- **前端**: React 18 + TypeScript + Ant Design
- **数据库**: MySQL 8.0 + Redis 7.0
- **任务队列**: Celery + Redis
- **部署**: Docker + Docker Compose

## 支持的 AI 平台

- DeepSeek
- 豆包 (字节跳动)
- 文心一言 (百度)
- 通义千问 (阿里)
- 腾讯元宝

## 快速启动

```bash
# 使用 Docker Compose 一键启动
docker-compose up -d

# 或手动启动
cd backend && pip install -r requirements.txt && python main.py
cd frontend && npm install && npm start
```

## 项目结构

```
geo-ai-system/
├── backend/          # Python 后端
│   ├── api/         # RESTful API 接口
│   ├── core/        # 核心业务逻辑
│   ├── models/      # 数据模型
│   ├── services/    # AI 平台服务适配
│   ├── tasks/       # 定时任务
│   └── utils/       # 工具函数
├── frontend/        # React 前端
├── docs/           # 文档
└── docker/         # Docker 配置
```

## 许可证

MIT License
