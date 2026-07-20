# =====================================================
# 单票预测系统 - 腾讯云服务器完整部署命令
# =====================================================
# 使用方法：
# 1. 在 Trae 中打开远程主机终端（已连接到 Ubuntu 服务器）
# 2. 依次复制以下命令到终端执行
# 3. 或使用 scp 将本项目上传到服务器后执行
# =====================================================

# =====================================================
# 步骤 1：系统更新与安装基础软件
# =====================================================
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv nginx curl

# =====================================================
# 步骤 2：创建项目目录
# =====================================================
sudo mkdir -p /opt/danpiao-prediction
sudo chown ubuntu:ubuntu /opt/danpiao-prediction
cd /opt/danpiao-prediction

# =====================================================
# 步骤 3：创建项目文件（如果尚未上传）
# =====================================================
# 注意：如果项目文件已通过其他方式上传，跳过此步骤
# 以下为手动创建项目核心文件的命令

# 创建目录结构
mkdir -p app/core app/models app/routers config core database services static/js frontend Scripts deploy

# =====================================================
# 步骤 4：创建 Python 虚拟环境并安装依赖
# =====================================================
cd /opt/danpiao-prediction
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip

# 安装项目依赖
pip install pandas fastapi uvicorn python-multipart pydantic python-dotenv bcrypt python-jose[cryptography] passlib[bcrypt]

# =====================================================
# 步骤 5：配置生产环境
# =====================================================
cd /opt/danpiao-prediction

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

# =====================================================
# 步骤 6：创建 systemd 服务配置
# =====================================================
sudo tee /etc/systemd/system/danpiao-api.service > /dev/null << 'EOF'
[Unit]
Description=Danpiao Prediction API Service
After=network.target

[Service]
Type=simple
User=ubuntu
Group=ubuntu
WorkingDirectory=/opt/danpiao-prediction
Environment="PATH=/opt/danpiao-prediction/venv/bin"
ExecStart=/opt/danpiao-prediction/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8001 --workers 2
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# =====================================================
# 步骤 7：配置 Nginx 反向代理
# =====================================================
sudo tee /etc/nginx/sites-available/danpiao > /dev/null << 'EOF'
server {
    listen 80;
    server_name 62.234.73.144;

    # 前端静态文件
    location / {
        root /opt/danpiao-prediction/frontend;
        index index.html danpiao.html;
        try_files $uri $uri/ /danpiao.html =404;
    }

    # 静态资源缓存
    location /static/ {
        alias /opt/danpiao-prediction/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # API反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # API文档直接访问
    location /docs {
        proxy_pass http://127.0.0.1:8001/docs;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 健康检查
    location /health {
        proxy_pass http://127.0.0.1:8001/health;
        proxy_set_header Host $host;
    }

    # 禁止访问敏感文件
    location ~ /\. {
        deny all;
    }
    
    location ~* \.db$ {
        deny all;
    }
}
EOF

# 启用 Nginx 配置
sudo ln -sf /etc/nginx/sites-available/danpiao /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx

# =====================================================
# 步骤 8：启动并启用服务
# =====================================================
sudo systemctl daemon-reload
sudo systemctl enable danpiao-api
sudo systemctl start danpiao-api

# 等待服务启动
sleep 3

# 检查服务状态
sudo systemctl status danpiao-api --no-pager -l

# =====================================================
# 步骤 9：验证部署
# =====================================================
echo ""
echo "======================================"
echo "健康检查"
echo "======================================"
curl -s http://127.0.0.1:8001/health
echo ""
curl -s http://localhost/health
echo ""

echo ""
echo "======================================"
echo "部署完成！"
echo "======================================"
echo ""
echo "访问地址:"
echo "  首页:         http://62.234.73.144/"
echo "  单票预测:     http://62.234.73.144/danpiao"
echo "  登录页:       http://62.234.73.144/login"
echo "  管理后台:     http://62.234.73.144/admin"
echo "  API 文档:     http://62.234.73.144/docs"
echo "  健康检查:     http://62.234.73.144/health"
echo ""
echo "常用命令:"
echo "  查看服务状态: sudo systemctl status danpiao-api"
echo "  重启服务:     sudo systemctl restart danpiao-api"
echo "  查看日志:     sudo journalctl -u danpiao-api -f"
echo ""
