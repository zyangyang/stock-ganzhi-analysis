#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用户表迁移脚本
创建 users 表用于登录认证
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

PROJECT_ROOT = Path(__file__).parent.parent
DB_PATH = PROJECT_ROOT / "stocks.db"


def create_users_table(db: sqlite3.Connection):
    """创建 users 表"""
    print('正在创建 users 表...')
    
    db.execute('PRAGMA foreign_keys = ON')
    
    sql = '''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            status TEXT NOT NULL DEFAULT 'active',
            remark TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT,
            CHECK (role IN ('admin', 'user')),
            CHECK (status IN ('active', 'disabled'))
        )
    '''
    
    db.execute(sql)
    db.commit()
    print('users 表创建完成')


def create_indexes(db: sqlite3.Connection):
    """创建索引"""
    print('正在创建索引...')
    
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)",
        "CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)",
        "CREATE INDEX IF NOT EXISTS idx_users_role ON users(role)",
    ]
    
    for sql in indexes:
        try:
            db.execute(sql)
        except sqlite3.OperationalError as e:
            print(f"  警告: {e}")
    
    db.commit()
    print('索引创建完成')


def verify_table(db: sqlite3.Connection):
    """验证表结构"""
    print('\n验证表结构:')
    
    cursor = db.execute("PRAGMA table_info(users)")
    columns = cursor.fetchall()
    print(f"  users 表共有 {len(columns)} 个字段:")
    for col in columns:
        print(f"    - {col['name']}: {col['type']}")


def main():
    """主函数"""
    print('=' * 60)
    print('用户表迁移工具')
    print('=' * 60)
    
    print(f'\n连接数据库: {DB_PATH}')
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    
    try:
        create_users_table(conn)
        create_indexes(conn)
        verify_table(conn)
        
        print('\n' + '=' * 60)
        print('用户表迁移完成!')
        print('=' * 60)
        
    except Exception as e:
        print(f'\n错误: {e}')
        import traceback
        traceback.print_exc()
    finally:
        conn.close()


if __name__ == '__main__':
    main()
