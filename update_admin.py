import sqlite3
import os
from datetime import datetime
from app.core.auth import hash_password

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(PROJECT_ROOT, 'stocks.db')

NEW_USERNAME = 'zhaodaniu666'
NEW_PASSWORD = 'zhaodaniu666'

def update_admin():
    print(f'数据库路径: {DB_PATH}')
    
    if not os.path.exists(DB_PATH):
        print('数据库不存在')
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        password_hash = hash_password(NEW_PASSWORD)
        now = datetime.now().isoformat()
        
        cursor.execute(
            '''
            UPDATE users 
            SET username = ?, password_hash = ?, updated_at = ?
            WHERE role = 'admin'
            ''',
            (NEW_USERNAME, password_hash, now)
        )
        
        if cursor.rowcount == 0:
            print('没有找到管理员账号')
        else:
            conn.commit()
            print('管理员账号更新成功！')
            print(f'新用户名: {NEW_USERNAME}')
            print(f'新密码: {NEW_PASSWORD}')
        
    except Exception as e:
        print(f'更新失败: {e}')
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    update_admin()
