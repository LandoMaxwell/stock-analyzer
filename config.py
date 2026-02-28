# A股股市分析系统配置文件

import os
from datetime import datetime, timedelta

class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    
    # 数据缓存配置
    CACHE_DIR = 'data/cache'
    CACHE_EXPIRE_HOURS = 24
    
    # API相关配置
    API_TIMEOUT = 30
    MAX_RETRIES = 3
    
    # 股票数据相关配置
    DEFAULT_PERIOD = 'daily'
    DEFAULT_START_DATE = (datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) - 
                         timedelta(days=365)).strftime('%Y-%m-%d')
    DEFAULT_END_DATE = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0).strftime('%Y-%m-%d')
    
    # 技术指标默认参数
    MA_PERIODS = [5, 10, 20, 60]
    RSI_PERIODS = [6, 12, 14, 24]
    MACD_PARAMS = {'fastperiod': 12, 'slowperiod': 26, 'signalperiod': 9}
    KDJ_PARAMS = {'fastk_period': 9, 'slowk_period': 3, 'slowd_period': 3}
    BBANDS_PARAMS = {'timeperiod': 20, 'nbdevup': 2, 'nbdevdn': 2}
    
    # 筛选条件配置
    RSI_OVERBOUGHT_THRESHOLD = 70
    RSI_OVERSOLD_THRESHOLD = 30
    
    # Web界面配置
    ITEMS_PER_PAGE = 50
    MAX_FILTER_RESULTS = 1000

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    HOST = '127.0.0.1'
    PORT = 5000

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    HOST = '0.0.0.0'
    PORT = 8080

class TestingConfig(Config):
    """测试环境配置"""
    DEBUG = True
    TESTING = True
    HOST = '127.0.0.1'
    PORT = 5001

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
