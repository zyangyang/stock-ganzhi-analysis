"""
数据模型定义
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class DateTimeInfo:
    """日期时间信息"""
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    
    def to_tuple(self) -> tuple:
        """转换为元组 (year, month, day, hour, minute)"""
        return (self.year, self.month, self.day, self.hour, self.minute)
    
    def __str__(self) -> str:
        return f"{self.year}-{self.month:02d}-{self.day:02d} {self.hour:02d}:{self.minute:02d}"


@dataclass
class BaziPillars:
    """八字四柱"""
    year_pillar: str
    month_pillar: str
    day_pillar: str
    hour_pillar: str
    
    @property
    def full_bazi(self) -> str:
        """完整八字字符串"""
        return f"{self.year_pillar} {self.month_pillar} {self.day_pillar} {self.hour_pillar}"
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'year_pillar': self.year_pillar,
            'month_pillar': self.month_pillar,
            'day_pillar': self.day_pillar,
            'hour_pillar': self.hour_pillar,
            'full_bazi': self.full_bazi
        }


@dataclass
class BaziResult:
    """八字计算结果"""
    datetime_info: DateTimeInfo
    pillars: BaziPillars
    jie_qi: str
    success: bool = True
    error_message: Optional[str] = None
    
    @classmethod
    def success_result(cls, datetime_info: DateTimeInfo, pillars: BaziPillars, jie_qi: str) -> 'BaziResult':
        """创建成功结果"""
        return cls(
            datetime_info=datetime_info,
            pillars=pillars,
            jie_qi=jie_qi,
            success=True
        )
    
    @classmethod
    def error_result(cls, datetime_info: DateTimeInfo, error_message: str) -> 'BaziResult':
        """创建错误结果"""
        return cls(
            datetime_info=datetime_info,
            pillars=BaziPillars('Error', 'Error', 'Error', 'Error'),
            jie_qi='Error',
            success=False,
            error_message=error_message
        )
    
    def to_dict(self) -> dict:
        """转换为字典"""
        result = {
            'datetime': str(self.datetime_info),
            'year': self.datetime_info.year,
            'month': self.datetime_info.month,
            'day': self.datetime_info.day,
            'hour': self.datetime_info.hour,
            'minute': self.datetime_info.minute,
            'year_pillar': self.pillars.year_pillar,
            'month_pillar': self.pillars.month_pillar,
            'day_pillar': self.pillars.day_pillar,
            'hour_pillar': self.pillars.hour_pillar,
            'full_bazi': self.pillars.full_bazi,
            'jie_qi': self.jie_qi,
            'success': self.success
        }
        if self.error_message:
            result['error'] = self.error_message
        return result
