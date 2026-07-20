"""
辅助函数模块
提供通用的辅助函数
"""
from app.models.schemas import StatisticItem


def get_pillar_value(stat: StatisticItem, pillar_field: str) -> str:
    """
    获取柱值，支持多种字段名
    
    Args:
        stat: 统计项对象
        pillar_field: 字段名（如 'rizhi', 'yuezhi' 等）
        
    Returns:
        str: 柱值字符串
    """
    value = getattr(stat, pillar_field, None)
    if value:
        return value
    return getattr(stat, 'pillar', '')
