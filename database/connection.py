"""
数据库连接管理模块
提供连接池和上下文管理器
支持内存模式（用于测试）
"""
import os
import sqlite3
import logging
from contextlib import contextmanager
from pathlib import Path
from typing import Optional

# 配置日志
logger = logging.getLogger(__name__)

# 数据库配置
DEFAULT_DB_PATH = Path(__file__).parent.parent / "stocks.db"

# 内存数据库标志
MEMORY_DB_PATH = ":memory:"


def is_memory_mode() -> bool:
    """
    检查是否启用内存数据库模式
    
    Returns:
        bool: 是否使用内存数据库
    """
    return os.getenv('DB_MEMORY_MODE', 'false').lower() == 'true'


def get_db_path() -> str:
    """
    获取数据库路径
    
    如果启用内存模式，返回内存数据库路径
    否则返回文件数据库路径
    
    Returns:
        str: 数据库路径
    """
    if is_memory_mode():
        logger.info("使用内存数据库模式（数据不会持久化）")
        return MEMORY_DB_PATH
    
    db_path = os.getenv('DB_PATH')
    if db_path:
        return db_path
    
    return str(DEFAULT_DB_PATH)

# 连接池（使用简单的单连接模式，如需多线程可扩展）
_connection_pool: Optional[sqlite3.Connection] = None
_pool_enabled = False


def init_connection_pool(db_path: Optional[str] = None, max_connections: int = 5):
    """
    初始化连接池
    
    Args:
        db_path: 数据库路径，默认使用项目根目录下的 stocks.db
                 如果启用内存模式，使用 :memory:
        max_connections: 最大连接数（当前未使用，为将来扩展预留）
    """
    global _connection_pool, _pool_enabled
    
    if db_path is None:
        db_path = get_db_path()
    
    logger.info(f"初始化数据库连接池: {db_path}")

    # SQLite 不支持真正的连接池，这里使用单连接模式
    # 如需多线程支持，可考虑使用 SQLAlchemy 或第三方连接池库
    _connection_pool = sqlite3.connect(db_path, check_same_thread=False)
    _connection_pool.row_factory = sqlite3.Row

    # 关键 PRAGMA：WAL 让读写不互相阻塞，64MB 页缓存 + 256MB mmap 显著降低查询延迟。
    # 内存库不支持 WAL/mmap，跳过。
    if db_path != MEMORY_DB_PATH:
        _connection_pool.executescript(
            """
            PRAGMA journal_mode=WAL;
            PRAGMA synchronous=NORMAL;
            PRAGMA temp_store=MEMORY;
            PRAGMA cache_size=-65536;
            PRAGMA mmap_size=268435456;
            PRAGMA foreign_keys=ON;
            """
        )
    else:
        _connection_pool.execute("PRAGMA foreign_keys=ON")
        logger.info("内存数据库模式：需要手动初始化表结构")

    _pool_enabled = True
    logger.info("数据库连接池初始化完成")


def close_connection_pool():
    """关闭连接池"""
    global _connection_pool, _pool_enabled
    
    if _connection_pool:
        logger.info("关闭数据库连接池")
        _connection_pool.close()
        _connection_pool = None
        _pool_enabled = False


def get_db_connection(db_path: Optional[str] = None) -> sqlite3.Connection:
    """
    获取数据库连接
    
    如果连接池已初始化，返回池中的连接
    否则创建新的连接
    
    Args:
        db_path: 数据库路径，默认自动检测（支持内存模式）
        
    Returns:
        sqlite3.Connection: 数据库连接
    """
    global _connection_pool, _pool_enabled
    
    # 如果连接池已启用，返回池中的连接
    if _pool_enabled and _connection_pool:
        return _connection_pool
    
    # 否则创建新连接
    if db_path is None:
        db_path = get_db_path()
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def get_db(db_path: Optional[str] = None):
    """
    数据库连接上下文管理器
    
    使用示例:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM stocks")
            results = cursor.fetchall()
    
    Args:
        db_path: 数据库路径
        
    Yields:
        sqlite3.Connection: 数据库连接
    """
    conn = None
    try:
        conn = get_db_connection(db_path)
        yield conn
    except sqlite3.Error as e:
        logger.error(f"数据库操作失败: {e}")
        if conn:
            conn.rollback()
        raise
    else:
        if conn and not _pool_enabled:
            conn.commit()
    finally:
        if conn and not _pool_enabled:
            conn.close()


def execute_query(
    query: str,
    params: tuple = (),
    db_path: Optional[str] = None
) -> list:
    """
    执行查询语句
    
    Args:
        query: SQL 查询语句
        params: 查询参数
        db_path: 数据库路径
        
    Returns:
        list: 查询结果
    """
    with get_db(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.fetchall()


def execute_update(
    query: str,
    params: tuple = (),
    db_path: Optional[str] = None
) -> int:
    """
    执行更新语句（INSERT, UPDATE, DELETE）
    
    Args:
        query: SQL 更新语句
        params: 更新参数
        db_path: 数据库路径
        
    Returns:
        int: 影响的行数
    """
    with get_db(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.rowcount


def execute_many(
    query: str,
    params_list: list,
    db_path: Optional[str] = None
) -> int:
    """
    批量执行更新语句
    
    Args:
        query: SQL 更新语句
        params_list: 参数列表
        db_path: 数据库路径
        
    Returns:
        int: 影响的行数
    """
    with get_db(db_path) as conn:
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        conn.commit()
        return cursor.rowcount
