# AI GEO 系统开发环境启动脚本 (Windows PowerShell)
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "   AI GEO 系统 - 开发环境启动脚本" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# 项目根目录
$PROJECT_ROOT = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $PROJECT_ROOT

Write-Host "项目目录: $PROJECT_ROOT" -ForegroundColor Blue

# 1. 启动数据库服务
Write-Host "`n[1/4] 启动数据库服务..." -ForegroundColor Yellow
docker-compose up -d redis mysql

# 等待数据库就绪
Write-Host "等待数据库就绪..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# 2. 启动后端API
Write-Host "`n[2/4] 启动后端 API..." -ForegroundColor Yellow
Set-Location backend

# 检查 Python 虚拟环境
if (-not (Test-Path "venv")) {
    Write-Host "创建 Python 虚拟环境..."
    python -m venv venv
}

# 激活虚拟环境
& .\venv\Scripts\activate.ps1

# 安装依赖
Write-Host "安装/更新依赖..."
pip install -q -r requirements.txt

# 启动后端
Write-Host "启动后端服务 (http://localhost:8000)..."
Start-Process -NoNewWindow -FilePath "uvicorn" -ArgumentList "api.main:app --host 0.0.0.0 --port 8000 --reload" -PassThru | Out-Null

Set-Location ..

# 3. 启动前端
Write-Host "`n[3/4] 启动前端..." -ForegroundColor Yellow
Set-Location frontend

# 检查 node_modules
if (-not (Test-Path "node_modules")) {
    Write-Host "安装前端依赖..."
    npm install
}

Write-Host "启动前端服务 (http://localhost:3000)..."
Start-Process -NoNewWindow -FilePath "npm" -ArgumentList "run dev" -PassThru | Out-Null

Set-Location ..

# 4. 启动 Celery
Write-Host "`n[4/4] 启动 Celery 任务队列..." -ForegroundColor Yellow
Set-Location backend
& .\venv\Scripts\activate.ps1

Start-Process -NoNewWindow -FilePath "celery" -ArgumentList "-A tasks.celery_app worker --loglevel=info" -PassThru | Out-Null
Start-Process -NoNewWindow -FilePath "celery" -ArgumentList "-A tasks.celery_app beat --loglevel=info" -PassThru | Out-Null

Set-Location ..

Write-Host "`n=========================================" -ForegroundColor Green
Write-Host "   所有服务已启动！" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  前端界面: http://localhost:3000" -ForegroundColor Blue
Write-Host "  API 文档: http://localhost:8000/docs" -ForegroundColor Blue
Write-Host "  后端 API: http://localhost:8000" -ForegroundColor Blue
Write-Host ""
Write-Host "按 Ctrl+C 停止所有服务" -ForegroundColor Yellow

# 等待用户中断
while ($true) {
    Start-Sleep -Seconds 1
}
