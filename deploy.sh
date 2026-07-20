#!/bin/bash
# 单票预测系统 - 腾讯云部署脚本
# 使用方法: chmod +x deploy.sh && ./deploy.sh

set -e

echo "======================================"
echo "单票预测系统 - 部署脚本"
echo "======================================"

# 检查Python版本
echo ""
echo "[1/6] 检查Python环境..."
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.8+"
    echo "安装命令: sudo apt update && sudo apt install -y python3 python3-pip"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | awk '{print $2}')
echo "✓ Python版本: $PYTHON_VERSION"

# 检查pip
if ! command -v pip3 &> /dev/null && ! python3 -m pip --version &> /dev/null; then
    echo "警告: pip未安装，正在安装..."
    sudo apt update
    sudo apt install -y python3-pip
fi

# 进入项目目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo ""
echo "[2/6] 安装依赖..."
pip3 install -e . --quiet
echo "✓ 依赖安装完成"

echo ""
echo "[3/6] 配置生产环境..."
if [ -f ".env.production" ] && [ ! -f ".env" ]; then
    cp .env.production .env
    echo "✓ 已创建 .env 配置文件"
    echo "  请编辑 .env 文件修改以下配置:"
    echo "  - CORS_ORIGINS: 修改为你的服务器域名或IP"
else
    echo "✓ .env 配置文件已存在"
fi

echo ""
echo "[4/6] 检查数据库..."
if [ -f "stocks.db" ]; then
    echo "✓ 数据库文件存在"
else
    echo "⚠ 数据库文件不存在，正在初始化..."
    python3 Scripts/init_database.py
    echo "✓ 数据库初始化完成"
    echo "  注意: 请导入股票数据到数据库"
fi

echo ""
echo "[5/6] 测试启动..."
echo "  启动后端服务进行测试..."
timeout 5 python3 start_backend.py || true
echo "✓ 后端服务测试完成"

echo ""
echo "[6/6] 配置系统服务..."
if command -v systemctl &> /dev/null; then
    if [ -f "deploy/danpiao-api.service" ]; then
        echo "  正在安装systemd服务..."
        sudo cp deploy/danpiao-api.service /etc/systemd/system/
        sudo cp deploy/danpiao-frontend.service /etc/systemd/system/
        
        # 更新服务文件中的路径
        sudo sed -i "s|/opt/danpiao-prediction|$SCRIPT_DIR|g" /etc/systemd/system/danpiao-api.service
        sudo sed -i "s|/opt/danpiao-prediction|$SCRIPT_DIR|g" /etc/systemd/system/danpiao-frontend.service
        
        sudo systemctl daemon-reload
        sudo systemctl enable danpiao-api
        sudo systemctl enable danpiao-frontend
        
        echo "✓ systemd服务已安装并启用"
        echo ""
        echo "  启动服务命令:"
        echo "  sudo systemctl start danpiao-api"
        echo "  sudo systemctl start danpiao-frontend"
        echo ""
        echo "  查看状态命令:"
        echo "  sudo systemctl status danpiao-api"
        echo "  sudo systemctl status danpiao-frontend"
    else
        echo "⚠ 未找到systemd服务配置文件，请手动配置"
    fi
else
    echo "⚠ 系统不支持systemd，请手动启动服务"
fi

echo ""
echo "======================================"
echo "部署完成!"
echo "======================================"
echo ""
echo "访问地址:"
echo "  前端: http://你的服务器IP:8080/danpiao.html"
echo "  API:  http://你的服务器IP:8001/docs"
echo ""
echo "下一步:"
echo "  1. 编辑 .env 文件，修改 CORS_ORIGINS 为你的服务器IP或域名"
echo "  2. 配置Nginx反向代理（可选，参考 deploy/nginx.conf）"
echo "  3. 配置SSL证书（推荐，使用certbot）"
echo ""
