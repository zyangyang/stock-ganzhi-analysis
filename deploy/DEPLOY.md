# 腾讯云部署指南 - 单票预测系统

## 部署架构

```
用户访问 → Nginx (80) → FastAPI (8001)
                          ├── API 接口 (/api/*, /docs, /health)
                          ├── 前端页面 (/, /danpiao, /login, /admin)
                          └── 静态资源 (/static/*)
```

**说明：** 前后端已合并到单个 FastAPI 服务（端口 8001），Nginx 作为反向代理。

---

## 方式一：一键部署（推荐）

### 从 Windows 本地一键部署

在项目根目录运行：
```powershell
.\deploy-to-tencent.ps1
```

此脚本会自动完成：
- ✅ 压缩并上传项目文件
- ✅ 上传数据库文件
- ✅ 远程执行自动部署
- ✅ 配置 Nginx 反向代理
- ✅ 启动服务

**默认配置：**
- 服务器 IP: `62.234.73.144`
- 登录用户: `ubuntu`
- 部署路径: `/opt/danpiao-prediction`

### 首次连接注意事项

首次 SSH 连接需要输入密码：`}^k/5%DzYv=7P)6`

---

## 方式二：手动分步部署

### 步骤 1：上传项目文件

**使用上传脚本：**
```powershell
.\upload-to-server.ps1 -ServerIP "62.234.73.144" -User "ubuntu"
```

**或手动上传：**
```powershell
# 压缩项目文件
tar -czf danpiao-prediction.tar.gz --exclude='__pycache__' --exclude='*.pyc' --exclude='.git' --exclude='venv' --exclude='*.egg-info' --exclude='.trae' --exclude='.claude' danpiao-prediction/

# 上传到服务器
scp danpiao-prediction.tar.gz ubuntu@62.234.73.144:~/
scp stocks.db ubuntu@62.234.73.144:/opt/danpiao-prediction/
```

### 步骤 2：SSH 登录服务器
```bash
ssh ubuntu@62.234.73.144
```

### 步骤 3：运行自动部署脚本
```bash
# 解压项目文件（如果上传的是压缩包）
mkdir -p /opt/danpiao-prediction
cd /opt/danpiao-prediction
tar -xzf ~/danpiao-prediction.tar.gz --strip-components=1

# 运行部署脚本
chmod +x deploy/auto-deploy.sh
bash deploy/auto-deploy.sh
```

---

## 方式三：完全手动部署

### 1. 系统环境准备
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv nginx
```

### 2. 创建项目目录
```bash
sudo mkdir -p /opt/danpiao-prediction
sudo chown ubuntu:ubuntu /opt/danpiao-prediction
cd /opt/danpiao-prediction
```

### 3. 创建虚拟环境并安装依赖
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -e .
```

### 4. 配置生产环境
```bash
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
```

### 5. 配置 systemd 服务
```bash
sudo cp deploy/danpiao-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable danpiao-api
sudo systemctl start danpiao-api
```

### 6. 配置 Nginx
```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/danpiao
sudo sed -i "s|your-domain.com|62.234.73.144|g" /etc/nginx/sites-available/danpiao
sudo sed -i "s|/opt/danpiao-prediction|/opt/danpiao-prediction|g" /etc/nginx/sites-available/danpiao

sudo ln -sf /etc/nginx/sites-available/danpiao /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl enable nginx
sudo systemctl restart nginx
```

---

## 访问地址

部署完成后，通过以下地址访问：

| 功能 | 地址 |
|------|------|
| 首页 | http://62.234.73.144/ |
| 单票预测 | http://62.234.73.144/danpiao |
| 登录页 | http://62.234.73.144/login |
| 管理后台 | http://62.234.73.144/admin |
| API 文档 | http://62.234.73.144/docs |
| 健康检查 | http://62.234.73.144/health |

---

## 腾讯云安全组配置

确保在腾讯云控制台开放以下端口：

| 端口 | 协议 | 用途 |
|------|------|------|
| 22 | TCP | SSH 远程登录 |
| 80 | TCP | HTTP 访问 |
| 443 | TCP | HTTPS 访问（配置 SSL 后） |

---

## 维护命令

```bash
# 查看服务状态
sudo systemctl status danpiao-api
sudo systemctl status nginx

# 重启服务
sudo systemctl restart danpiao-api
sudo systemctl restart nginx

# 查看日志
sudo journalctl -u danpiao-api -f --since "1 hour ago"
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# 备份数据库
cd /opt/danpiao-prediction
cp stocks.db stocks.db.backup.$(date +%Y%m%d_%H%M%S)

# 更新代码后重启
cd /opt/danpiao-prediction
source venv/bin/activate
pip install -e .
sudo systemctl restart danpiao-api
```

---

## 故障排查

### 服务无法启动
```bash
# 检查 Python 环境
python3 --version
which python3

# 检查虚拟环境
ls -la /opt/danpiao-prediction/venv/bin/

# 检查端口占用
sudo ss -tlnp | grep 8001

# 查看详细日志
sudo journalctl -u danpiao-api -n 100 --no-pager
```

### Nginx 问题
```bash
# 测试配置
sudo nginx -t

# 查看错误日志
sudo tail -f /var/log/nginx/error.log

# 检查 Nginx 状态
sudo systemctl status nginx
```

### 数据库问题
```bash
# 检查数据库文件权限
ls -la /opt/danpiao-prediction/stocks.db
sudo chown ubuntu:ubuntu /opt/danpiao-prediction/stocks.db

# 重新初始化
cd /opt/danpiao-prediction
source venv/bin/activate
python3 Scripts/init_database.py
```

### CORS 问题
```bash
# 检查 .env 配置
cat /opt/danpiao-prediction/.env | grep CORS

# 确保包含服务器IP
# CORS_ORIGINS=http://62.234.73.144,http://62.234.73.144:8001
```

### 防火墙问题
```bash
# 检查 UFW 状态
sudo ufw status

# 开放必要端口
sudo ufw allow ssh
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw --force enable
```

---

## 配置 HTTPS（可选）

如果有域名并已解析到服务器 IP：

```bash
# 安装 certbot
sudo apt install -y certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期测试
sudo certbot renew --dry-run
```

---

## 安全建议

1. **配置防火墙**：只开放必要端口
2. **使用密钥登录**：禁用密码登录 SSH
3. **配置 HTTPS**：使用 Let's Encrypt 免费证书
4. **定期备份**：定期备份数据库文件
5. **监控日志**：定期检查服务日志
6. **更新系统**：定期执行 `sudo apt update && sudo apt upgrade`
