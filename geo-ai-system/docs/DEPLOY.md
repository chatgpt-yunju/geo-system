# AI GEO 系统部署文档

## 快速开始

### 方式一：Docker Compose 一键部署（推荐）

```bash
# 1. 进入项目目录
cd geo-ai-system

# 2. 复制环境变量配置
cp .env.example .env

# 3. 编辑 .env 文件，配置 API 密钥
# 修改以下配置项：
# - DEEPSEEK_API_KEY
# - DOUBAO_API_KEY
# - WENXIN_API_KEY
# - TONGYI_API_KEY
# - YUANBAO_API_KEY

# 4. 启动所有服务
docker-compose up -d

# 5. 查看服务状态
docker-compose ps

# 6. 访问系统
# 前端：http://localhost
# API：http://localhost/api/v1
# 文档：http://localhost/api/docs
```

### 方式二：本地开发环境部署

#### 1. 安装依赖

```bash
# Python 依赖
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Node.js 依赖
cd ../frontend
npm install
```

#### 2. 配置数据库

```bash
# 启动 MySQL 和 Redis（使用 Docker）
docker run -d --name geo_mysql \
  -p 3306:3306 \
  -e MYSQL_ROOT_PASSWORD=root_password \
  -e MYSQL_DATABASE=geo_system \
  -e MYSQL_USER=geo_user \
  -e MYSQL_PASSWORD=geo_pass \
  mysql:8.0

docker run -d --name geo_redis \
  -p 6379:6379 \
  redis:7-alpine
```

#### 3. 初始化数据库

```bash
cd backend
python app.py init-db
```

#### 4. 启动后端

```bash
# 开发模式
python app.py dev

# 或使用 uvicorn 直接启动
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 5. 启动前端

```bash
cd frontend
npm run dev
```

#### 6. 启动 Celery（可选，用于定时任务）

```bash
cd backend

# 启动 Worker
celery -A tasks.celery_app worker --loglevel=info

# 启动 Beat（定时任务调度）
celery -A tasks.celery_app beat --loglevel=info
```

## 生产环境部署

### 使用宝塔面板部署

1. 安装宝塔面板
2. 安装 Nginx、MySQL、Redis
3. 创建 Python 项目（使用 Python 管理器）
4. 配置 Nginx 反向代理
5. 配置 SSL 证书

#### Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        root /path/to/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### 服务器安全建议

```bash
# 1. 设置防火墙
sudo ufw allow 80
sudo ufw allow 443
sudo ufw allow 22
sudo ufw enable

# 2. 禁用 root 登录
# 编辑 /etc/ssh/sshd_config
# PermitRootLogin no

# 3. 定期备份数据库
# 添加到 crontab
0 2 * * * mysqldump -u geo_user -p geo_system > /backup/geo_$(date +%Y%m%d).sql

# 4. 监控日志
docker-compose logs -f
```

## 故障排查

### 常见问题

#### MySQL 连接失败

```bash
# 检查 MySQL 容器状态
docker-compose logs mysql

# 进入 MySQL 容器检查
docker exec -it geo_mysql mysql -u root -p
```

#### Redis 连接失败

```bash
# 测试 Redis 连接
redis-cli -h localhost -p 6379 ping

# 查看 Redis 日志
docker-compose logs redis
```

#### API 服务无法启动

```bash
# 查看后端日志
docker-compose logs backend

# 或在本地查看
python app.py dev --log-level debug
```

#### Celery 任务不执行

```bash
# 重启 Celery 服务
docker-compose restart celery
docker-compose restart celery-beat
```

## 更新部署

```bash
# 拉取最新代码
git pull

# 重启服务
docker-compose down
docker-compose up -d --build

# 数据库迁移（如有变更）
cd backend
alembic upgrade head
```

## 环境变量说明

| 变量名 | 说明 | 示例值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接地址 | mysql+aiomysql://... |
| REDIS_URL | Redis 连接地址 | redis://localhost:6379/0 |
| DEEPSEEK_API_KEY | DeepSeek API 密钥 | sk-... |
| DOUBAO_API_KEY | 豆包 API 密钥 | ... |
| SECRET_KEY | JWT 签名密钥 | random-secret-key |

## 支持与反馈

如有问题，请查看项目 GitHub Issues 或联系开发团队。
