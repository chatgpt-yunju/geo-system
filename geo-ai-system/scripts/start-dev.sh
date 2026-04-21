#!/bin/bash
# AI GEO 系统开发环境启动脚本

echo "========================================="
echo "   AI GEO 系统 - 开发环境启动脚本"
echo "========================================="

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(dirname "$(dirname "$(realpath "$0")")")"
cd "$PROJECT_ROOT"

echo -e "${BLUE}项目目录: $PROJECT_ROOT${NC}"

# 1. 启动数据库服务
echo -e "\n${YELLOW}[1/4] 启动数据库服务...${NC}"
docker-compose up -d redis mysql

# 等待数据库就绪
echo -e "${YELLOW}等待数据库就绪...${NC}"
sleep 5

# 检查服务状态
if docker-compose ps | grep -q "geo_mysql"; then
    echo -e "${GREEN}✓ MySQL 服务已启动${NC}"
else
    echo -e "${RED}✗ MySQL 启动失败${NC}"
    exit 1
fi

if docker-compose ps | grep -q "geo_redis"; then
    echo -e "${GREEN}✓ Redis 服务已启动${NC}"
else
    echo -e "${RED}✗ Redis 启动失败${NC}"
    exit 1
fi

# 2. 启动后端API
echo -e "\n${YELLOW}[2/4] 启动后端 API...${NC}"
cd backend

# 检查 Python 虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "安装/更新依赖..."
pip install -q -r requirements.txt

# 初始化数据库
echo "初始化数据库..."
python -c "
import sys
sys.path.insert(0, '.')
from models.database import init_db, get_engine
engine = get_engine('mysql+aiomysql://geo_user:geo_pass@localhost:3306/geo_system')
init_db(engine)
print('数据库初始化完成')
"

# 后台启动后端 (使用 & 在后台运行)
echo "启动后端服务 (http://localhost:8000)..."
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

cd ..

# 3. 启动前端
echo -e "\n${YELLOW}[3/4] 启动前端...${NC}"
cd frontend

# 检查 node_modules
if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

echo "启动前端服务 (http://localhost:3000)..."
npm run dev &
FRONTEND_PID=$!

cd ..

# 4. 启动 Celery
echo -e "\n${YELLOW}[4/4] 启动 Celery 任务队列...${NC}"
cd backend
source venv/bin/activate
celery -A tasks.celery_app worker --loglevel=info &
CELERY_WORKER_PID=$!

celery -A tasks.celery_app beat --loglevel=info &
CELERY_BEAT_PID=$!

cd ..

# 保存PID以便后续关闭
echo $BACKEND_PID > /tmp/geo_backend.pid
echo $FRONTEND_PID > /tmp/geo_frontend.pid
echo $CELERY_WORKER_PID > /tmp/geo_celery_worker.pid
echo $CELERY_BEAT_PID > /tmp/geo_celery_beat.pid

echo -e "\n${GREEN}=========================================${NC}"
echo -e "${GREEN}   所有服务已启动！${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo -e "  ${BLUE}前端界面:${NC} http://localhost:3000"
echo -e "  ${BLUE}API 文档:${NC} http://localhost:8000/docs"
echo -e "  ${BLUE}后端 API:${NC} http://localhost:8000"
echo ""
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""

# 等待用户中断
trap 'echo -e "\n${RED}正在停止所有服务...${NC}"; kill $BACKEND_PID $FRONTEND_PID $CELERY_WORKER_PID $CELERY_BEAT_PID 2>/dev/null; docker-compose down; exit 0' INT

# 保持脚本运行
wait
