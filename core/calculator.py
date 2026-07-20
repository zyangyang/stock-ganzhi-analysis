"""
八字计算核心模块
基于精确的节气数据计算八字
"""
from datetime import datetime
from typing import Dict, Tuple, List

from .models import DateTimeInfo, BaziPillars, BaziResult
from config.settings import (
    TIAN_GAN, DI_ZHI, MONTH_ZHI_MAP,
    YEAR_GAN_TO_MONTH_START, DAY_GAN_TO_HOUR_START,
    BASE_DATE_YEAR, BASE_DATE_MONTH, BASE_DATE_DAY,
    BASE_DATE_GAN_OFFSET, BASE_DATE_ZHI_OFFSET,
    SUPPORTED_YEAR_START, SUPPORTED_YEAR_END,
    load_jie_qi_data
)


class BaziCalculator:
    """八字计算器"""
    
    def __init__(self):
        """初始化计算器，加载节气数据"""
        self.jie_qi_data = load_jie_qi_data()
        self._base_date = datetime(BASE_DATE_YEAR, BASE_DATE_MONTH, BASE_DATE_DAY)
    
    def calculate(self, year: int, month: int, day: int, hour: int, minute: int = 0) -> BaziResult:
        """
        计算八字
        
        Args:
            year: 年
            month: 月
            day: 日
            hour: 时
            minute: 分（可选）
        
        Returns:
            BaziResult: 计算结果
        """
        try:
            # 验证年份范围
            if year < SUPPORTED_YEAR_START or year > SUPPORTED_YEAR_END:
                raise ValueError(f"年份 {year} 不在支持范围内 ({SUPPORTED_YEAR_START}-{SUPPORTED_YEAR_END})")
            
            datetime_info = DateTimeInfo(year, month, day, hour, minute)
            
            # 计算年柱（以立春为界）
            year_gz = self._get_year_gan_zhi(year, month, day, hour, minute)
            
            # 查找当前节气
            jie_qi_name = self._find_jie_qi(year, month, day, hour, minute)
            
            # 计算月柱
            month_zhi = self._get_month_zhi_by_jie_qi(jie_qi_name)
            month_gan = self._get_month_gan(year_gz, month_zhi)
            month_gz = month_gan + month_zhi
            
            # 计算日柱
            day_gz = self._get_day_gan_zhi(year, month, day)
            
            # 计算时柱
            hour_zhi = self._get_hour_zhi(hour)
            hour_gan = self._get_hour_gan(day_gz, hour_zhi)
            hour_gz = hour_gan + hour_zhi
            
            pillars = BaziPillars(year_gz, month_gz, day_gz, hour_gz)
            
            return BaziResult.success_result(datetime_info, pillars, jie_qi_name)
            
        except Exception as e:
            datetime_info = DateTimeInfo(year, month, day, hour, minute)
            return BaziResult.error_result(datetime_info, str(e))
    
    def _get_year_gan_zhi(self, year: int, month: int, day: int, hour: int, minute: int) -> str:
        """计算年柱干支（以立春为界）"""
        jie_qi_data = self.jie_qi_data.get(year, {})
        li_chun = jie_qi_data.get('立春')
        
        if li_chun:
            lc_month, lc_day, lc_hour, lc_minute = li_chun
            # 如果在立春之前，则年柱属于上一年
            if (month, day, hour, minute) < (lc_month, lc_day, lc_hour, lc_minute):
                year = year - 1
        
        gan_idx = (year - 4) % 10
        zhi_idx = (year - 4) % 12
        return TIAN_GAN[gan_idx] + DI_ZHI[zhi_idx]
    
    def _find_jie_qi(self, year: int, month: int, day: int, hour: int, minute: int) -> str:
        """查找当前日期所在的节气区间"""
        # 对于1月和2月，需要检查上一年的节气
        if month <= 2:
            # 先检查上一年的节气
            if year - 1 in self.jie_qi_data:
                prev_year_jie_qi = self.jie_qi_data[year - 1]
                # 将上一年的节气按时间排序
                prev_jie_qi_list = []
                for name, (m, d, h, min_val) in prev_year_jie_qi.items():
                    prev_jie_qi_list.append((m, d, h, min_val, name))
                prev_jie_qi_list.sort()
                
                # 检查当前日期是否在上一年的某个节气区间内
                for i in range(len(prev_jie_qi_list)):
                    current_qi = prev_jie_qi_list[i]
                    m, d, h, min_val, name = current_qi
                    
                    # 构建日期元组
                    current_qi_date = (m, d, h, min_val)
                    input_date = (month, day, hour, minute)
                    
                    # 检查当前日期是否在当前节气之后
                    if input_date >= current_qi_date:
                        # 如果是最后一个节气，直接返回
                        if i == len(prev_jie_qi_list) - 1:
                            return name
                        # 检查是否在下一个节气之前
                        next_qi = prev_jie_qi_list[i + 1]
                        next_qi_date = (next_qi[0], next_qi[1], next_qi[2], next_qi[3])
                        if input_date < next_qi_date:
                            return name
        
        # 检查当年的节气
        if year not in self.jie_qi_data:
            raise ValueError(f"年份 {year} 不在支持范围内")
        
        jie_qi_data = self.jie_qi_data[year]
        
        # 将节气按时间排序
        jie_qi_list = []
        for name, (m, d, h, min_val) in jie_qi_data.items():
            jie_qi_list.append((m, d, h, min_val, name))
        jie_qi_list.sort()
        
        # 查找当前日期所在的节气区间
        for i in range(len(jie_qi_list)):
            current_qi = jie_qi_list[i]
            m, d, h, min_val, name = current_qi
            
            # 构建日期元组
            current_qi_date = (m, d, h, min_val)
            input_date = (month, day, hour, minute)
            
            # 检查当前日期是否在当前节气之后
            if input_date >= current_qi_date:
                # 如果是最后一个节气，直接返回
                if i == len(jie_qi_list) - 1:
                    return name
                # 检查是否在下一个节气之前
                next_qi = jie_qi_list[i + 1]
                next_qi_date = (next_qi[0], next_qi[1], next_qi[2], next_qi[3])
                if input_date < next_qi_date:
                    return name
        
        # 默认返回小寒
        return '小寒'
    
    def _get_month_zhi_by_jie_qi(self, jie_qi_name: str) -> str:
        """根据节气获取月支"""
        # 节气到月支的映射
        jie_qi_to_month = {
            '大雪': '子', '冬至': '子',
            '小寒': '丑', '大寒': '丑',
            '立春': '寅', '雨水': '寅',
            '惊蛰': '卯', '春分': '卯',
            '清明': '辰', '谷雨': '辰',
            '立夏': '巳', '小满': '巳',
            '芒种': '午', '夏至': '午',
            '小暑': '未', '大暑': '未',
            '立秋': '申', '处暑': '申',
            '白露': '酉', '秋分': '酉',
            '寒露': '戌', '霜降': '戌',
            '立冬': '亥', '小雪': '亥'
        }
        return jie_qi_to_month.get(jie_qi_name, '寅')
    
    def _get_month_zhi(self, jie_qi_name: str) -> str:
        """根据节气获取月支（兼容旧方法）"""
        return self._get_month_zhi_by_jie_qi(jie_qi_name)
    
    def _get_month_gan(self, year_gan: str, month_zhi: str) -> str:
        """计算月干（年上起月法）"""
        start_gan = YEAR_GAN_TO_MONTH_START.get(year_gan[0], '丙')
        start_idx = TIAN_GAN.index(start_gan)
        
        # 月支对应的月份索引（寅月为1，卯月为2，...，丑月为12）
        month_order = ['寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥', '子', '丑']
        if month_zhi not in month_order:
            return '丙'  # 默认值
        
        month_idx = month_order.index(month_zhi)
        gan_idx = (start_idx + month_idx) % 10
        return TIAN_GAN[gan_idx]
    
    def _get_day_gan_zhi(self, year: int, month: int, day: int) -> str:
        """计算日柱干支（基于1900-01-31的基准日）"""
        target_date = datetime(year, month, day)
        days_diff = (target_date - self._base_date).days
        
        # 计算干支
        gan_idx = (days_diff + BASE_DATE_GAN_OFFSET) % 10
        zhi_idx = (days_diff + BASE_DATE_ZHI_OFFSET) % 12
        return TIAN_GAN[gan_idx] + DI_ZHI[zhi_idx]
    
    def _get_hour_zhi(self, hour: int) -> str:
        """根据小时获取时支"""
        # 子时: 23-1, 丑时: 1-3, 寅时: 3-5, ...
        hour_to_zhi = [
            (23, 1, '子'),   # 23-1
            (1, 3, '丑'),    # 1-3
            (3, 5, '寅'),    # 3-5
            (5, 7, '卯'),    # 5-7
            (7, 9, '辰'),    # 7-9
            (9, 11, '巳'),   # 9-11
            (11, 13, '午'),  # 11-13
            (13, 15, '未'),  # 13-15
            (15, 17, '申'),  # 15-17
            (17, 19, '酉'),  # 17-19
            (19, 21, '戌'),  # 19-21
            (21, 23, '亥'),  # 21-23
        ]
        
        for start, end, zhi in hour_to_zhi:
            if start <= hour < end:
                return zhi
            # 处理子时（跨天）
            if start > end and (hour >= start or hour < end):
                return zhi
        
        return '子'  # 默认值
    
    def _get_hour_gan(self, day_gan: str, hour_zhi: str) -> str:
        """计算时干（日上起时法）"""
        start_gan = DAY_GAN_TO_HOUR_START.get(day_gan[0], '甲')
        start_idx = TIAN_GAN.index(start_gan)
        zhi_idx = DI_ZHI.index(hour_zhi)
        gan_idx = (start_idx + zhi_idx) % 10
        return TIAN_GAN[gan_idx]
    
    def batch_calculate(self, dates: List[Tuple[int, ...]]) -> List[BaziResult]:
        """
        批量计算八字
        
        Args:
            dates: 日期列表，格式为 [(year, month, day, hour, minute), ...]
        
        Returns:
            list: BaziResult 列表
        """
        results = []
        for date_info in dates:
            if len(date_info) == 5:
                year, month, day, hour, minute = date_info
            else:
                year, month, day, hour = date_info
                minute = 0
            
            result = self.calculate(year, month, day, hour, minute)
            results.append(result)
        
        return results
