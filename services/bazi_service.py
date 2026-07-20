"""
八字业务服务
"""
from datetime import datetime
from typing import List, Union, Optional

from core.calculator import BaziCalculator
from core.models import BaziResult, DateTimeInfo
from .date_parser import DateParser


class BaziService:
    """八字业务服务"""
    
    def __init__(self, calculator: Optional[BaziCalculator] = None):
        """
        初始化服务
        
        Args:
            calculator: 八字计算器实例，为None则创建新实例
        """
        self.calculator = calculator or BaziCalculator()
        self.date_parser = DateParser()
    
    def convert_single(self, date_val: Union[str, datetime]) -> BaziResult:
        """
        转换单个日期为八字
        
        Args:
            date_val: 日期值
        
        Returns:
            BaziResult: 计算结果
        """
        try:
            datetime_info = self.date_parser.parse(date_val)
            result = self.calculator.calculate(
                datetime_info.year,
                datetime_info.month,
                datetime_info.day,
                datetime_info.hour,
                datetime_info.minute
            )
            return result
        except Exception as e:
            # 创建错误结果
            return BaziResult.error_result(
                DateTimeInfo(0, 0, 0, 0, 0),
                str(e)
            )
    
    def convert_batch(self, dates: List[Union[str, datetime]]) -> List[BaziResult]:
        """
        批量转换日期为八字
        
        Args:
            dates: 日期列表
        
        Returns:
            List[BaziResult]: 计算结果列表
        """
        results = []
        for date_val in dates:
            result = self.convert_single(date_val)
            results.append(result)
        return results
    
    def get_statistics(self, results: List[BaziResult]) -> dict:
        """
        获取转换统计信息
        
        Args:
            results: 计算结果列表
        
        Returns:
            dict: 统计信息
        """
        total = len(results)
        success = sum(1 for r in results if r.success)
        failed = total - success
        
        return {
            'total': total,
            'success': success,
            'failed': failed,
            'success_rate': success / total if total > 0 else 0
        }
