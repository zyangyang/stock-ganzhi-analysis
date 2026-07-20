# 单只股票回测统计系统

基于八字命理学的A股股票回测系统（简化版）

## 功能说明

本系统提供《单票回测》功能，核心功能包括：

1. **股票搜索**：搜索股票代码/名称
2. **日期选择**：选择预测日期范围
3. **八字计算**：基于精确节气数据计算每日八字
4. **统计查询**：查询12种维度的历史统计涨概率
   - 日柱、月柱、年柱统计
   - 双合日柱、月柱、年柱统计
   - 天乙贵人日柱、月柱、年柱统计
   - 十二长生-日柱、月柱、年柱统计
5. **预测展示**：展示21个维度的涨概率预测
6. **Excel导出**：下载预测结果

## 技术栈

- **后端**：FastAPI + Uvicorn (Python 3.8+)
- **数据库**：SQLite
- **前端**：原生HTML + JavaScript + TailwindCSS

## 快速开始

### 1. 安装依赖

```bash
cd danpiao-prediction
pip install fastapi uvicorn python-dotenv pydantic pandas
```

或者使用项目配置：

```bash
pip install -e .
```

### 2. 初始化数据库

```bash
python Scripts/init_database.py
```

### 3. 导入数据

从原项目数据库导出需要的表数据到本项目的 `stocks.db`。

需要导出的表：
- `stocks`
- `stock_full_data`
- `day_stats`
- `month_stats`
- `year_stats`
- `shuanghe_day_stats`
- `shuanghe_month_stats`
- `shuanghe_year_stats`
- `tianyi_day_stats`
- `tianyi_month_stats`
- `tianyi_year_stats`
- `changsheng_day_stats`
- `changsheng_month_stats`
- `changsheng_year_stats`

### 4. 启动服务

```bash
# 方式1: 同时启动前后端
python start_all.py

# 方式2: 分别启动
python start_backend.py   # 后端API服务 (端口8001)
python start_frontend.py  # 前端静态服务 (端口8080)
```

### 5. 访问系统

- 前端页面：http://localhost:8080/danpiao.html
- API文档：http://localhost:8001/docs
- 健康检查：http://localhost:8001/health

## 项目结构

```
danpiao-prediction/
├── app/                    # 应用主目录
│   ├── main.py            # FastAPI应用入口
│   ├── routers/           # API路由
│   │   ├── stocks.py      # 股票管理接口
│   │   ├── bazi.py        # 八字计算接口
│   │   └── stats.py       # 统计数据接口
│   ├── models/            # 数据模型
│   │   └── schemas.py     # Pydantic模型
│   └── core/              # 核心逻辑
│       ├── calculator.py  # 八字计算器
│       ├── models.py      # 数据模型
│       ├── errors.py      # 错误处理
│       └── helpers.py     # 辅助函数
├── config/                # 配置文件
│   ├── settings.py        # 配置常量
│   ├── constants.py       # 表名/字段映射
│   └── jie_qi_data.json   # 节气数据
├── services/              # 业务服务
│   ├── bazi_service.py    # 八字业务服务
│   └── date_parser.py     # 日期解析服务
├── database/              # 数据库层
│   └── connection.py      # 数据库连接
├── frontend/              # 前端页面
│   └── danpiao.html       # 单票预测页面
├── static/                # 静态资源
│   └── js/
│       └── api-client.js  # API客户端
├── Scripts/               # 工具脚本
│   └── init_database.py   # 数据库初始化
├── start_backend.py       # 启动后端
├── start_frontend.py      # 启动前端
├── start_all.py           # 启动全部
├── .env                   # 开发环境配置
├── .env.production        # 生产环境配置
└── pyproject.toml         # Python项目配置
```

## 配置说明

### 环境变量 (.env)

```bash
# 数据库配置
DB_PATH=./stocks.db              # 数据库文件路径
DB_MEMORY_MODE=false             # 是否使用内存数据库

# API服务器配置
API_HOST=0.0.0.0                 # API监听地址
API_PORT=8001                    # API监听端口

# 前端服务器配置
FRONTEND_PORT=8080               # 前端监听端口

# 环境设置
ENV=development                  # 环境标识 (development/production)
LOG_LEVEL=INFO                   # 日志级别

# CORS配置
CORS_ORIGINS=http://localhost:8080  # 允许的跨域来源
```

## 部署到腾讯云服务器

### 1. 准备服务器

- 操作系统：Ubuntu 20.04/22.04 LTS
- Python版本：3.8+
- 开放端口：8001、8080（或通过Nginx代理80/443端口）

### 2. 上传代码

```bash
scp -r danpiao-prediction/ user@your-server:/opt/
```

### 3. 安装依赖

```bash
ssh user@your-server
cd /opt/danpiao-prediction
pip install -e .
```

### 4. 初始化数据库

```bash
python Scripts/init_database.py
```

### 5. 导入数据

将原项目的数据库文件复制或通过SQLite导出/导入相关表数据。

### 6. 配置生产环境

```bash
cp .env.production .env
# 编辑 .env，修改以下配置：
# - DB_PATH=/opt/danpiao-prediction/stocks.db
# - CORS_ORIGINS=http://your-domain.com
```

### 7. 启动服务（测试）

```bash
python start_all.py
```

### 8. 配置Systemd服务（生产环境）

创建后端服务：

```bash
sudo nano /etc/systemd/system/danpiao-api.service
```

内容：

```ini
[Unit]
Description=Danpiao Prediction API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/danpiao-prediction
EnvironmentFile=/opt/danpiao-prediction/.env
ExecStart=/usr/bin/python3 start_backend.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

创建前端服务：

```bash
sudo nano /etc/systemd/system/danpiao-frontend.service
```

内容：

```ini
[Unit]
Description=Danpiao Prediction Frontend
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/danpiao-prediction
EnvironmentFile=/opt/danpiao-prediction/.env
ExecStart=/usr/bin/python3 start_frontend.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
sudo systemctl daemon-reload
sudo systemctl enable danpiao-api
sudo systemctl enable danpiao-frontend
sudo systemctl start danpiao-api
sudo systemctl start danpiao-frontend
```

### 9. 配置Nginx反向代理（推荐）

```bash
sudo nano /etc/nginx/sites-available/danpiao
```

内容：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /opt/danpiao-prediction/frontend;
        try_files $uri $uri/ =404;
    }

    # API反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

启用配置：

```bash
sudo ln -s /etc/nginx/sites-available/danpiao /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 10. 配置HTTPS（推荐）

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## API接口文档

### 股票相关

- `GET /stocks/search?q=关键词` - 搜索股票
- `GET /stocks/load-full?code=代码&name=名称` - 加载股票完整数据
- `GET /stocks/with-listing` - 获取股票列表

### 八字计算

- `POST /bazi/single` - 计算单个日期八字
- `POST /bazi/batch` - 批量计算日期八字
- `GET /bazi/test` - 测试八字计算

### 统计数据

- `GET /stats/{stat_type}/load/{file_name}` - 加载统计数据

支持的stat_type：
- `day_guilv` - 日柱统计
- `month_guilv` - 月柱统计
- `year_guilv` - 年柱统计
- `shuanghe_guilv` - 双合日柱统计
- `shuanghe_yuezhi_guilv` - 双合月柱统计
- `shuanghe_nianzhi_guilv` - 双合年柱统计
- `tianyiguiren_guilv` - 天乙贵人日柱统计
- `tianyiguiren_yuezhi_guilv` - 天乙贵人月柱统计
- `tianyiguiren_nianzhi_guilv` - 天乙贵人年柱统计
- `changsheng-rizhi` - 十二长生-日柱统计
- `changsheng-yuezhi` - 十二长生-月柱统计
- `changsheng-nianzhi` - 十二长生-年柱统计

### 系统接口

- `GET /` - API根路径
- `GET /health` - 健康检查
- `GET /docs` - Swagger API文档
- `GET /redoc` - ReDoc API文档

## 故障排查

### 服务无法启动

1. 检查Python版本：`python --version`（需要3.8+）
2. 检查依赖是否安装：`pip list`
3. 检查端口是否被占用：`netstat -tlnp | grep 8001`
4. 查看日志：检查控制台输出

### 数据库错误

1. 检查数据库文件是否存在：`ls -la stocks.db`
2. 检查数据库权限：确保运行用户有读写权限
3. 重新初始化数据库：`python Scripts/init_database.py`

### CORS错误

1. 检查 `.env` 中的 `CORS_ORIGINS` 配置
2. 确保前端域名在允许列表中
3. 生产环境不要使用 `["*"]`

### 前端无法连接后端

1. 确认后端服务已启动
2. 检查 `danpiao.html` 中的 `API_BASE_URL` 配置
3. 检查防火墙是否开放端口
4. 查看浏览器控制台的网络请求

## 性能优化建议

1. **数据库索引**：已创建必要索引，确保查询性能
2. **连接池**：使用SQLite连接池管理
3. **缓存**：可考虑添加Redis缓存层（高频查询）
4. **静态文件**：使用Nginx直接服务静态文件
5. **Gzip压缩**：Nginx启用Gzip压缩

## 安全建议

1. **限制CORS**：生产环境只允许实际域名
2. **HTTPS**：必须配置SSL证书
3. **防火墙**：只开放必要端口
4. **定期备份**：定期备份数据库文件
5. **监控日志**：定期检查服务日志

## 维护指南

### 数据库备份

```bash
cp stocks.db stocks.db.backup.$(date +%Y%m%d)
```

### 数据库恢复

```bash
cp stocks.db.backup.20260101 stocks.db
```

### 查看服务状态

```bash
sudo systemctl status danpiao-api
sudo systemctl status danpiao-frontend
```

### 重启服务

```bash
sudo systemctl restart danpiao-api
sudo systemctl restart danpiao-frontend
```

### 查看日志

```bash
sudo journalctl -u danpiao-api -f
sudo journalctl -u danpiao-frontend -f
```

## 许可证

MIT License

## 联系方式

如有问题，请联系开发团队。
