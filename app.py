from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os

from config import config
from data_service import DataService
from indicators import IndicatorCalculator, StockFilter

app = Flask(__name__)
CORS(app)

app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['CACHE_DIR'] = 'data/cache'

os.makedirs(app.config['CACHE_DIR'], exist_ok=True)

data_service = DataService(cache_dir=app.config['CACHE_DIR'])
indicator_calculator = IndicatorCalculator()
stock_filter = StockFilter(data_service)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/search')
def search():
    return render_template('search.html')


@app.route('/filter')
def filter_page():
    return render_template('filter.html')


@app.route('/api/stock_list')
def get_stock_list():
    try:
        stock_list = data_service.get_stock_list()
        
        stocks = []
        for _, row in stock_list.iterrows():
            stocks.append({
                'code': row['代码'],
                'name': row['名称'],
                'price': float(row['最新价']),
                'change_percent': float(row['涨跌幅']),
                'volume': float(row['成交量']),
                'market_value': float(row['总市值'])
            })
        
        return jsonify({
            'success': True,
            'data': stocks
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/stock_kline')
def get_stock_kline():
    stock_code = request.args.get('code')
    period = request.args.get('period', 'daily')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not stock_code:
        return jsonify({
            'success': False,
            'error': '股票代码不能为空'
        })
    
    try:
        kline_data = data_service.get_kline_data(
            stock_code, period, start_date, end_date
        )
        
        if kline_data is None or len(kline_data) == 0:
            return jsonify({
                'success': False,
                'error': '无法获取K线数据'
            })
        
        kline_list = data_service.convert_kline_to_dict(kline_data)
        
        return jsonify({
            'success': True,
            'data': kline_list
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/indicators')
def get_indicators():
    stock_code = request.args.get('code')
    period = request.args.get('period', 'daily')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not stock_code:
        return jsonify({
            'success': False,
            'error': '股票代码不能为空'
        })
    
    try:
        kline_data = data_service.get_kline_data(
            stock_code, period, start_date, end_date
        )
        
        if kline_data is None or len(kline_data) == 0:
            return jsonify({
                'success': False,
                'error': '无法获取K线数据'
            })
        
        indicators = indicator_calculator.calculate_all(kline_data)
        
        return jsonify({
            'success': True,
            'data': indicators
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


@app.route('/api/filter_stocks', methods=['POST'])
def filter_stocks():
    data = request.get_json()
    filters = data.get('filters', [])
    
    try:
        filtered_stocks = stock_filter.filter(filters)
        
        return jsonify({
            'success': True,
            'data': filtered_stocks
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
