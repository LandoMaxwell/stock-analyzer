import os
import json
import hashlib
import time
from datetime import datetime, timedelta
from functools import wraps

import akshare as ak
import pandas as pd
import numpy as np


class DataCache:
    """数据缓存类"""
    
    def __init__(self, cache_dir='data/cache', expire_hours=1):
        self.cache_dir = cache_dir
        self.expire_hours = expire_hours
        os.makedirs(cache_dir, exist_ok=True)
    
    def _get_cache_path(self, key):
        """获取缓存文件路径"""
        hash_key = hashlib.md5(key.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{hash_key}.json")
    
    def get(self, key):
        """获取缓存数据"""
        cache_path = self._get_cache_path(key)
        if not os.path.exists(cache_path):
            return None
        
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            cache_time = datetime.fromisoformat(cache_data['timestamp'])
            if (datetime.now() - cache_time).total_seconds() > self.expire_hours * 3600:
                return None
            
            return cache_data['data']
        except Exception:
            return None
    
    def set(self, key, data):
        """设置缓存数据"""
        cache_path = self._get_cache_path(key)
        cache_data = {
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
    
    def clear(self):
        """清除所有缓存"""
        for filename in os.listdir(self.cache_dir):
            if filename.endswith('.json'):
                os.remove(os.path.join(self.cache_dir, filename))


class DataService:
    """股票数据服务类"""
    
    _instance = None
    _cache = None
    
    def __new__(cls, cache_dir='data/cache', expire_hours=1):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._cache = DataCache(cache_dir, expire_hours)
        return cls._instance
    
    def get_stock_list(self, use_cache=True):
        """获取A股股票列表"""
        cache_key = 'stock_list_all'
        
        if use_cache:
            cached_data = self._cache.get(cache_key)
            if cached_data is not None:
                return pd.DataFrame(cached_data)
        
        stock_list = ak.stock_zh_a_spot_em()
        
        if use_cache:
            self._cache.set(cache_key, stock_list.to_dict('records'))
        
        return stock_list
    
    def get_stock_info(self, stock_code):
        """获取单个股票基本信息"""
        cache_key = f'stock_info_{stock_code}'
        
        cached_data = self._cache.get(cache_key)
        if cached_data is not None:
            return cached_data
        
        try:
            stock_list = self.get_stock_list()
            stock = stock_list[stock_list['代码'] == stock_code]
            
            if len(stock) > 0:
                info = {
                    'code': stock.iloc[0]['代码'],
                    'name': stock.iloc[0]['名称'],
                    'price': float(stock.iloc[0]['最新价']),
                    'change_percent': float(stock.iloc[0]['涨跌幅']),
                    'volume': float(stock.iloc[0]['成交量']),
                    'market_value': float(stock.iloc[0]['总市值'])
                }
                self._cache.set(cache_key, info)
                return info
        except Exception:
            pass
        return None
    
    def get_kline_data(self, stock_code, period='daily', start_date=None, end_date=None, use_cache=True):
        """获取K线数据"""
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        if not start_date:
            start_date = (datetime.now() - timedelta(days=365)).strftime('%Y-%m-%d')
        
        cache_key = f'kline_{stock_code}_{period}_{start_date}_{end_date}'
        
        if use_cache:
            cached_data = self._cache.get(cache_key)
            if cached_data is not None:
                return pd.DataFrame(cached_data)
        
        try:
            kline_data = ak.stock_zh_a_hist(
                symbol=stock_code,
                period=period,
                start_date=start_date.replace('-', ''),
                end_date=end_date.replace('-', ''),
                adjust="qfq"
            )
            
            if use_cache and kline_data is not None and len(kline_data) > 0:
                self._cache.set(cache_key, kline_data.to_dict('records'))
            
            return kline_data
        except Exception:
            return None
    
    def batch_get_kline(self, stock_codes, period='daily', days=60):
        """批量获取多只股票K线数据"""
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        results = {}
        for code in stock_codes:
            data = self.get_kline_data(code, period, start_date, end_date)
            if data is not None and len(data) >= 20:
                results[code] = data
            time.sleep(0.1)
        
        return results
    
    def convert_kline_to_dict(self, kline_data):
        """转换K线数据为字典格式"""
        if kline_data is None or len(kline_data) == 0:
            return []
        
        kline_list = []
        for _, row in kline_data.iterrows():
            kline_list.append({
                'date': row['日期'],
                'open': float(row['开盘']),
                'high': float(row['最高']),
                'low': float(row['最低']),
                'close': float(row['收盘']),
                'volume': float(row['成交量']),
                'amount': float(row['成交额'])
            })
        
        return kline_list
