"""
股票相关路由模块
提供股票数据管理的 API 端点
"""
from fastapi import APIRouter, Query, HTTPException

from database.connection import get_db
from app.core.errors import handle_error

router = APIRouter(prefix="/stocks", tags=["股票管理"])


@router.get("/search")
def search_stocks(q: str = Query(..., description="搜索关键词")):
    """
    搜索股票
    
    - **q**: 搜索关键词，可以是股票代码或名称
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            search_pattern = f"%{q}%"
            cursor.execute(
                'SELECT code as stockCode, name as stockName FROM stocks WHERE code LIKE ? OR name LIKE ? LIMIT 50',
                (search_pattern, search_pattern)
            )
            stocks = cursor.fetchall()
            
            result = [dict(stock) for stock in stocks]
            return {"success": True, "data": result}
    except Exception as e:
        raise handle_error(e, "搜索股票失败")


@router.get("/with-listing")
def get_stocks_with_listing():
    """获取股票列表（带上市信息）"""
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                '''
                SELECT s.code as stockCode, s.name as stockName, 
                       f.listing_date as listingDate, f.full_bazi as fullBazi,
                       f.day_pillar as dayPillar, f.month_pillar as monthPillar, f.year_pillar as yearPillar
                FROM stocks s
                LEFT JOIN stock_full_data f ON s.code = f.stock_code
                ORDER BY s.code
                '''
            )
            stocks = cursor.fetchall()
            
            result = []
            for stock in stocks:
                stock_dict = dict(stock)
                stock_dict['isComplete'] = bool(stock_dict.get('fullBazi'))
                result.append(stock_dict)
            
            return {"success": True, "data": result}
    except Exception as e:
        raise handle_error(e, "获取股票列表失败")


@router.get("/load-full")
def load_stock_full(code: str = Query(..., description="股票代码"), name: str = Query(..., description="股票名称")):
    """
    加载股票完整数据
    
    - **code**: 股票代码
    - **name**: 股票名称
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                '''SELECT stock_code, stock_name, listing_date, day_pillar, month_pillar, year_pillar, hour_pillar, full_bazi 
                   FROM stock_full_data WHERE stock_code = ?''',
                (code,)
            )
            stock_data = cursor.fetchone()
            
            if not stock_data:
                return {"success": False, "error": "股票数据不存在"}
            
            date_parts = stock_data['listing_date'].split('-')
            result = {
                "stockCode": stock_data['stock_code'],
                "stockName": stock_data['stock_name'],
                "listingInfo": {
                    "date": stock_data['listing_date'],
                    "year": int(date_parts[0]),
                    "month": int(date_parts[1]),
                    "day": int(date_parts[2]),
                    "dayPillar": stock_data['day_pillar'],
                    "monthPillar": stock_data['month_pillar'],
                    "yearPillar": stock_data['year_pillar'],
                    "hourPillar": stock_data['hour_pillar'],
                    "fullBazi": stock_data['full_bazi']
                },
                "dayData": []
            }
            
            return {"success": True, "data": result}
    except Exception as e:
        raise handle_error(e, "加载股票数据失败")
