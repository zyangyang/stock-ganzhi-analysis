"""
启动单票预测服务

合并架构：FastAPI 同时负责 API + HTML 页面 + /static 静态资源，
只暴露一个端口（默认 8001）。原来的前端代理服务器（8080）已废弃。
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent
load_dotenv(PROJECT_ROOT / '.env')

sys.path.insert(0, str(PROJECT_ROOT))

import uvicorn

if __name__ == '__main__':
    host = os.getenv('API_HOST', '0.0.0.0')
    port = int(os.getenv('API_PORT', '8001'))
    workers = int(os.getenv('UVICORN_WORKERS', '1'))

    print("=" * 60)
    print("启动单票预测系统")
    print("=" * 60)
    print(f"  访问地址: http://localhost:{port}/")
    print(f"  单票页面: http://localhost:{port}/danpiao")
    print(f"  API 文档: http://localhost:{port}/docs")
    print("\n按 Ctrl+C 停止服务\n")

    if workers > 1:
        # 多 worker 需要用 import 字符串模式
        uvicorn.run("app.main:app", host=host, port=port, workers=workers, log_level="info")
    else:
        from app.main import app
        uvicorn.run(app, host=host, port=port, log_level="info")
