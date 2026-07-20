"""
项目配置文件
"""
from pathlib import Path
from typing import Dict, Any
import json

# 项目根目录
PROJECT_ROOT = Path(__file__).parent.parent

# 数据文件路径
CONFIG_DIR = PROJECT_ROOT / "config"
JIE_QI_DATA_FILE = CONFIG_DIR / "jie_qi_data.json"

# 默认日期格式
DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
DATE_FORMAT_SHORT = "%Y-%m-%d"

# Excel默认配置
DEFAULT_DATE_COLUMN = "date"
DEFAULT_OUTPUT_SUFFIX = "_bazi"

# 支持的年份范围
SUPPORTED_YEAR_START = 1900
SUPPORTED_YEAR_END = 2027

# 天干地支配置
TIAN_GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
DI_ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

# 月支对应节气
MONTH_ZHI_MAP = {
    '立春': '寅', '惊蛰': '卯', '清明': '辰', '立夏': '巳',
    '芒种': '午', '小暑': '未', '立秋': '申', '白露': '酉',
    '寒露': '戌', '立冬': '亥', '大雪': '子', '小寒': '丑'
}

# 年干对应月干起始（年上起月法）
YEAR_GAN_TO_MONTH_START = {
    '甲': '丙', '乙': '戊', '丙': '庚', '丁': '壬', '戊': '甲',
    '己': '丙', '庚': '戊', '辛': '庚', '壬': '壬', '癸': '甲'
}

# 日干对应时干起始（日上起时法）
DAY_GAN_TO_HOUR_START = {
    '甲': '甲', '乙': '丙', '丙': '戊', '丁': '庚', '戊': '壬',
    '己': '甲', '庚': '丙', '辛': '戊', '壬': '庚', '癸': '壬'
}

# 基准日配置（1900-01-31是甲辰日）
BASE_DATE_YEAR = 1900
BASE_DATE_MONTH = 1
BASE_DATE_DAY = 31
BASE_DATE_GAN_OFFSET = 0  # 甲是0
BASE_DATE_ZHI_OFFSET = 4  # 辰是4


def load_jie_qi_data() -> Dict[int, Dict[str, tuple]]:
    """加载节气数据"""
    if JIE_QI_DATA_FILE.exists():
        with open(JIE_QI_DATA_FILE, 'r', encoding='utf-8') as f:
            # JSON不支持tuple，需要转换
            data = json.load(f)
            return {int(year): {name: tuple(values) for name, values in jie_qi.items()} 
                    for year, jie_qi in data.items()}
    return {}
