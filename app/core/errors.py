"""
错误处理模块
"""
from fastapi import HTTPException


def handle_error(error: Exception, message: str = "操作失败"):
    """
    统一处理异常并转换为 HTTPException
    
    Args:
        error: 原始异常
        message: 错误消息前缀
        
    Returns:
        HTTPException
    """
    if isinstance(error, HTTPException):
        return error
    
    detail = f"{message}: {str(error)}"
    return HTTPException(status_code=500, detail=detail)
