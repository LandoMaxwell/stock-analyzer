import numpy as np
import talib


class IndicatorCalculator:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_all(kline_data):
        """计算所有技术指标"""
        if kline_data is None or len(kline_data) == 0:
            return {}
        
        close_prices = kline_data['收盘'].values
        high_prices = kline_data['最高'].values
        low_prices = kline_data['最低'].values
        volumes = kline_data['成交量'].values
        
        indicators = {}
        
        indicators['ma5'] = talib.MA(close_prices, timeperiod=5).tolist()
        indicators['ma10'] = talib.MA(close_prices, timeperiod=10).tolist()
        indicators['ma20'] = talib.MA(close_prices, timeperiod=20).tolist()
        indicators['ma60'] = talib.MA(close_prices, timeperiod=60).tolist()
        
        macd, macd_signal, macd_hist = talib.MACD(close_prices)
        indicators['macd'] = macd.tolist()
        indicators['macd_signal'] = macd_signal.tolist()
        indicators['macd_hist'] = macd_hist.tolist()
        
        indicators['rsi6'] = talib.RSI(close_prices, timeperiod=6).tolist()
        indicators['rsi12'] = talib.RSI(close_prices, timeperiod=12).tolist()
        indicators['rsi24'] = talib.RSI(close_prices, timeperiod=24).tolist()
        
        k, d = talib.STOCH(high_prices, low_prices, close_prices)
        j = 3 * k - 2 * d
        indicators['kdj_k'] = k.tolist()
        indicators['kdj_d'] = d.tolist()
        indicators['kdj_j'] = j.tolist()
        
        upper, middle, lower = talib.BBANDS(close_prices)
        indicators['bb_upper'] = upper.tolist()
        indicators['bb_middle'] = middle.tolist()
        indicators['bb_lower'] = lower.tolist()
        
        indicators['dates'] = kline_data['日期'].tolist()
        
        return indicators
    
    @staticmethod
    def calculate_ma(close_prices, periods=[5, 10, 20, 60]):
        """计算移动平均线"""
        result = {}
        for period in periods:
            result[f'ma{period}'] = talib.MA(close_prices, timeperiod=period).tolist()
        return result
    
    @staticmethod
    def calculate_macd(close_prices, fastperiod=12, slowperiod=26, signalperiod=9):
        """计算MACD"""
        macd, macd_signal, macd_hist = talib.MACD(
            close_prices,
            fastperiod=fastperiod,
            slowperiod=slowperiod,
            signalperiod=signalperiod
        )
        return {
            'macd': macd.tolist(),
            'macd_signal': macd_signal.tolist(),
            'macd_hist': macd_hist.tolist()
        }
    
    @staticmethod
    def calculate_rsi(close_prices, periods=[6, 12, 14, 24]):
        """计算RSI"""
        result = {}
        for period in periods:
            result[f'rsi{period}'] = talib.RSI(close_prices, timeperiod=period).tolist()
        return result
    
    @staticmethod
    def calculate_kdj(high_prices, low_prices, close_prices):
        """计算KDJ"""
        k, d = talib.STOCH(high_prices, low_prices, close_prices)
        j = 3 * k - 2 * d
        return {
            'kdj_k': k.tolist(),
            'kdj_d': d.tolist(),
            'kdj_j': j.tolist()
        }
    
    @staticmethod
    def calculate_bbands(close_prices, timeperiod=20, nbdevup=2, nbdevdn=2):
        """计算布林带"""
        upper, middle, lower = talib.BBANDS(
            close_prices,
            timeperiod=timeperiod,
            nbdevup=nbdevup,
            nbdevdn=nbdevdn
        )
        return {
            'bb_upper': upper.tolist(),
            'bb_middle': middle.tolist(),
            'bb_lower': lower.tolist()
        }


class StockFilter:
    """股票筛选器"""
    
    def __init__(self, data_service):
        self.data_service = data_service
    
    def filter(self, filters, limit=100):
        """根据条件筛选股票"""
        stock_list = self.data_service.get_stock_list()
        
        filtered_stocks = []
        
        for _, row in stock_list.iterrows():
            if len(filtered_stocks) >= limit:
                break
            
            stock_code = row['代码']
            stock_name = row['名称']
            
            try:
                kline_data = self.data_service.get_kline_data(
                    stock_code, 'daily',
                    start_date=(datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d'),
                    end_date=datetime.now().strftime('%Y-%m-%d'),
                    use_cache=True
                )
                
                if kline_data is None or len(kline_data) < 20:
                    continue
                
                if self._check_conditions(kline_data, filters):
                    filtered_stocks.append({
                        'code': stock_code,
                        'name': stock_name,
                        'price': float(row['最新价']),
                        'change_percent': float(row['涨跌幅']),
                        'volume': float(row['成交量']),
                        'market_value': float(row['总市值'])
                    })
                    
            except Exception:
                continue
        
        return filtered_stocks
    
    def _check_conditions(self, kline_data, filters):
        """检查是否满足所有条件"""
        close_prices = kline_data['收盘'].values
        high_prices = kline_data['最高'].values
        low_prices = kline_data['最低'].values
        
        for filter_condition in filters:
            condition_type = filter_condition.get('type')
            params = filter_condition.get('params', {})
            
            if condition_type == 'ma_cross':
                if not self._check_ma_cross(close_prices, params):
                    return False
            
            elif condition_type == 'macd_cross':
                if not self._check_macd_cross(close_prices, params):
                    return False
            
            elif condition_type == 'rsi_extreme':
                if not self._check_rsi_extreme(close_prices, params):
                    return False
        
        return True
    
    def _check_ma_cross(self, close_prices, params):
        """检查均线突破条件"""
        ma_period = params.get('period', 5)
        ma_values = talib.MA(close_prices, timeperiod=ma_period)
        
        if len(ma_values) < 2 or np.isnan(ma_values[-1]):
            return False
        
        current_price = close_prices[-1]
        ma_value = ma_values[-1]
        cross_type = params.get('cross_type', 'above')
        
        if cross_type == 'above' and current_price <= ma_value:
            return False
        elif cross_type == 'below' and current_price >= ma_value:
            return False
        
        return True
    
    def _check_macd_cross(self, close_prices, params):
        """检查MACD交叉条件"""
        macd, macd_signal, _ = talib.MACD(close_prices)
        
        if len(macd) < 2 or np.isnan(macd[-1]) or np.isnan(macd_signal[-1]):
            return False
        
        cross_type = params.get('cross_type', 'golden')
        
        if cross_type == 'golden':
            if macd[-1] <= macd_signal[-1] or macd[-2] >= macd_signal[-2]:
                return False
        else:
            if macd[-1] >= macd_signal[-1] or macd[-2] <= macd_signal[-2]:
                return False
        
        return True
    
    def _check_rsi_extreme(self, close_prices, params):
        """检查RSI超买超卖条件"""
        rsi_period = params.get('period', 14)
        rsi_values = talib.RSI(close_prices, timeperiod=rsi_period)
        
        if len(rsi_values) < 1 or np.isnan(rsi_values[-1]):
            return False
        
        rsi_value = rsi_values[-1]
        extreme_type = params.get('extreme_type', 'overbought')
        
        if extreme_type == 'overbought' and rsi_value < 70:
            return False
        elif extreme_type == 'oversold' and rsi_value > 30:
            return False
        
        return True


from datetime import datetime, timedelta
