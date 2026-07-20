"""
FastAPI 应用主入口 - 单票预测简化版

本模块是单票预测系统的 FastAPI 应用入口，整合所有路由模块。

技术栈：
- FastAPI: Web框架
- SQLite: 数据存储
- Pydantic: 数据验证

"""
import os
import logging
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.routers import bazi, stocks, stats, auth, admin
from database.connection import get_db, init_connection_pool, close_connection_pool

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = os.getenv('DB_PATH', str(PROJECT_ROOT / 'stocks.db'))
CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:8080,http://127.0.0.1:8080').split(',')
ENV = os.getenv('ENV', 'development')

init_connection_pool(DB_PATH)

app = FastAPI(
    title="单票预测API",
    description="基于八字命理学的单票预测系统",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS if ENV == 'production' else ["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

app.include_router(bazi.router)
app.include_router(stocks.router)
app.include_router(stats.router)
app.include_router(auth.router)
app.include_router(admin.router)

FRONTEND_DIR = PROJECT_ROOT / "frontend"

app.mount("/static", StaticFiles(directory=str(PROJECT_ROOT / "static")), name="static")


@app.get("/")
def read_root(request: Request):
    """首页"""
    return FileResponse(str(FRONTEND_DIR / "index.html"))


@app.get("/login")
def login_page():
    """登录页"""
    return FileResponse(str(FRONTEND_DIR / "login.html"))


@app.get("/danpiao")
def danpiao_page():
    """单票预测页"""
    return FileResponse(str(FRONTEND_DIR / "danpiao.html"))


@app.get("/admin")
def admin_page():
    """管理员后台页"""
    return FileResponse(str(FRONTEND_DIR / "admin.html"))


@app.get("/health")
def health_check():
    """健康检查端点"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
        
        return {
            "status": "healthy",
            "database": "connected",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"健康检查失败: {e}")
        raise HTTPException(status_code=503, detail="服务不可用")


@app.on_event("shutdown")
def shutdown_event():
    """应用关闭时清理资源"""
    logger.info("应用关闭，清理资源...")
    close_connection_pool()


if __name__ == "__main__":
    import uvicorn
    
    logger.info("启动单票预测API服务器...")
    uvicorn.run(
        app, 
        host=os.getenv('API_HOST', '0.0.0.0'), 
        port=int(os.getenv('API_PORT', '8001')),
        log_level="info"
    )
