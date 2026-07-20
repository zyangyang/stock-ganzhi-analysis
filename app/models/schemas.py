"""
Pydantic 数据模型定义
用于 API 请求和响应的数据验证
"""
from typing import List, Optional
from pydantic import BaseModel, Field


class DateRequest(BaseModel):
    """
    日期请求模型
    
    用于单个日期八字计算的请求参数
    
    Attributes:
        date: 日期字符串，支持多种格式
            - 完整格式: "2023-01-01 12:00:00"
            - 短格式: "2023-01-01"
            - 其他格式: "2023/01/01 12:00"
    """
    date: str


class BatchDateRequest(BaseModel):
    """
    批量日期请求模型
    
    用于批量日期八字计算的请求参数
    
    Attributes:
        dates: 日期字符串列表，每个元素支持多种格式
            - 完整格式: "2023-01-01 12:00:00"
            - 短格式: "2023-01-01"
    """
    dates: List[str]


class BaziResponse(BaseModel):
    """
    八字响应模型
    
    八字计算结果的响应数据结构
    
    Attributes:
        datetime: 日期时间字符串，格式 "YYYY-MM-DD HH:MM"
        year: 年份
        month: 月份
        day: 日期
        hour: 小时
        minute: 分钟
        year_pillar: 年柱（如 "甲子"）
        month_pillar: 月柱（如 "乙丑"）
        day_pillar: 日柱（如 "丙寅"）
        hour_pillar: 时柱（如 "丁卯"）
        full_bazi: 完整八字字符串
        jie_qi: 当前节气名称
        success: 计算是否成功
        error: 错误信息（计算失败时）
    """
    datetime: str
    year: int
    month: int
    day: int
    hour: int
    minute: int
    year_pillar: str
    month_pillar: str
    day_pillar: str
    hour_pillar: str
    full_bazi: str
    jie_qi: str
    success: bool
    error: Optional[str] = None


class BatchBaziResponse(BaseModel):
    """
    批量八字响应模型
    
    批量八字计算结果的响应数据结构
    
    Attributes:
        results: 八字计算结果列表
        statistics: 统计信息字典，包含各柱分布统计
    """
    results: List[BaziResponse]
    statistics: dict


class StatisticItem(BaseModel):
    """
    统计项模型
    
    股票涨跌统计数据的单项记录，支持多种统计类型
    
    Attributes:
        pillar: 通用柱值（向后兼容）
        rizhi: 日柱地支
        yuezhi: 月柱地支
        nianzhi: 年柱地支
        shuanghe_rizhi: 双合日柱
        shuanghe_yuezhi: 双合月柱
        shuanghe_nianzhi: 双合年柱
        tianyi_rizhi: 天乙贵人日柱
        tianyi_yuezhi: 天乙贵人月柱
        tianyi_nianzhi: 天乙贵人年柱
        changsheng_rizhi: 十二长生日柱
        changsheng_yuezhi: 十二长生月柱
        changsheng_nianzhi: 十二长生年柱
        total: 总样本数
        up: 上涨次数
        down: 下跌次数
        flat: 平盘次数
        upRate: 上涨概率（百分比字符串）
    """
    pillar: Optional[str] = None
    rizhi: Optional[str] = None
    yuezhi: Optional[str] = None
    nianzhi: Optional[str] = None
    shuanghe_rizhi: Optional[str] = None
    shuanghe_yuezhi: Optional[str] = None
    shuanghe_nianzhi: Optional[str] = None
    tianyi_rizhi: Optional[str] = None
    tianyi_yuezhi: Optional[str] = None
    tianyi_nianzhi: Optional[str] = None
    changsheng_rizhi: Optional[str] = None
    changsheng_yuezhi: Optional[str] = None
    changsheng_nianzhi: Optional[str] = None
    total: int = 0
    up: int = 0
    down: int = 0
    flat: int = 0
    upRate: str = "0.00"


class SaveStatsRequest(BaseModel):
    """
    保存统计数据请求模型
    
    用于保存股票涨跌统计数据的请求参数
    
    Attributes:
        stockCode: 股票代码（如 "sh600000"）
        stockName: 股票名称
        statistics: 统计数据列表
    """
    stockCode: str
    stockName: str
    statistics: List[StatisticItem]


class DailyDataItem(BaseModel):
    """
    日线数据项模型
    
    股票日线行情数据，包含价格和八字信息
    
    Attributes:
        date: 交易日期
        code: 股票代码
        name: 股票名称
        open: 开盘价
        high: 最高价
        low: 最低价
        close: 收盘价
        changePercent: 涨跌幅百分比
        changeStatus: 涨跌状态（涨/跌/平）
        fullBazi: 完整八字
        yearPillar: 年柱
        monthPillar: 月柱
        dayPillar: 日柱
        hourPillar: 时柱
        jieQi: 节气
    """
    date: str
    code: str
    name: str
    open: str
    high: str
    low: str
    close: str
    changePercent: str
    changeStatus: str
    fullBazi: str
    yearPillar: str
    monthPillar: str
    dayPillar: str
    hourPillar: str
    jieQi: str


class ListingInfo(BaseModel):
    """
    上市信息模型
    
    股票上市首日的信息，包含价格和八字
    
    Attributes:
        date: 上市日期
        fullBazi: 完整八字
        yearPillar: 年柱
        monthPillar: 月柱
        dayPillar: 日柱
        hourPillar: 时柱
        jieQi: 节气
        open: 开盘价
        high: 最高价
        low: 最低价
        close: 收盘价
    """
    date: str
    fullBazi: str
    yearPillar: str
    monthPillar: str
    dayPillar: str
    hourPillar: str
    jieQi: str
    open: str
    high: str
    low: str
    close: str


class SaveFullStockRequest(BaseModel):
    """
    保存完整股票数据请求模型
    
    用于保存股票完整数据（上市信息+日线数据）的请求参数
    
    Attributes:
        stockCode: 股票代码
        stockName: 股票名称
        createdAt: 数据创建时间
        totalDays: 日线数据总天数
        listingInfo: 上市信息（可选）
        dailyData: 日线数据列表
    """
    stockCode: str
    stockName: str
    createdAt: str
    totalDays: int
    listingInfo: Optional[ListingInfo] = None
    dailyData: List[DailyDataItem]


class MarketResearchRequest(BaseModel):
    """全市场研究请求模型"""
    startDate: str
    endDate: str
    defaultTime: str = "09:30"


class PredictionItem(BaseModel):
    """预测项模型"""
    date: str
    dayPillar: str
    upProbability: str
    sampleTotal: int


class StockResearchResult(BaseModel):
    """股票研究结果模型"""
    stockCode: str
    stockName: str
    predictions: List[PredictionItem]


class MarketResearchResponse(BaseModel):
    """全市场研究响应模型"""
    success: bool
    data: List[StockResearchResult]
    dates: List[str]
    stocks: List[dict]


class CalculateWeightsRequest(BaseModel):
    """计算权重请求模型"""
    stockCode: str
    stockName: str
    startDate: str
    endDate: str


class JichuzhuBacktestRequest(BaseModel):
    """基础柱回测请求模型"""
    stockCode: str
    stockName: str
    startDate: str
    endDate: str
    dayWeight: float
    monthWeight: float
    yearWeight: float
    segments: List[str]


class UserLogin(BaseModel):
    """
    用户登录请求模型
    
    Attributes:
        username: 用户名
        password: 密码
    """
    username: str = Field(..., min_length=1, max_length=50, description="用户名")
    password: str = Field(..., min_length=1, description="密码")


class UserCreate(BaseModel):
    """
    创建用户请求模型
    
    Attributes:
        username: 用户名
        password: 密码
        role: 角色（admin/user），默认为 user
        remark: 备注
    """
    username: str = Field(..., min_length=1, max_length=50, description="用户名")
    password: str = Field(..., min_length=6, max_length=100, description="密码")
    role: str = Field(default="user", description="角色：admin 或 user")
    remark: Optional[str] = Field(default=None, max_length=200, description="备注")


class UserResponse(BaseModel):
    """
    用户响应模型
    
    Attributes:
        id: 用户ID
        username: 用户名
        role: 角色
        status: 状态
        remark: 备注
        created_at: 创建时间
        updated_at: 更新时间
    """
    id: int
    username: str
    role: str
    status: str
    remark: Optional[str] = None
    created_at: str
    updated_at: Optional[str] = None


class Token(BaseModel):
    """
    Token 响应模型
    
    Attributes:
        access_token: JWT Token
        token_type: Token 类型
        expires_in: 过期时间（秒）
    """
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    """
    Token 数据模型
    
    Attributes:
        user_id: 用户ID
        username: 用户名
        role: 角色
    """
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None


class PasswordReset(BaseModel):
    """
    密码重置请求模型
    
    Attributes:
        password: 新密码
    """
    password: str = Field(..., min_length=6, max_length=100, description="新密码")
