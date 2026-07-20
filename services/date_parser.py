"""
日期解析服务
"""
from datetime import datetime
from typing import Union, Optional
import pandas as pd

from core.models import DateTimeInfo
from config.settings import DEFAULT_DATE_FORMAT, DATE_FORMAT_SHORT


class DateParser:
    """日期解析器"""
    
    @staticmethod
    def parse(date_val: Union[str, datetime, pd.Timestamp]) -> DateTimeInfo:
        """
        解析日期值为 DateTimeInfo
        
        Args:
            date_val: 日期值（字符串、datetime对象或pandas Timestamp）
        
        Returns:
            DateTimeInfo: 解析后的日期时间信息
        
        Raises:
            ValueError: 解析失败时抛出
        """
        if isinstance(date_val, DateTimeInfo):
            return date_val
        
        if isinstance(date_val, datetime):
            return DateTimeInfo(
                year=date_val.year,
                month=date_val.month,
                day=date_val.day,
                hour=date_val.hour,
                minute=date_val.minute
            )
        
        if isinstance(date_val, str):
            return DateParser._parse_string(date_val)
        
        # 尝试使用 pandas 转换
        try:
            dt = pd.to_datetime(date_val)
            return DateTimeInfo(
                year=dt.year,
                month=dt.month,
                day=dt.day,
                hour=dt.hour,
                minute=dt.minute
            )
        except Exception as e:
            raise ValueError(f"无法解析日期值: {date_val}, 错误: {e}")
    
    @staticmethod
    def _parse_string(date_str: str) -> DateTimeInfo:
        """解析字符串日期"""
        date_str = date_str.strip()
        
        # 尝试完整格式
        if ' ' in date_str:
            try:
                dt = datetime.strptime(date_str, DEFAULT_DATE_FORMAT)
                return DateTimeInfo(dt.year, dt.month, dt.day, dt.hour, dt.minute)
            except ValueError:
                pass
            
            # 尝试其他常见格式
            formats = [
                '%Y-%m-%d %H:%M',
                '%Y/%m/%d %H:%M:%S',
                '%Y/%m/%d %H:%M',
                '%d-%m-%Y %H:%M:%S',
                '%d/%m/%Y %H:%M:%S',
            ]
            for fmt in formats:
                try:
                    dt = datetime.strptime(date_str, fmt)
                    return DateTimeInfo(dt.year, dt.month, dt.day, dt.hour, dt.minute)
                except ValueError:
                    continue
        
        # 尝试短格式（只有日期）
        short_formats = [
            DATE_FORMAT_SHORT,
            '%Y/%m/%d',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%m/%d/%Y',
        ]
        for fmt in short_formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                return DateTimeInfo(dt.year, dt.month, dt.day, 0, 0)
            except ValueError:
                continue
        
        raise ValueError(f"无法解析日期字符串: {date_str}")
    
    @staticmethod
    def try_parse(date_val: Union[str, datetime, pd.Timestamp]) -> Optional[DateTimeInfo]:
        """
        尝试解析日期，失败返回 None
        
        Args:
            date_val: 日期值
        
        Returns:
            DateTimeInfo 或 None
        """
        try:
            return DateParser.parse(date_val)
        except ValueError:
            return None
