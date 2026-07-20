"""
管理员路由模块
提供用户管理 API（增删改查、禁用/启用、重置密码）
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, status

from app.core.auth import hash_password
from app.models.schemas import UserCreate, UserResponse, TokenData, PasswordReset
from app.routers.auth import get_current_admin
from database.connection import get_db

router = APIRouter(prefix="/admin", tags=["管理员"])


@router.get("/users")
def get_users(current_admin: TokenData = Depends(get_current_admin)):
    """
    获取用户列表（仅管理员可访问）
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                '''SELECT id, username, role, status, remark, created_at, updated_at
                   FROM users ORDER BY id DESC'''
            )
            users = cursor.fetchall()
            
            result = []
            for user in users:
                result.append({
                    "id": user['id'],
                    "username": user['username'],
                    "role": user['role'],
                    "status": user['status'],
                    "remark": user['remark'],
                    "created_at": user['created_at'],
                    "updated_at": user['updated_at']
                })
            
            return {"success": True, "data": result}
            
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户列表失败: {str(e)}"
        )


@router.post("/users")
def create_user(
    user_data: UserCreate,
    current_admin: TokenData = Depends(get_current_admin)
):
    """
    创建新用户（仅管理员可访问）
    
    - **username**: 用户名
    - **password**: 密码（至少6位）
    - **role**: 角色（admin/user），默认为 user
    - **remark**: 备注（可选）
    """
    try:
        if user_data.role not in ['admin', 'user']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="角色必须是 'admin' 或 'user'"
            )
        
        now = datetime.now().isoformat()
        password_hash = hash_password(user_data.password)
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM users WHERE username = ?', (user_data.username,))
            if cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="用户名已存在"
                )
            
            cursor.execute(
                '''INSERT INTO users (username, password_hash, role, status, remark, created_at)
                   VALUES (?, ?, ?, 'active', ?, ?)''',
                (user_data.username, password_hash, user_data.role, user_data.remark, now)
            )
            conn.commit()
            
            user_id = cursor.lastrowid
            
            return {
                "success": True,
                "data": {
                    "id": user_id,
                    "username": user_data.username,
                    "role": user_data.role,
                    "status": "active",
                    "remark": user_data.remark,
                    "created_at": now
                }
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建用户失败: {str(e)}"
        )


@router.put("/users/{user_id}/status")
def toggle_user_status(
    user_id: int,
    current_admin: TokenData = Depends(get_current_admin)
):
    """
    切换用户状态（启用/禁用）（仅管理员可访问）
    
    - **user_id**: 用户ID
    """
    try:
        if user_id == current_admin.user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能禁用自己的账号"
            )
        
        now = datetime.now().isoformat()
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT id, status FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )
            
            new_status = 'disabled' if user['status'] == 'active' else 'active'
            
            cursor.execute(
                'UPDATE users SET status = ?, updated_at = ? WHERE id = ?',
                (new_status, now, user_id)
            )
            conn.commit()
            
            return {
                "success": True,
                "data": {
                    "id": user_id,
                    "status": new_status
                }
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新用户状态失败: {str(e)}"
        )


@router.put("/users/{user_id}/password")
def reset_password(
    user_id: int,
    password_data: PasswordReset,
    current_admin: TokenData = Depends(get_current_admin)
):
    """
    重置用户密码（仅管理员可访问）
    
    - **user_id**: 用户ID
    - **password**: 新密码（至少6位）
    """
    try:
        now = datetime.now().isoformat()
        password_hash = hash_password(password_data.password)
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
            if not cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )
            
            cursor.execute(
                'UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?',
                (password_hash, now, user_id)
            )
            conn.commit()
            
            return {
                "success": True,
                "message": "密码重置成功"
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"重置密码失败: {str(e)}"
        )


@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    current_admin: TokenData = Depends(get_current_admin)
):
    """
    删除用户（仅管理员可访问）
    
    - **user_id**: 用户ID
    """
    try:
        if user_id == current_admin.user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能删除自己的账号"
            )
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
            if not cursor.fetchone():
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )
            
            cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
            conn.commit()
            
            return {
                "success": True,
                "message": "用户删除成功"
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除用户失败: {str(e)}"
        )
