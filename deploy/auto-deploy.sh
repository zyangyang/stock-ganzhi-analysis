#!/bin/bash
# 单票预测系统 - 腾讯云自动部署脚本
# 使用方法: chmod +x auto-deploy.sh && ./auto-deploy.sh
# 此脚本应在服务器上运行，用于完成所有部署步骤

set -e

SERVER_IP="62.234.73.144"
PROJECT_DIR="/opt/danpiao-prediction"
SERVICE_USER="ubuntu"

echo "======================================"
echo "单票预测系统 - 腾讯云自动部署"
echo "======================================"
echo "服务器: $SERVER_IP"
echo "部署目录: $PROJECT_DIR"
echo ""

# 检查是否在正确的用户下运行
if [ "$USER" != "$SERVICE_USER" ] && [ "$(whoami)" != "$SERVICE_USER" ]; then
    echo "警告: 当前用户不是 $SERVICE_USER，可能影响服务配置"
    echo "建议使用 $SERVICE_USER 用户运行此脚本"
    echo ""
fi

# 步骤 1: 系统更新与基础软件安装
echo "[1/8] 系统更新与安装基础软件..."
sudo apt update -y
sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv nginx curl

echo "✓ 系统软件安装完成"
echo ""

# 步骤 2: 创建项目目录（如果不存在）
echo "[2/8] 检查项目目录..."
sudo mkdir -p $PROJECT_DIR
sudo chown $SERVICE_USER:$SERVICE_USER $PROJECT_DIR

if [ -f "$PROJECT_DIR/app/main.py" ]; then
    echo "✓ 项目代码已存在"
else
    echo "✗ 项目代码未找到，请先上传项目文件"
    echo "使用以下命令上传："
    echo "  scp -r ./danpiao-prediction/ ${SERVICE_USER}@${SERVER_IP}:${PROJECT_DIR}/"
    exit 1
fi
echo ""

# 步骤 3: 创建 Python 虚拟环境
echo "[3/8] 创建 Python 虚拟环境..."
cd $PROJECT_DIR
if [ -d "venv" ]; then
    echo "虚拟环境已存在，跳过创建"
else
    python3 -m venv venv
    echo "✓ 虚拟环境创建完成"
fi
source venv/bin/activate
pip install --upgrade pip --quiet
echo ""

# 步骤 4: 安装项目依赖
echo "[4/8] 安装项目依赖..."
pip install -e . --quiet
echo "✓ 依赖安装完成"
echo ""

# 步骤 5: 配置生产环境
echo "[5/8] 配置生产环境..."
cat > .env << 'EOF'
# 单票预测系统 - 生产环境配置

# 数据库配置
DB_PATH=./stocks.db
DB_MEMORY_MODE=false

# API服务器配置
API_HOST=0.0.0.0
API_PORT=8001

# 环境设置
ENV=production
LOG_LEVEL=INFO

# CORS配置
CORS_ORIGINS=http://62.234.73.144,http://62.234.73.144:8001

# 性能配置
ENABLE_CACHE=true
CACHE_TTL=86400

# Uvicorn workers
UVICORN_WORKERS=2
EOF
echo "✓ 生产环境配置完成"
echo ""

# 步骤 6: 检查数据库
echo "[6/8] 检查数据库..."
if [ -f "stocks.db" ]; then
    echo "✓ 数据库文件存在"
else
    echo "⚠ 数据库文件不存在，正在初始化..."
    python3 Scripts/init_database.py
    echo "✓ 数据库初始化完成"
fi
echo ""

# 步骤 7: 配置 systemd 服务
echo "[7/8] 配置 systemd 服务..."
sudo cp deploy/danpiao-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable danpiao-api
echo "✓ systemd 服务配置完成"
echo ""

# 步骤 8: 配置 Nginx
echo "[8/8] 配置 Nginx 反向代理..."
sudo cp deploy/nginx.conf /etc/nginx/sites-available/danpiao

# 更新 Nginx 配置文件中的 IP 和路径
sudo sed -i "s|your-domain.com|${SERVER_IP}|g" /etc/nginx/sites-available/danpiao
sudo sed -i "s|/opt/danpiao-prediction|${PROJECT_DIR}|g" /etc/nginx/sites-available/danpiao

# 启用配置
sudo ln -sf /etc/nginx/sites-available/danpiao /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# 测试并重启 Nginx
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx
echo "✓ Nginx 配置完成"
echo ""

# 启动服务
echo "======================================"
echo "启动服务..."
echo "======================================"
sudo systemctl start danpiao-api

# 等待服务启动
sleep 3

# 检查服务状态
echo ""
echo "服务状态:"
sudo systemctl status danpiao-api --no-pager -l
echo ""

# 测试健康检查
echo "健康检查:"
if curl -s http://127.0.0.1:8001/health > /dev/null 2>&1; then
    echo "✓ API 服务运行正常"
    curl -s http://127.0.0.1:8001/health
else
    echo "✗ API 服务可能未正常启动"
    echo "查看日志: sudo journalctl -u danpiao-api -f"
fi
echo ""

# 最终输出
echo "======================================"
echo "部署完成!"
echo "======================================"
echo ""
echo "访问地址:"
echo "  首页:         http://${SERVER_IP}/"
echo "  单票预测:     http://${SERVER_IP}/danpiao"
echo "  登录页:       http://${SERVER_IP}/login"
echo "  管理后台:     http://${SERVER_IP}/admin"
echo "  API 文档:     http://${SERVER_IP}/docs"
echo "  健康检查:     http://${SERVER_IP}/health"
echo ""
echo "常用命令:"
echo "  查看服务状态: sudo systemctl status danpiao-api"
echo "  重启服务:     sudo systemctl restart danpiao-api"
echo "  查看日志:     sudo journalctl -u danpiao-api -f"
echo "  备份数据库:   cd ${PROJECT_DIR} && cp stocks.db stocks.db.backup.\$(date +%Y%m%d)"
echo ""
