// 全局变量
let currentStockCode = null;
let currentStockData = null;
let currentIndicators = null;

// 工具函数
const utils = {
    // 格式化数字
    formatNumber: function(num, decimals = 2) {
        return Number(num).toFixed(decimals);
    },
    
    // 格式化成交量
    formatVolume: function(volume) {
        if (volume >= 100000000) {
            return (volume / 100000000).toFixed(2) + '亿';
        } else if (volume >= 10000) {
            return (volume / 10000).toFixed(2) + '万';
        }
        return volume.toFixed(0);
    },
    
    // 格式化市值
    formatMarketValue: function(value) {
        return (value / 100000000).toFixed(2) + '亿';
    },
    
    // 获取涨跌颜色类名
    getChangeColorClass: function(change) {
        return change >= 0 ? 'text-success' : 'text-danger';
    },
    
    // 获取涨跌图标
    getChangeIcon: function(change) {
        return change >= 0 ? 'fa-arrow-up' : 'fa-arrow-down';
    },
    
    // 显示加载状态
    showLoading: function(elementId, show) {
        const element = document.getElementById(elementId);
        if (element) {
            element.style.display = show ? 'block' : 'none';
        }
    },
    
    // 显示提示信息
    showAlert: function(message, type = 'info', duration = 3000) {
        const alertContainer = document.getElementById('alertContainer');
        if (!alertContainer) return;
        
        const alertId = 'alert-' + Date.now();
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.id = alertId;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        alertContainer.appendChild(alert);
        
        // 自动关闭
        setTimeout(() => {
            const alertElement = document.getElementById(alertId);
            if (alertElement) {
                alertElement.remove();
            }
        }, duration);
    },
    
    // 防抖函数
    debounce: function(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    },
    
    // 节流函数
    throttle: function(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        };
    }
};

// API 服务
const apiService = {
    // 获取股票列表
    getStockList: async function() {
        try {
            const response = await fetch('/api/stock_list');
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('获取股票列表失败:', error);
            throw error;
        }
    },
    
    // 获取股票K线数据
    getStockKline: async function(params) {
        try {
            const queryString = new URLSearchParams(params).toString();
            const response = await fetch(`/api/stock_kline?${queryString}`);
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('获取K线数据失败:', error);
            throw error;
        }
    },
    
    // 获取技术指标
    getIndicators: async function(params) {
        try {
            const queryString = new URLSearchParams(params).toString();
            const response = await fetch(`/api/indicators?${queryString}`);
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('获取技术指标失败:', error);
            throw error;
        }
    },
    
    // 筛选股票
    filterStocks: async function(filters) {
        try {
            const response = await fetch('/api/filter_stocks', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ filters: filters })
            });
            const result = await response.json();
            return result;
        } catch (error) {
            console.error('筛选股票失败:', error);
            throw error;
        }
    }
};

// 图表服务
const chartService = {
    // 创建K线图表
    createKlineChart: function(containerId, data, indicators = {}) {
        const traces = [];
        
        // K线图
        const candlestick = {
            x: data.map(d => d.date),
            open: data.map(d => d.open),
            high: data.map(d => d.high),
            low: data.map(d => d.low),
            close: data.map(d => d.close),
            type: 'candlestick',
            name: 'K线',
            increasing: { line: { color: 'red' } },
            decreasing: { line: { color: 'green' } }
        };
        traces.push(candlestick);
        
        // 成交量
        const volume = {
            x: data.map(d => d.date),
            y: data.map(d => d.volume),
            type: 'bar',
            name: '成交量',
            yaxis: 'y2',
            marker: { color: 'blue' }
        };
        traces.push(volume);
        
        // 技术指标
        const dates = indicators.dates || data.map(d => d.date);
        
        // 移动平均线
        if (indicators.ma5) {
            traces.push({
                x: dates,
                y: indicators.ma5,
                type: 'scatter',
                mode: 'lines',
                name: 'MA5',
                line: { color: 'orange' }
            });
        }
        
        if (indicators.ma10) {
            traces.push({
                x: dates,
                y: indicators.ma10,
                type: 'scatter',
                mode: 'lines',
                name: 'MA10',
                line: { color: 'purple' }
            });
        }
        
        if (indicators.ma20) {
            traces.push({
                x: dates,
                y: indicators.ma20,
                type: 'scatter',
                mode: 'lines',
                name: 'MA20',
                line: { color: 'brown' }
            });
        }
        
        if (indicators.ma60) {
            traces.push({
                x: dates,
                y: indicators.ma60,
                type: 'scatter',
                mode: 'lines',
                name: 'MA60',
                line: { color: 'pink' }
            });
        }
        
        // 布林带
        if (indicators.bb_upper) {
            traces.push({
                x: dates,
                y: indicators.bb_upper,
                type: 'scatter',
                mode: 'lines',
                name: '布林带上轨',
                line: { color: 'gray', dash: 'dash' }
            });
            
            traces.push({
                x: dates,
                y: indicators.bb_middle,
                type: 'scatter',
                mode: 'lines',
                name: '布林带中轨',
                line: { color: 'blue', dash: 'dash' }
            });
            
            traces.push({
                x: dates,
                y: indicators.bb_lower,
                type: 'scatter',
                mode: 'lines',
                name: '布林带下轨',
                line: { color: 'gray', dash: 'dash' }
            });
        }
        
        const layout = {
            title: '股票K线图',
            xaxis: { title: '日期' },
            yaxis: { title: '价格', domain: [0.3, 1] },
            yaxis2: { title: '成交量', domain: [0, 0.2], anchor: 'x' },
            legend: { x: 0, y: 1 },
            height: 500,
            showlegend: true
        };
        
        const config = {
            responsive: true,
            displayModeBar: true,
            modeBarButtonsToRemove: ['select2d', 'lasso2d'],
            displaylogo: false
        };
        
        Plotly.newPlot(containerId, traces, layout, config);
    },
    
    // 更新图表
    updateChart: function(containerId, data, indicators, enabledIndicators) {
        const traces = [];
        
        // K线图
        const candlestick = {
            x: data.map(d => d.date),
            open: data.map(d => d.open),
            high: data.map(d => d.high),
            low: data.map(d => d.low),
            close: data.map(d => d.close),
            type: 'candlestick',
            name: 'K线',
            increasing: { line: { color: 'red' } },
            decreasing: { line: { color: 'green' } }
        };
        traces.push(candlestick);
        
        // 成交量
        const volume = {
            x: data.map(d => d.date),
            y: data.map(d => d.volume),
            type: 'bar',
            name: '成交量',
            yaxis: 'y2',
            marker: { color: 'blue' }
        };
        traces.push(volume);
        
        // 技术指标
        const dates = indicators.dates || data.map(d => d.date);
        
        // 移动平均线
        if (enabledIndicators.ma5 && indicators.ma5) {
            traces.push({
                x: dates,
                y: indicators.ma5,
                type: 'scatter',
                mode: 'lines',
                name: 'MA5',
                line: { color: 'orange' }
            });
        }
        
        if (enabledIndicators.ma10 && indicators.ma10) {
            traces.push({
                x: dates,
                y: indicators.ma10,
                type: 'scatter',
                mode: 'lines',
                name: 'MA10',
                line: { color: 'purple' }
            });
        }
        
        if (enabledIndicators.ma20 && indicators.ma20) {
            traces.push({
                x: dates,
                y: indicators.ma20,
                type: 'scatter',
                mode: 'lines',
                name: 'MA20',
                line: { color: 'brown' }
            });
        }
        
        if (enabledIndicators.ma60 && indicators.ma60) {
            traces.push({
                x: dates,
                y: indicators.ma60,
                type: 'scatter',
                mode: 'lines',
                name: 'MA60',
                line: { color: 'pink' }
            });
        }
        
        // 布林带
        if (enabledIndicators.bb && indicators.bb_upper) {
            traces.push({
                x: dates,
                y: indicators.bb_upper,
                type: 'scatter',
                mode: 'lines',
                name: '布林带上轨',
                line: { color: 'gray', dash: 'dash' }
            });
            
            traces.push({
                x: dates,
                y: indicators.bb_middle,
                type: 'scatter',
                mode: 'lines',
                name: '布林带中轨',
                line: { color: 'blue', dash: 'dash' }
            });
            
            traces.push({
                x: dates,
                y: indicators.bb_lower,
                type: 'scatter',
                mode: 'lines',
                name: '布林带下轨',
                line: { color: 'gray', dash: 'dash' }
            });
        }
        
        const layout = {
            title: '股票K线图',
            xaxis: { title: '日期' },
            yaxis: { title: '价格', domain: [0.3, 1] },
            yaxis2: { title: '成交量', domain: [0, 0.2], anchor: 'x' },
            legend: { x: 0, y: 1 },
            height: 500,
            showlegend: true
        };
        
        Plotly.react(containerId, traces, layout);
    }
};

// 页面初始化
document.addEventListener('DOMContentLoaded', function() {
    console.log('A股股市分析系统已加载');
    
    // 初始化所有页面
    initializeAllPages();
    
    // 绑定全局事件
    bindGlobalEvents();
});

// 初始化所有页面
function initializeAllPages() {
    // 根据当前页面路径初始化对应的功能
    const currentPath = window.location.pathname;
    
    switch (currentPath) {
        case '/':
            initializeHomePage();
            break;
        case '/search':
            initializeSearchPage();
            break;
        case '/filter':
            initializeFilterPage();
            break;
    }
}

// 绑定全局事件
function bindGlobalEvents() {
    // 导航链接点击事件
    document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
        link.addEventListener('click', function(e) {
            // 移除所有活动状态
            document.querySelectorAll('.navbar-nav .nav-link').forEach(l => {
                l.classList.remove('active');
            });
            // 添加当前活动状态
            this.classList.add('active');
        });
    });
    
    // 全局错误处理
    window.addEventListener('error', function(e) {
        console.error('全局错误:', e.error);
        utils.showAlert('系统发生错误，请刷新页面重试', 'danger');
    });
    
    // 全局未处理的Promise rejection
    window.addEventListener('unhandledrejection', function(e) {
        console.error('未处理的Promise rejection:', e.reason);
        utils.showAlert('网络请求失败，请检查网络连接', 'danger');
    });
}

// 初始化主页
function initializeHomePage() {
    console.log('主页已初始化');
    
    // 添加页面加载动画
    const cards = document.querySelectorAll('.card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.6s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });
}

// 初始化搜索页面
function initializeSearchPage() {
    console.log('搜索页面已初始化');
    
    // 设置默认日期
    const today = new Date();
    const oneYearAgo = new Date(today.getFullYear() - 1, today.getMonth(), today.getDate());
    
    const startDateInput = document.getElementById('startDate');
    const endDateInput = document.getElementById('endDate');
    
    if (startDateInput && endDateInput) {
        startDateInput.value = today.toISOString().split('T')[0];
        endDateInput.value = oneYearAgo.toISOString().split('T')[0];
    }
    
    // 检查URL参数中是否有股票代码
    const urlParams = new URLSearchParams(window.location.search);
    const stockCode = urlParams.get('code');
    
    if (stockCode) {
        document.getElementById('stockCode').value = stockCode;
        // 自动触发搜索
        setTimeout(() => {
            document.getElementById('searchForm').dispatchEvent(new Event('submit'));
        }, 500);
    }
}

// 初始化筛选页面
function initializeFilterPage() {
    console.log('筛选页面已初始化');
    
    // 绑定筛选条件复选框事件
    const filterCheckboxes = ['maCrossEnable', 'macdCrossEnable', 'rsiExtremeEnable'];
    filterCheckboxes.forEach(id => {
        const checkbox = document.getElementById(id);
        if (checkbox) {
            checkbox.addEventListener('change', function() {
                const optionsId = id.replace('Enable', 'Options');
                const optionsElement = document.getElementById(optionsId);
                if (optionsElement) {
                    optionsElement.style.display = this.checked ? 'block' : 'none';
                }
            });
        }
    });
}

// 导出全局函数和对象
window.utils = utils;
window.apiService = apiService;
window.chartService = chartService;
