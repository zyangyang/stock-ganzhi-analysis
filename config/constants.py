"""
项目常量定义
集中管理所有配置和映射表
"""

# =============================================================================
# 数据库表名映射
# =============================================================================

TABLE_MAP = {
    'day_guilv': 'day_stats',
    'month_guilv': 'month_stats',
    'year_guilv': 'year_stats',
    'shuanghe_guilv': 'shuanghe_day_stats',
    'shuanghe_yuezhi_guilv': 'shuanghe_month_stats',
    'shuanghe_nianzhi_guilv': 'shuanghe_year_stats',
    'tianyiguiren_guilv': 'tianyi_day_stats',
    'tianyiguiren_yuezhi_guilv': 'tianyi_month_stats',
    'tianyiguiren_nianzhi_guilv': 'tianyi_year_stats',
    'changsheng_riZhi_guilv': 'changsheng_day_stats',
    'changsheng_yueZhi_guilv': 'changsheng_month_stats',
    'changsheng_nianZhi_guilv': 'changsheng_year_stats'
}

# 反向映射
REVERSE_TABLE_MAP = {v: k for k, v in TABLE_MAP.items()}

# =============================================================================
# 字段名映射
# =============================================================================

FIELD_MAP = {
    'day_stats': 'rizhi',
    'month_stats': 'yuezhi',
    'year_stats': 'nianzhi',
    'shuanghe_day_stats': 'shuanghe_rizhi',
    'shuanghe_month_stats': 'shuanghe_yuezhi',
    'shuanghe_year_stats': 'shuanghe_nianzhi',
    'tianyi_day_stats': 'tianyi_rizhi',
    'tianyi_month_stats': 'tianyi_yuezhi',
    'tianyi_year_stats': 'tianyi_nianzhi',
    'changsheng_day_stats': 'changsheng_rizhi',
    'changsheng_month_stats': 'changsheng_yuezhi',
    'changsheng_year_stats': 'changsheng_nianzhi'
}

# 允许的数据库表名（用于安全校验）
ALLOWED_TABLES = set(TABLE_MAP.values())

# 允许的字段名（用于安全校验）
ALLOWED_FIELDS = set(FIELD_MAP.values())

# =============================================================================
# 统计类型配置
# =============================================================================

STAT_TYPES = [
    {"suffix": "day_guilv", "table": "day_stats", "pillarField": "rizhi"},
    {"suffix": "month_guilv", "table": "month_stats", "pillarField": "yuezhi"},
    {"suffix": "year_guilv", "table": "year_stats", "pillarField": "nianzhi"},
    {"suffix": "shuanghe_guilv", "table": "shuanghe_day_stats", "pillarField": "shuanghe_rizhi"},
    {"suffix": "shuanghe_yuezhi_guilv", "table": "shuanghe_month_stats", "pillarField": "shuanghe_yuezhi"},
    {"suffix": "shuanghe_nianzhi_guilv", "table": "shuanghe_year_stats", "pillarField": "shuanghe_nianzhi"},
    {"suffix": "tianyiguiren_guilv", "table": "tianyi_day_stats", "pillarField": "tianyi_rizhi"},
    {"suffix": "tianyiguiren_yuezhi_guilv", "table": "tianyi_month_stats", "pillarField": "tianyi_yuezhi"},
    {"suffix": "tianyiguiren_nianzhi_guilv", "table": "tianyi_year_stats", "pillarField": "tianyi_nianzhi"},
    {"suffix": "changsheng_riZhi_guilv", "table": "changsheng_day_stats", "pillarField": "changsheng_rizhi"},
    {"suffix": "changsheng_yueZhi_guilv", "table": "changsheng_month_stats", "pillarField": "changsheng_yuezhi"},
    {"suffix": "changsheng_nianZhi_guilv", "table": "changsheng_year_stats", "pillarField": "changsheng_nianzhi"}
]

# =============================================================================
# API 路径映射
# =============================================================================

SAVE_TYPE_MAP = {
    '/stats/save': 'day_guilv',
    '/stats/save-yuezhi': 'month_guilv',
    '/stats/save-nianzhi': 'year_guilv',
    '/stats/save-shuanghe': 'shuanghe_guilv',
    '/stats/save-shuanghe-yuezhi': 'shuanghe_yuezhi_guilv',
    '/stats/save-shuanghe-nianzhi': 'shuanghe_nianzhi_guilv',
    '/stats/save-tianyiguiren': 'tianyiguiren_guilv',
    '/stats/save-tianyiguiren-yuezhi': 'tianyiguiren_yuezhi_guilv',
    '/stats/save-tianyiguiren-nianzhi': 'tianyiguiren_nianzhi_guilv',
    '/stats/save-changsheng': 'changsheng_riZhi_guilv',
    '/stats/save-changsheng-yuezhi': 'changsheng_yueZhi_guilv',
    '/stats/save-changsheng-nianzhi': 'changsheng_nianZhi_guilv'
}

# =============================================================================
# 统计类型到表名的映射（用于加载统计数据的 API）
# =============================================================================

STAT_TYPE_TO_TABLE = {
    # 基础柱统计 - 匹配前端请求的 stat_type
    'day_guilv': 'day_stats',
    'month_guilv': 'month_stats',
    'year_guilv': 'year_stats',
    # 双合统计
    'shuanghe_guilv': 'shuanghe_day_stats',
    'shuanghe_yuezhi_guilv': 'shuanghe_month_stats',
    'shuanghe_nianzhi_guilv': 'shuanghe_year_stats',
    # 天乙贵人统计
    'tianyiguiren_guilv': 'tianyi_day_stats',
    'tianyiguiren_yuezhi_guilv': 'tianyi_month_stats',
    'tianyiguiren_nianzhi_guilv': 'tianyi_year_stats',
    # 十二长生统计
    'changsheng_riZhi_guilv': 'changsheng_day_stats',
    'changsheng_yueZhi_guilv': 'changsheng_month_stats',
    'changsheng_nianZhi_guilv': 'changsheng_year_stats',
    # 保留旧版映射以兼容
    'load': 'day_stats',
    'yuezhi': 'month_stats',
    'nianzhi': 'year_stats',
    'shuanghe': 'shuanghe_day_stats',
    'shuanghe-yuezhi': 'shuanghe_month_stats',
    'shuanghe-nianzhi': 'shuanghe_year_stats',
    'tianyiguiren': 'tianyi_day_stats',
    'tianyiguiren-yuezhi': 'tianyi_month_stats',
    'tianyiguiren-nianzhi': 'tianyi_year_stats',
    'changsheng-rizhi': 'changsheng_day_stats',
    'changsheng-yuezhi': 'changsheng_month_stats',
    'changsheng-nianzhi': 'changsheng_year_stats'
}

# =============================================================================
# 安全校验函数
# =============================================================================

def validate_table_name(table_name: str) -> bool:
    """
    验证表名是否在允许列表中
    
    Args:
        table_name: 要验证的表名
        
    Returns:
        bool: 是否有效
    """
    return table_name in ALLOWED_TABLES


def validate_field_name(field_name: str) -> bool:
    """
    验证字段名是否在允许列表中
    
    Args:
        field_name: 要验证的字段名
        
    Returns:
        bool: 是否有效
    """
    return field_name in ALLOWED_FIELDS


def get_table_and_field(stat_type: str) -> tuple[str, str]:
    """
    安全地获取表名和字段名
    
    Args:
        stat_type: 统计类型
        
    Returns:
        tuple: (表名, 字段名)
        
    Raises:
        ValueError: 如果统计类型无效
    """
    table = STAT_TYPE_TO_TABLE.get(stat_type)
    if not table:
        raise ValueError(f"无效的统计类型: {stat_type}")
    
    field = FIELD_MAP.get(table)
    if not field:
        raise ValueError(f"无法找到字段映射: {table}")
    
    return table, field
