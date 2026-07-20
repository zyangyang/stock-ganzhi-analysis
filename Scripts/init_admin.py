import sqlite3
import sys
import os
from datetime import datetime

from app.core.auth import hash_password

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.getenv('DB_PATH', os.path.join(PROJECT_ROOT, 'stocks.db'))

DEFAULT_USERNAME = 'zhaodaniu666'
DEFAULT_PASSWORD = 'zhaodaniu666'

def init_admin():
    print(f'数据库路径: {DB_PATH}')
    
    if not os.path.exists(DB_PATH):
        print('数据库不存在，请先创建数据库表')
        sys.exit(1)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            'SELECT id FROM users WHERE username = ?',
            (DEFAULT_USERNAME,)
        )
        existing = cursor.fetchone()
        
        if existing:
            print(f'管理员账号 "{DEFAULT_USERNAME}" 已存在')
            print(f'密码: {DEFAULT_PASSWORD}')
            print('如果忘记密码，请删除该用户后重新运行此脚本')
            return
        
        password_hash = hash_password(DEFAULT_PASSWORD)
        now = datetime.now().isoformat()
        
        cursor.execute(
            '''
            INSERT INTO users (username, password_hash, role, status, remark, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                DEFAULT_USERNAME,
                password_hash,
                'admin',
                'active',
                '系统管理员',
                now,
                now
            )
        )
        
        conn.commit()
        
        print('管理员账号创建成功！')
        print(f'用户名: {DEFAULT_USERNAME}')
        print(f'密码: {DEFAULT_PASSWORD}')
        print('请登录后立即修改密码！')
        
    except sqlite3.OperationalError as e:
        print(f'错误: {e}')
        print('请先运行 add_users_table.py 创建 users 表')
        sys.exit(1)
    except Exception as e:
        print(f'创建管理员失败: {e}')
        conn.rollback()
        sys.exit(1)
    finally:
        conn.close()

if __name__ == '__main__':
    init_admin()
