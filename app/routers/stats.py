"""
统计数据路由模块
提供统计数据的加载 API 端点
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from database.connection import get_db
from config.constants import validate_table_name, validate_field_name, get_table_and_field, STAT_TYPE_TO_TABLE, STAT_TYPES
from app.core.errors import handle_error
from app.core.helpers import get_pillar_value

router = APIRouter(prefix="/stats", tags=["统计数据"])


class BatchStatsRequest(BaseModel):
    stock_code: str
    stat_types: Optional[List[str]] = None


@router.post("/batch-load")
def batch_load_stats(request: BatchStatsRequest):
    """
    批量加载所有类型的统计数据
    
    - **stock_code**: 股票代码
    - **stat_types**: 可选，指定要加载的统计类型，不指定则加载全部
    """
    try:
        stock_code = request.stock_code
        stat_types_to_load = request.stat_types or [st["suffix"] for st in STAT_TYPES]
        
        results = {}
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            for stat_type in stat_types_to_load:
                try:
                    table, pillar_field = get_table_and_field(stat_type)
                except ValueError:
                    results[stat_type] = {"success": False, "error": f"无效的统计类型: {stat_type}"}
                    continue
                
                try:
                    cursor.execute(
                        f'SELECT {pillar_field} as pillar, total, up, down, flat, up_rate as upRate FROM {table} WHERE stock_code = ?',
                        (stock_code,)
                    )
                    rows = cursor.fetchall()
                    
                    if rows:
                        statistics = []
                        for row in rows:
                            stat = {
                                pillar_field: row['pillar'],
                                'total': row['total'],
                                'up': row['up'],
                                'down': row['down'],
                                'flat': row['flat'],
                                'upRate': row['upRate']
                            }
                            statistics.append(stat)
                        
                        results[stat_type] = {
                            "success": True,
                            "data": {
                                "stockCode": stock_code,
                                "statistics": statistics,
                                "createdAt": datetime.now().isoformat()
                            }
                        }
                    else:
                        results[stat_type] = {"success": False, "error": "统计数据不存在"}
                except Exception as e:
                    results[stat_type] = {"success": False, "error": str(e)}
        
        return {"success": True, "data": results}
    except Exception as e:
        raise handle_error(e, "批量加载统计数据失败")


@router.get("/{stat_type}/load/{file_name}")
def load_stats(stat_type: str, file_name: str):
    """
    加载统计数据
    
    - **stat_type**: 统计类型 (day_guilv, month_guilv, year_guilv等)
    - **file_name**: 文件名，格式为 {stock_code}-{stock_name}-{stat_type}
    """
    try:
        parts = file_name.split('-')
        if len(parts) < 3:
            return {"success": False, "error": "文件名格式错误"}
        
        stock_code = parts[0]
        stock_name = '-'.join(parts[1:-1])
        
        try:
            table, pillar_field = get_table_and_field(stat_type)
        except ValueError as e:
            return {"success": False, "error": str(e)}
        
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                f'SELECT {pillar_field} as pillar, total, up, down, flat, up_rate as upRate FROM {table} WHERE stock_code = ?',
                (stock_code,)
            )
            rows = cursor.fetchall()
            
            if not rows:
                return {"success": False, "error": "统计数据不存在"}
            
            statistics = []
            for row in rows:
                stat = {
                    pillar_field: row['pillar'],
                    'total': row['total'],
                    'up': row['up'],
                    'down': row['down'],
                    'flat': row['flat'],
                    'upRate': row['upRate']
                }
                statistics.append(stat)
            
            result = {
                "stockCode": stock_code,
                "stockName": stock_name,
                "statistics": statistics,
                "createdAt": datetime.now().isoformat()
            }
            
            return {"success": True, "data": result}
    except Exception as e:
        raise handle_error(e, "加载统计数据失败")


@router.get("/load/{file_name}")
def load_stats_compat(file_name: str):
    """兼容旧版API路径"""
    return load_stats('day_guilv', file_name)


@router.get("/yuezhi/load/{file_name}")
def load_stats_yuezhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('month_guilv', file_name)


@router.get("/nianzhi/load/{file_name}")
def load_stats_nianzhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('year_guilv', file_name)


@router.get("/shuanghe/load/{file_name}")
def load_stats_shuanghe(file_name: str):
    """兼容旧版API路径"""
    return load_stats('shuanghe_guilv', file_name)


@router.get("/shuanghe-yuezhi/load/{file_name}")
def load_stats_shuanghe_yuezhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('shuanghe_yuezhi_guilv', file_name)


@router.get("/shuanghe-nianzhi/load/{file_name}")
def load_stats_shuanghe_nianzhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('shuanghe_nianzhi_guilv', file_name)


@router.get("/tianyiguiren/load/{file_name}")
def load_stats_tianyiguiren(file_name: str):
    """兼容旧版API路径"""
    return load_stats('tianyiguiren_guilv', file_name)


@router.get("/tianyiguiren-yuezhi/load/{file_name}")
def load_stats_tianyiguiren_yuezhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('tianyiguiren_yuezhi_guilv', file_name)


@router.get("/tianyiguiren-nianzhi/load/{file_name}")
def load_stats_tianyiguiren_nianzhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('tianyiguiren_nianzhi_guilv', file_name)


@router.get("/changsheng-rizhi/load/{file_name}")
def load_stats_changsheng_rizhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('changsheng_riZhi_guilv', file_name)


@router.get("/changsheng-yuezhi/load/{file_name}")
def load_stats_changsheng_yuezhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('changsheng_yueZhi_guilv', file_name)


@router.get("/changsheng-nianzhi/load/{file_name}")
def load_stats_changsheng_nianzhi(file_name: str):
    """兼容旧版API路径"""
    return load_stats('changsheng_nianZhi_guilv', file_name)
