# A股股市分析系统

基于Python开发的专业A股股市信息查询和技术指标筛选系统，提供历史K线数据查询、技术指标计算和智能筛选功能。支持Web版本和桌面版本两种运行方式。

## 功能特性

### 核心功能
- **股票查询**: 支持A股股票历史K线数据查询，包括日线、周线、月线等多种周期
- **技术指标**: 集成MA、MACD、RSI、KDJ、布林带等多种常用技术指标
- **智能筛选**: 根据技术指标条件智能筛选股票，发现潜在投资机会
- **交互式图表**: 基于Plotly.js的交互式K线图表，支持技术指标叠加显示

### 技术指标支持
- **移动平均线 (MA)**: MA5、MA10、MA20、MA60
- **MACD**: 指数平滑异同移动平均线，支持金叉/死叉识别
- **RSI**: 相对强弱指数，支持超买/超卖识别
- **KDJ**: 随机指标，提供买卖信号
- **布林带 (BOLL)**: 布林带指标，判断价格波动范围

### 筛选条件
- **均线突破**: 股价上穿/下穿移动平均线
- **MACD金叉/死叉**: 识别趋势转换点
- **RSI超买超卖**: 识别超买(>70)和超卖(<30)状态

## 快速开始

### 环境要求
- Python 3.7 或更高版本
- pip 包管理器
- 图形界面支持（桌面版本）

### 安装依赖

```bash
pip install -r requirements.txt
```

### 版本选择

本系统提供两种运行版本：

#### 1. Web版本（推荐）
基于Flask的Web应用，通过浏览器访问。

**启动方式：**
```bash
cd stock_analyzer
python run.py
```

**访问地址：**
- 浏览器访问: `http://127.0.0.1:5000`

#### 2. 桌面版本
基于Tkinter的本地桌面应用，无需浏览器。

**启动方式：**
```bash
cd stock_analyzer
python run_desktop.py
```

**特点：**
- 本地运行，无需网络服务
- 原生桌面应用体验
- 支持离线使用

## 项目结构

```
stock_analyzer/
├── app.py                 # Flask Web应用
├── desktop_app.py         # Tkinter桌面应用
├── config.py              # 配置文件
├── data_service.py        # 数据服务模块（含缓存）
├── indicators.py          # 技术指标计算模块
├── run.py                 # Web版本启动脚本
├── run_desktop.py         # 桌面版本启动脚本
├── requirements.txt       # Python依赖
├── static/                # Web静态资源
│   ├── css/
│   ├── js/
│   └── images/
├── templates/             # HTML模板
│   ├── base.html
│   ├── index.html
│   ├── search.html
│   └── filter.html
└── data/                  # 数据目录
    └── cache/             # 缓存数据
```

### 核心模块说明

#### data_service.py
- `DataCache`: 数据缓存类，支持JSON文件缓存，自动过期
- `DataService`: 数据服务单例类，统一管理数据请求
  - `get_stock_list()`: 获取A股股票列表
  - `get_kline_data()`: 获取K线数据（自动缓存）
  - `get_stock_info()`: 获取股票基本信息
  - `convert_kline_to_dict()`: 转换数据格式

#### indicators.py
- `IndicatorCalculator`: 技术指标计算器
  - `calculate_all()`: 计算所有技术指标
  - `calculate_ma()`: 计算移动平均线
  - `calculate_macd()`: 计算MACD
  - `calculate_rsi()`: 计算RSI
  - `calculate_kdj()`: 计算KDJ
  - `calculate_bbands()`: 计算布林带

- `StockFilter`: 股票筛选器
  - `filter()`: 根据条件筛选股票

## 使用指南

### 1. 股票查询功能

1. 访问"股票查询"页面
2. 输入股票代码（如：000001）
3. 选择时间周期（日线/周线/月线）
4. 设置日期范围（可选）
5. 点击"查询"按钮

### 2. 技术指标筛选

1. 访问"技术筛选"页面
2. 选择筛选条件（可多选）：
   - 均线突破：设置均线周期和突破类型
   - MACD金叉/死叉：选择交叉类型
   - RSI超买超卖：设置RSI周期和极值类型
3. 点击"开始筛选"

## API接口

### 获取股票列表
```
GET /api/stock_list
```

### 获取K线数据
```
GET /api/stock_kline?code=股票代码&period=周期&start_date=开始日期&end_date=结束日期
```

### 获取技术指标
```
GET /api/indicators?code=股票代码&period=周期&start_date=开始日期&end_date=结束日期
```

### 筛选股票
```
POST /api/filter_stocks
Content-Type: application/json

{
  "filters": [
    {
      "type": "ma_cross",
      "params": {
        "period": 5,
        "cross_type": "above"
      }
    }
  ]
}
```

## 技术栈

### Web版本
- **Flask**: Web框架
- **akshare**: A股数据获取
- **pandas**: 数据处理
- **numpy**: 数值计算
- **TA-Lib**: 技术分析
- **Bootstrap 5**: UI框架
- **Plotly.js**: 图表可视化

### 桌面版本
- **Tkinter**: GUI框架
- **matplotlib**: 图表可视化
- **threading**: 多线程处理
- **queue**: 线程通信

## 故障排除

### 常见问题

1. **依赖包安装失败**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. **TA-Lib安装失败**
   - Windows: 下载预编译的wheel文件
   - macOS: `brew install ta-lib`
   - Linux: 参考官方安装指南

3. **数据获取失败**
   - 检查网络连接
   - 确认数据源可访问

## 许可证

MIT License

---

**免责声明**: 本系统仅供学习和研究使用，不构成投资建议。投资有风险，请谨慎决策。
