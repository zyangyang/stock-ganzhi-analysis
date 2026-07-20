"""
认证路由模块
提供登录、登出、获取当前用户等 API
"""
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer
from typing import Optional

from app.core.auth import (
    verify_password,
    create_access_token,
    decode_access_token,
    get_token_expire_minutes
)
from app.models.schemas import UserLogin, Token, UserResponse, TokenData
from database.connection import get_db

router = APIRouter(prefix="/auth", tags=["认证"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


async def get_current_user(token: Optional[str] = Depends(oauth2_scheme)) -> TokenData:
    """
    获取当前用户（用于依赖注入）
    
    Args:
        token: JWT Token
        
    Returns:
        TokenData: 用户信息
        
    Raises:
        HTTPException: 认证失败时抛出
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    if not token:
        raise credentials_exception
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id_str = payload.get("sub")
    username = payload.get("username")
    role = payload.get("role")
    
    if user_id_str is None or username is None:
        raise credentials_exception
    
    try:
        user_id = int(user_id_str)
    except (ValueError, TypeError):
        raise credentials_exception
    
    token_data = TokenData(user_id=user_id, username=username, role=role)
    
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, username, role, status FROM users WHERE id = ?',
            (user_id,)
        )
        user = cursor.fetchone()
        
        if not user:
            raise credentials_exception
        
        if user['status'] != 'active':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="账号已被禁用，请联系管理员"
            )
    
    return token_data


async def get_current_admin(token: Optional[str] = Depends(oauth2_scheme)) -> TokenData:
    """
    获取当前管理员用户（用于依赖注入）
    
    Args:
        token: JWT Token
        
    Returns:
        TokenData: 管理员用户信息
        
    Raises:
        HTTPException: 非管理员时抛出
    """
    user = await get_current_user(token)
    
    if user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    
    return user


@router.post("/login", response_model=Token)
def login(login_data: UserLogin):
    """
    用户登录
    
    - **username**: 用户名
    - **password**: 密码
    
    返回 JWT Token
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT id, username, password_hash, role, status FROM users WHERE username = ?',
                (login_data.username,)
            )
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户名或密码错误"
                )
            
            if user['status'] != 'active':
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="账号已被禁用，请联系管理员"
                )
            
            if not verify_password(login_data.password, user['password_hash']):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户名或密码错误"
                )
            
            access_token = create_access_token(
                user_id=user['id'],
                username=user['username'],
                role=user['role']
            )
            
            expires_in = get_token_expire_minutes() * 60
            
            return Token(
                access_token=access_token,
                token_type="bearer",
                expires_in=expires_in
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录失败: {str(e)}"
        )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: TokenData = Depends(get_current_user)):
    """
    获取当前登录用户信息
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                '''SELECT id, username, role, status, remark, created_at, updated_at
                   FROM users WHERE id = ?''',
                (current_user.user_id,)
            )
            user = cursor.fetchone()
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="用户不存在"
                )
            
            return UserResponse(
                id=user['id'],
                username=user['username'],
                role=user['role'],
                status=user['status'],
                remark=user['remark'],
                created_at=user['created_at'],
                updated_at=user['updated_at']
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户信息失败: {str(e)}"
        )
