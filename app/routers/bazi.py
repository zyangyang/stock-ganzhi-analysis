"""
八字计算路由模块
提供八字相关的 API 端点
"""
from datetime import datetime
from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    DateRequest, BatchDateRequest,
    BaziResponse, BatchBaziResponse
)
from services.bazi_service import BaziService
from app.core.errors import handle_error

router = APIRouter(prefix="/bazi", tags=["八字计算"])

service = BaziService()


@router.post("/single", response_model=BaziResponse)
def convert_single_date(request: DateRequest):
    """
    转换单个公历日期为八字
    
    - **date**: 日期字符串，支持多种格式
      - 完整格式: "2023-01-01 12:00:00"
      - 短格式: "2023-01-01"
      - 其他格式: "2023/01/01 12:00"
    """
    try:
        result = service.convert_single(request.date)
        return BaziResponse(**result.to_dict())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise handle_error(e, "转换单个日期失败")


@router.post("/batch", response_model=BatchBaziResponse)
def convert_batch_dates(request: BatchDateRequest):
    """
    批量转换公历日期为八字
    
    - **dates**: 日期字符串列表，每个元素支持多种格式
    """
    try:
        results = service.convert_batch(request.dates)
        response_results = [BaziResponse(**result.to_dict()) for result in results]
        statistics = service.get_statistics(results)
        return BatchBaziResponse(results=response_results, statistics=statistics)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise handle_error(e, "批量转换日期失败")


@router.get("/test")
def test_bazi():
    """
    测试八字计算
    返回当前时间的八字
    """
    try:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        result = service.convert_single(current_time)
        return BaziResponse(**result.to_dict())
    except Exception as e:
        raise handle_error(e, "测试八字计算失败")
