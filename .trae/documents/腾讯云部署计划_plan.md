# 单票预测系统 - 腾讯云部署计划

## 一、项目调研结论

### 1.1 项目技术栈
- **后端框架**: FastAPI (Python 3.8+)
- **前端**: 静态 HTML + JavaScript
- **数据库**: SQLite (stocks.db)
- **Web服务器**: Python http.server (前端) + Uvicorn (后端)
- **端口**: 后端 8001，前端 8080

### 1.2 现有部署资源
项目已提供完整的部署配置：
- [upload-to-server.ps1](file:///f:/danpiao-prediction/upload-to-server.ps1) - Windows 上传脚本
- [deploy.sh](file:///f:/danpiao-prediction/deploy.sh) - 服务器端部署脚本
- [DEPLOY.md](file:///f:/danpiao-prediction/deploy/DEPLOY.md) - 详细部署文档
- [nginx.conf](file:///f:/danpiao-prediction/deploy/nginx.conf) - Nginx 反向代理配置
- systemd 服务文件: [danpiao-api.service](file:///f:/danpiao-prediction/deploy/danpiao-api.service)、[danpiao-frontend.service](file:///f:/danpiao-prediction/deploy/danpiao-frontend.service)

### 1.3 依赖清单
- pandas >= 1.3.0
- fastapi >= 0.100.0
- uvicorn >= 0.23.0
- python-multipart >= 0.0.6
- pydantic >= 2.0.0
- python-dotenv >= 1.0.0
- bcrypt >= 4.0.0
- python-jose[cryptography] >= 3.3.0
- passlib[bcrypt] >= 1.7.4

---

## 二、部署方案

### 方案 A: 快速部署（推荐）
使用现有脚本，适用于 Ubuntu 20.04/22.04 服务器

**优势**: 全自动部署，配置系统服务开机自启

### 方案 B: 手动部署
手动执行所有步骤，适用于需要自定义配置的场景

---

## 三、详细实施步骤

### 阶段一: 准备工作

#### 1. 服务器环境检查
- **操作系统**: Ubuntu 20.04/22.04 LTS
- **Python 版本**: 3.8+
- **安全组端口开放**: 22 (SSH), 8001 (API), 8080 (前端)
- 如果使用 Nginx: 80, 443

#### 2. 本地准备（Windows）
- 安装 OpenSSH 客户端（Windows 10+ 已内置）
- 确保 `scp` 和 `ssh` 命令可用

### 阶段二: 上传项目文件

#### 步骤 2.1: 使用上传脚本
```powershell
# 在项目根目录执行
.\upload-to-server.ps1 -ServerIP "你的服务器IP" -User "ubuntu"
```

**脚本会自动完成**:
1. 检查 SSH/SCP 依赖
2. 创建远程目录 `/opt/danpiao-prediction`
3. 使用 rsync 或 scp 上传项目文件（排除不需要的文件）
4. 单独上传数据库文件 `stocks.db`

#### 步骤 2.2: 手动上传（备选）
如果脚本不可用，手动执行：
```powershell
# 1. 创建远程目录
ssh ubuntu@服务器IP "mkdir -p /opt/danpiao-prediction"

# 2. 上传项目文件（排除不需要的）
scp -r -exclude __pycache__ -exclude *.pyc -exclude .env ./ ubuntu@服务器IP:/opt/danpiao-prediction/

# 3. 上传数据库
scp stocks.db ubuntu@服务器IP:/opt/danpiao-prediction/
```

### 阶段三: 服务器端部署

#### 步骤 3.1: SSH 登录服务器
```bash
ssh ubuntu@服务器IP
```

#### 步骤 3.2: 一键部署（方案 A）
```bash
cd /opt/danpiao-prediction
chmod +x deploy.sh
./deploy.sh
```

**脚本自动完成**:
- ✅ 检查 Python 环境
- ✅ 安装项目依赖
- ✅ 配置生产环境 `.env`
- ✅ 检查/初始化数据库
- ✅ 安装 systemd 服务并设置开机自启

#### 步骤 3.3: 手动部署（方案 B）
```bash
# 1. 进入项目目录
cd /opt/danpiao-prediction

# 2. 安装依赖
pip3 install -e .

# 3. 配置生产环境
cp .env.production .env
nano .env  # 修改 CORS_ORIGINS 为服务器IP

# 4. 初始化数据库（如果数据库文件不存在）
python3 Scripts/init_database.py

# 5. 安装 systemd 服务
sudo cp deploy/danpiao-api.service /etc/systemd/system/
sudo cp deploy/danpiao-frontend.service /etc/systemd/system/

# 6. 启动服务
sudo systemctl daemon-reload
sudo systemctl start danpiao-api
sudo systemctl start danpiao-frontend
sudo systemctl enable danpiao-api
sudo systemctl enable danpiao-frontend
```

### 阶段四: 配置生产环境

#### 步骤 4.1: 修改 CORS 配置
```bash
nano /opt/danpiao-prediction/.env
```

**修改项**:
```ini
CORS_ORIGINS=http://你的服务器IP:8080,http://你的服务器IP
```

如果有域名：
```ini
CORS_ORIGINS=http://your-domain.com,https://your-domain.com
```

#### 步骤 4.2: 重启服务使配置生效
```bash
sudo systemctl restart danpiao-api
```

### 阶段五: 配置 Nginx 反向代理（可选但推荐）

#### 步骤 5.1: 安装 Nginx
```bash
sudo apt update
sudo apt install -y nginx
```

#### 步骤 5.2: 配置反向代理
```bash
# 复制配置文件
sudo cp deploy/nginx.conf /etc/nginx/sites-available/danpiao

# 编辑配置文件
sudo nano /etc/nginx/sites-available/danpiao
# 修改: server_name 为服务器IP或域名
# 修改: root 路径为实际路径

# 启用配置
sudo ln -s /etc/nginx/sites-available/danpiao /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

#### 步骤 5.3: 配置 SSL（HTTPS）
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### 阶段六: 验证部署

#### 步骤 6.1: 检查服务状态
```bash
sudo systemctl status danpiao-api
sudo systemctl status danpiao-frontend
```

#### 步骤 6.2: 访问测试
- **前端页面**: `http://服务器IP:8080/danpiao.html`
- **API文档**: `http://服务器IP:8001/docs`
- **健康检查**: `http://服务器IP:8001/health`

如果配置了 Nginx：
- **前端页面**: `http://服务器IP/danpiao.html`
- **API文档**: `http://服务器IP/docs`

---

## 四、需要用户提供的信息

在执行部署前，请确认以下信息：

1. **服务器 IP 地址**: 例如 `62.234.73.144`
2. **SSH 用户名**: 通常是 `ubuntu`（腾讯云 Ubuntu 默认）
3. **SSH 密钥或密码**: 需要能 SSH 登录到服务器
4. **域名（可选）**: 如果需要配置 Nginx 和 SSL
5. **是否需要 Nginx 反向代理**: 推荐使用

---

## 五、风险处理

### 风险 1: 上传失败
- **原因**: SSH 未配置、网络问题、权限不足
- **处理**: 
  - 确认服务器 IP 正确
  - 确认安全组已开放 22 端口
  - 使用密钥登录或确保密码正确

### 风险 2: 依赖安装失败
- **原因**: 网络问题、Python 版本过低
- **处理**:
  ```bash
  # 检查 Python 版本
  python3 --version
  # 使用国内镜像
  pip3 install -e . -i https://pypi.tuna.tsinghua.edu.cn/simple
  ```

### 风险 3: 服务无法启动
- **原因**: 端口占用、权限问题、配置错误
- **处理**:
  ```bash
  # 检查端口占用
  sudo netstat -tlnp | grep 8001
  # 查看详细日志
  sudo journalctl -u danpiao-api -f
  ```

### 风险 4: 前端无法连接后端
- **原因**: CORS 配置错误、防火墙阻止
- **处理**:
  - 检查 `.env` 中的 `CORS_ORIGINS` 配置
  - 确认安全组已开放 8001 端口
  - 检查浏览器控制台网络请求

### 风险 5: 数据库问题
- **原因**: 数据库文件不存在或损坏
- **处理**:
  ```bash
  # 检查数据库文件
  ls -la stocks.db
  # 重新初始化
  python3 Scripts/init_database.py
  ```

---

## 六、部署完成后的常用命令

### 服务管理
```bash
# 查看状态
sudo systemctl status danpiao-api
sudo systemctl status danpiao-frontend

# 重启服务
sudo systemctl restart danpiao-api
sudo systemctl restart danpiao-frontend

# 停止服务
sudo systemctl stop danpiao-api
sudo systemctl stop danpiao-frontend

# 查看日志
sudo journalctl -u danpiao-api -f
sudo journalctl -u danpiao-frontend -f
```

### 数据库备份
```bash
# 备份数据库
cd /opt/danpiao-prediction
cp stocks.db stocks.db.backup.$(date +%Y%m%d)

# 恢复数据库
cp stocks.db.backup.20260530 stocks.db
sudo systemctl restart danpiao-api
```

### 更新代码后部署
```bash
# 1. 本地重新上传
.\upload-to-server.ps1 -ServerIP "服务器IP" -User "ubuntu"

# 2. 服务器端重启服务
sudo systemctl restart danpiao-api
sudo systemctl restart danpiao-frontend
```

---

## 七、安全建议

1. **防火墙配置**: 只开放必要端口
   ```bash
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw allow 22/tcp
   sudo ufw enable
   ```

2. **HTTPS**: 必须配置 SSL 证书（使用 Let's Encrypt 免费证书）

3. **定期备份**: 定期备份数据库文件到本地或其他存储

4. **监控日志**: 定期检查服务日志，排查异常

5. **修改默认配置**: 修改 `.env` 中的敏感配置，如 JWT 密钥
