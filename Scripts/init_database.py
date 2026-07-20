#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
创建表结构和索引
"""
import sqlite3
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.constants import STAT_TYPES

# 获取项目根目录，使用相对路径
PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "stocks.db"


def init_tables(db: sqlite3.Connection):
    """初始化数据库表"""
    print('正在创建数据库表...')
    
    # 启用外键约束支持
    db.execute('PRAGMA foreign_keys = ON')
    
    tables = [
        '''CREATE TABLE IF NOT EXISTS stocks (
            code TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )''',
        
        '''CREATE TABLE IF NOT EXISTS day_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            rizhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, rizhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS month_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            yuezhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, yuezhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS year_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            nianzhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, nianzhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS shuanghe_day_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            shuanghe_rizhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, shuanghe_rizhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS shuanghe_month_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            shuanghe_yuezhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, shuanghe_yuezhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS shuanghe_year_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            shuanghe_nianzhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, shuanghe_nianzhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS tianyi_day_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            tianyi_rizhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, tianyi_rizhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS tianyi_month_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            tianyi_yuezhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, tianyi_yuezhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS tianyi_year_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            tianyi_nianzhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, tianyi_nianzhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS changsheng_day_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            changsheng_rizhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, changsheng_rizhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS changsheng_month_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            changsheng_yuezhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, changsheng_yuezhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS changsheng_year_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            changsheng_nianzhi TEXT NOT NULL,
            total INTEGER DEFAULT 0,
            up INTEGER DEFAULT 0,
            down INTEGER DEFAULT 0,
            flat INTEGER DEFAULT 0,
            up_rate TEXT,
            UNIQUE(stock_code, changsheng_nianzhi),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS stock_full_data (
            stock_code TEXT PRIMARY KEY,
            stock_name TEXT NOT NULL,
            listing_date TEXT,
            listing_year INTEGER,
            listing_month INTEGER,
            listing_day INTEGER,
            day_pillar TEXT,
            month_pillar TEXT,
            year_pillar TEXT,
            hour_pillar TEXT,
            full_bazi TEXT,
            day_data TEXT,
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )''',
        
        '''CREATE TABLE IF NOT EXISTS stock_daily_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            date TEXT NOT NULL,
            open TEXT,
            high TEXT,
            low TEXT,
            close TEXT,
            change_percent TEXT,
            change_status TEXT,
            full_bazi TEXT,
            year_pillar TEXT,
            month_pillar TEXT,
            day_pillar TEXT,
            hour_pillar TEXT,
            jie_qi TEXT,
            UNIQUE(stock_code, date),
            FOREIGN KEY (stock_code) REFERENCES stocks(code) ON DELETE CASCADE ON UPDATE CASCADE
        )'''
    ]
    
    for sql in tables:
        db.execute(sql)
    db.commit()
    print('所有表创建完成')


def create_indexes(db: sqlite3.Connection):
    """创建索引优化查询性能"""
    print('正在创建索引...')
    
    indexes = [
        # stocks 表索引
        "CREATE INDEX IF NOT EXISTS idx_stocks_name ON stocks(name)",
        
        # 统计数据表索引
        "CREATE INDEX IF NOT EXISTS idx_day_stats_stock ON day_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_day_stats_rizhi ON day_stats(rizhi)",
        "CREATE INDEX IF NOT EXISTS idx_month_stats_stock ON month_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_month_stats_yuezhi ON month_stats(yuezhi)",
        "CREATE INDEX IF NOT EXISTS idx_year_stats_stock ON year_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_year_stats_nianzhi ON year_stats(nianzhi)",
        
        # 双合统计索引
        "CREATE INDEX IF NOT EXISTS idx_shuanghe_day_stock ON shuanghe_day_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_shuanghe_month_stock ON shuanghe_month_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_shuanghe_year_stock ON shuanghe_year_stats(stock_code)",
        
        # 天乙贵人统计索引
        "CREATE INDEX IF NOT EXISTS idx_tianyi_day_stock ON tianyi_day_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_tianyi_month_stock ON tianyi_month_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_tianyi_year_stock ON tianyi_year_stats(stock_code)",
        
        # 十二长生统计索引
        "CREATE INDEX IF NOT EXISTS idx_changsheng_day_stock ON changsheng_day_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_changsheng_month_stock ON changsheng_month_stats(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_changsheng_year_stock ON changsheng_year_stats(stock_code)",
        
        # 日线数据索引
        "CREATE INDEX IF NOT EXISTS idx_daily_stock ON stock_daily_data(stock_code)",
        "CREATE INDEX IF NOT EXISTS idx_daily_date ON stock_daily_data(date)",
        "CREATE INDEX IF NOT EXISTS idx_daily_stock_date ON stock_daily_data(stock_code, date)",
    ]
    
    for sql in indexes:
        try:
            db.execute(sql)
        except sqlite3.OperationalError as e:
            print(f"  警告: {e}")
    
    db.commit()
    print('索引创建完成')


def verify_indexes(db: sqlite3.Connection):
    """验证索引是否创建成功"""
    print('\n索引验证:')
    cursor = db.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")
    indexes = [row[0] for row in cursor.fetchall()]
    print(f"  共创建 {len(indexes)} 个索引")
    for idx in sorted(indexes):
        print(f"    - {idx}")


def main():
    """主函数"""
    print('=' * 60)
    print('数据库初始化工具')
    print('=' * 60)
    
    # 连接数据库
    print(f'\n连接数据库: {DB_PATH}')
    conn = sqlite3.connect(str(DB_PATH))
    
    try:
        # 创建表
        init_tables(conn)
        
        # 创建索引
        create_indexes(conn)
        
        # 验证索引
        verify_indexes(conn)
        
        print('\n' + '=' * 60)
        print('数据库初始化完成!')
        print('=' * 60)
        
    except Exception as e:
        print(f'\n错误: {e}')
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
