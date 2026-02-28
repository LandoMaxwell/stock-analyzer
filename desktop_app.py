#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import queue
import os
import sys
from datetime import datetime, timedelta

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import matplotlib.dates as mdates

from data_service import DataService
from indicators import IndicatorCalculator, StockFilter

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False


class StockAnalyzerApp:
    
    def __init__(self, root):
        self.root = root
        self.root.title("A股股市分析系统")
        self.root.geometry("1200x800")
        
        self.data_service = DataService(cache_dir='data/cache')
        self.indicator_calculator = IndicatorCalculator()
        self.stock_filter = StockFilter(self.data_service)
        
        self.setup_style()
        
        self.stock_data = {}
        self.current_stock = None
        self.indicators = {}
        
        self.message_queue = queue.Queue()
        
        self.create_main_interface()
        
        self.process_messages()
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('Title.TLabel', 
                       font=('Microsoft YaHei', 16, 'bold'),
                       background='#2c3e50',
                       foreground='white')
        
        style.configure('Header.TFrame',
                       background='#34495e')
        
        style.configure('Content.TFrame',
                       background='#ecf0f1')
        
        style.configure('Action.TButton',
                       font=('Microsoft YaHei', 10),
                       padding=5)
        
        style.configure('Success.TButton',
                       background='#27ae60',
                       foreground='white')
        
        style.configure('Info.TButton',
                       background='#3498db',
                       foreground='white')
        
        style.configure('Warning.TButton',
                       background='#f39c12',
                       foreground='white')
    
    def create_main_interface(self):
        header_frame = ttk.Frame(self.root, style='Header.TFrame')
        header_frame.pack(fill='x', padx=5, pady=5)
        
        title_label = ttk.Label(header_frame, 
                               text="A股股市分析系统 - 本地桌面版", 
                               style='Title.TLabel')
        title_label.pack(pady=10)
        
        content_frame = ttk.Frame(self.root, style='Content.TFrame')
        content_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        notebook = ttk.Notebook(content_frame)
        notebook.pack(fill='both', expand=True, padx=5, pady=5)
        
        self.create_search_tab(notebook)
        self.create_filter_tab(notebook)
        self.create_about_tab(notebook)
    
    def create_search_tab(self, notebook):
        search_frame = ttk.Frame(notebook)
        notebook.add(search_frame, text="股票查询")
        
        control_frame = ttk.LabelFrame(search_frame, text="查询设置", padding=10)
        control_frame.pack(fill='x', padx=10, pady=5)
        
        row1 = ttk.Frame(control_frame)
        row1.pack(fill='x', pady=5)
        
        ttk.Label(row1, text="股票代码:").pack(side='left', padx=5)
        self.stock_code_var = tk.StringVar(value="000001")
        stock_code_entry = ttk.Entry(row1, textvariable=self.stock_code_var, width=15)
        stock_code_entry.pack(side='left', padx=5)
        
        ttk.Label(row1, text="时间周期:").pack(side='left', padx=20)
        self.period_var = tk.StringVar(value="daily")
        period_combo = ttk.Combobox(row1, textvariable=self.period_var, 
                                   values=["daily", "weekly", "monthly"], 
                                   state="readonly", width=10)
        period_combo.pack(side='left', padx=5)
        
        row2 = ttk.Frame(control_frame)
        row2.pack(fill='x', pady=5)
        
        ttk.Label(row2, text="开始日期:").pack(side='left', padx=5)
        self.start_date_var = tk.StringVar()
        start_date_entry = ttk.Entry(row2, textvariable=self.start_date_var, width=12)
        start_date_entry.pack(side='left', padx=5)
        
        ttk.Label(row2, text="结束日期:").pack(side='left', padx=20)
        self.end_date_var = tk.StringVar()
        end_date_entry = ttk.Entry(row2, textvariable=self.end_date_var, width=12)
        end_date_entry.pack(side='left', padx=5)
        
        self.set_default_dates()
        
        button_frame = ttk.Frame(control_frame)
        button_frame.pack(fill='x', pady=10)
        
        search_btn = ttk.Button(button_frame, text="查询", 
                               command=self.search_stock, style='Action.TButton')
        search_btn.pack(side='left', padx=5)
        
        clear_btn = ttk.Button(button_frame, text="清除", 
                              command=self.clear_search, style='Action.TButton')
        clear_btn.pack(side='left', padx=5)
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(control_frame, variable=self.progress_var, 
                                           mode='indeterminate')
        self.progress_bar.pack(fill='x', pady=5)
        self.progress_bar.pack_forget()
        
        result_frame = ttk.LabelFrame(search_frame, text="查询结果", padding=10)
        result_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        result_paned = ttk.PanedWindow(result_frame, orient='horizontal')
        result_paned.pack(fill='both', expand=True)
        
        left_frame = ttk.Frame(result_paned, width=300)
        result_paned.add(left_frame, weight=1)
        
        info_frame = ttk.LabelFrame(left_frame, text="股票信息", padding=10)
        info_frame.pack(fill='x', padx=5, pady=5)
        
        self.info_text = tk.Text(info_frame, height=8, width=30)
        self.info_text.pack(fill='both', expand=True)
        
        indicator_frame = ttk.LabelFrame(left_frame, text="技术指标", padding=10)
        indicator_frame.pack(fill='x', padx=5, pady=5)
        
        self.ma5_var = tk.BooleanVar(value=True)
        self.ma10_var = tk.BooleanVar(value=True)
        self.ma20_var = tk.BooleanVar(value=False)
        self.ma60_var = tk.BooleanVar(value=False)
        self.macd_var = tk.BooleanVar(value=False)
        self.rsi_var = tk.BooleanVar(value=False)
        self.kdj_var = tk.BooleanVar(value=False)
        self.bb_var = tk.BooleanVar(value=False)
        
        indicators = [
            (self.ma5_var, "MA5"),
            (self.ma10_var, "MA10"),
            (self.ma20_var, "MA20"),
            (self.ma60_var, "MA60"),
            (self.macd_var, "MACD"),
            (self.rsi_var, "RSI"),
            (self.kdj_var, "KDJ"),
            (self.bb_var, "布林带")
        ]
        
        for var, text in indicators:
            cb = ttk.Checkbutton(indicator_frame, text=text, variable=var)
            cb.pack(anchor='w', pady=2)
        
        update_btn = ttk.Button(indicator_frame, text="更新图表", 
                               command=self.update_chart, style='Info.TButton')
        update_btn.pack(pady=10)
        
        right_frame = ttk.Frame(result_paned)
        result_paned.add(right_frame, weight=3)
        
        self.fig = Figure(figsize=(10, 8), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, right_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(search_frame, textvariable=self.status_var, 
                              relief='sunken', anchor='w')
        status_bar.pack(fill='x', padx=5, pady=2)
    
    def create_filter_tab(self, notebook):
        filter_frame = ttk.Frame(notebook)
        notebook.add(filter_frame, text="技术筛选")
        
        condition_frame = ttk.LabelFrame(filter_frame, text="筛选条件设置", padding=10)
        condition_frame.pack(fill='x', padx=10, pady=5)
        
        ma_frame = ttk.LabelFrame(condition_frame, text="均线突破", padding=10)
        ma_frame.pack(fill='x', padx=5, pady=5)
        
        self.ma_cross_enable = tk.BooleanVar()
        ma_cb = ttk.Checkbutton(ma_frame, text="启用均线突破筛选", 
                               variable=self.ma_cross_enable,
                               command=self.toggle_ma_options)
        ma_cb.pack(anchor='w')
        
        self.ma_options_frame = ttk.Frame(ma_frame)
        
        ma_period_row = ttk.Frame(self.ma_options_frame)
        ma_period_row.pack(fill='x', pady=2)
        ttk.Label(ma_period_row, text="均线周期:").pack(side='left', padx=5)
        self.ma_period_var = tk.StringVar(value="5")
        ma_period_combo = ttk.Combobox(ma_period_row, textvariable=self.ma_period_var,
                                      values=["5", "10", "20", "60"], 
                                      state="readonly", width=10)
        ma_period_combo.pack(side='left', padx=5)
        
        ma_cross_row = ttk.Frame(self.ma_options_frame)
        ma_cross_row.pack(fill='x', pady=2)
        ttk.Label(ma_cross_row, text="突破类型:").pack(side='left', padx=5)
        self.ma_cross_type_var = tk.StringVar(value="above")
        ma_cross_combo = ttk.Combobox(ma_cross_row, textvariable=self.ma_cross_type_var,
                                       values=["above", "below"], 
                                       state="readonly", width=15)
        ma_cross_combo.pack(side='left', padx=5)
        
        macd_frame = ttk.LabelFrame(condition_frame, text="MACD金叉/死叉", padding=10)
        macd_frame.pack(fill='x', padx=5, pady=5)
        
        self.macd_cross_enable = tk.BooleanVar()
        macd_cb = ttk.Checkbutton(macd_frame, text="启用MACD交叉筛选", 
                                  variable=self.macd_cross_enable,
                                  command=self.toggle_macd_options)
        macd_cb.pack(anchor='w')
        
        self.macd_options_frame = ttk.Frame(macd_frame)
        
        macd_cross_row = ttk.Frame(self.macd_options_frame)
        macd_cross_row.pack(fill='x', pady=2)
        ttk.Label(macd_cross_row, text="交叉类型:").pack(side='left', padx=5)
        self.macd_cross_type_var = tk.StringVar(value="golden")
        macd_cross_combo = ttk.Combobox(macd_cross_row, textvariable=self.macd_cross_type_var,
                                        values=["golden", "death"], 
                                        state="readonly", width=15)
        macd_cross_combo.pack(side='left', padx=5)
        
        rsi_frame = ttk.LabelFrame(condition_frame, text="RSI超买超卖", padding=10)
        rsi_frame.pack(fill='x', padx=5, pady=5)
        
        self.rsi_extreme_enable = tk.BooleanVar()
        rsi_cb = ttk.Checkbutton(rsi_frame, text="启用RSI极值筛选", 
                                  variable=self.rsi_extreme_enable,
                                  command=self.toggle_rsi_options)
        rsi_cb.pack(anchor='w')
        
        self.rsi_options_frame = ttk.Frame(rsi_frame)
        
        rsi_period_row = ttk.Frame(self.rsi_options_frame)
        rsi_period_row.pack(fill='x', pady=2)
        ttk.Label(rsi_period_row, text="RSI周期:").pack(side='left', padx=5)
        self.rsi_period_var = tk.StringVar(value="14")
        rsi_period_combo = ttk.Combobox(rsi_period_row, textvariable=self.rsi_period_var,
                                        values=["6", "12", "14", "24"], 
                                        state="readonly", width=10)
        rsi_period_combo.pack(side='left', padx=5)
        
        rsi_extreme_row = ttk.Frame(self.rsi_options_frame)
        rsi_extreme_row.pack(fill='x', pady=2)
        ttk.Label(rsi_extreme_row, text="极值类型:").pack(side='left', padx=5)
        self.rsi_extreme_type_var = tk.StringVar(value="overbought")
        rsi_extreme_combo = ttk.Combobox(rsi_extreme_row, textvariable=self.rsi_extreme_type_var,
                                          values=["overbought", "oversold"], 
                                          state="readonly", width=15)
        rsi_extreme_combo.pack(side='left', padx=5)
        
        button_frame = ttk.Frame(condition_frame)
        button_frame.pack(fill='x', pady=10)
        
        filter_btn = ttk.Button(button_frame, text="开始筛选", 
                               command=self.filter_stocks, style='Success.TButton')
        filter_btn.pack(side='left', padx=5)
        
        clear_btn = ttk.Button(button_frame, text="清除条件", 
                              command=self.clear_filter, style='Action.TButton')
        clear_btn.pack(side='left', padx=5)
        
        self.filter_progress_var = tk.DoubleVar()
        self.filter_progress_bar = ttk.Progressbar(button_frame, variable=self.filter_progress_var, 
                                                   mode='indeterminate')
        self.filter_progress_bar.pack(side='left', fill='x', expand=True, padx=10)
        self.filter_progress_bar.pack_forget()
        
        result_frame = ttk.LabelFrame(filter_frame, text="筛选结果", padding=10)
        result_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.result_count_var = tk.StringVar(value="找到 0 只股票")
        result_count_label = ttk.Label(result_frame, textvariable=self.result_count_var, 
                                      font=('Microsoft YaHei', 12, 'bold'))
        result_count_label.pack(pady=5)
        
        columns = ('代码', '名称', '当前价', '涨跌幅', '成交量(万)', '市值(亿)')
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show='headings', height=15)
        
        column_widths = {'代码': 80, '名称': 120, '当前价': 80, '涨跌幅': 80, 
                        '成交量(万)': 100, '市值(亿)': 100}
        
        for col in columns:
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=column_widths[col], anchor='center')
        
        scrollbar = ttk.Scrollbar(result_frame, orient='vertical', command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=scrollbar.set)
        
        tree_frame = ttk.Frame(result_frame)
        tree_frame.pack(fill='both', expand=True)
        
        self.result_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.result_tree.bind('<Double-1>', self.on_result_double_click)
        
        result_button_frame = ttk.Frame(result_frame)
        result_button_frame.pack(fill='x', pady=5)
        
        export_btn = ttk.Button(result_button_frame, text="导出结果", 
                               command=self.export_results, style='Info.TButton')
        export_btn.pack(side='left', padx=5)
        
        self.filter_status_var = tk.StringVar(value="请设置筛选条件并点击'开始筛选'")
        filter_status_bar = ttk.Label(filter_frame, textvariable=self.filter_status_var, 
                                     relief='sunken', anchor='w')
        filter_status_bar.pack(fill='x', padx=5, pady=2)
    
    def create_about_tab(self, notebook):
        about_frame = ttk.Frame(notebook)
        notebook.add(about_frame, text="关于系统")
        
        info_frame = ttk.LabelFrame(about_frame, text="系统信息", padding=20)
        info_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        info_text = """
A股股市分析系统 - 本地桌面版
基于技术指标的专业股票筛选和分析平台

=== 功能特性 ===
- 股票历史K线数据查询
- 多种技术指标计算和显示
- 智能技术指标筛选
- 本地数据存储和管理
- 专业的图表可视化

=== 技术指标支持 ===
- 移动平均线 (MA5, MA10, MA20, MA60)
- MACD (指数平滑异同移动平均线)
- RSI (相对强弱指数)
- KDJ (随机指标)
- 布林带 (BOLL)

=== 筛选条件 ===
- 均线突破筛选
- MACD金叉/死叉筛选
- RSI超买超卖筛选
- 多条件组合筛选

=== 技术架构 ===
- Python 3.7+
- Tkinter (GUI框架)
- akshare (数据获取)
- pandas (数据处理)
- TA-Lib (技术分析)
- matplotlib (图表可视化)

=== 数据源 ===
- 新浪财经
- 腾讯财经
- 东方财富

=== 版本信息 ===
版本: 1.1.0
构建日期: 2024年

=== 免责声明 ===
本系统仅供学习和研究使用，不构成投资建议。
投资有风险，请谨慎决策。
        """
        
        info_display = scrolledtext.ScrolledText(info_frame, wrap='word', width=60, height=25)
        info_display.pack(fill='both', expand=True)
        info_display.insert('1.0', info_text)
        info_display.config(state='disabled')
        
        button_frame = ttk.Frame(about_frame)
        button_frame.pack(fill='x', padx=20, pady=10)
        
        check_update_btn = ttk.Button(button_frame, text="检查更新", 
                                      command=self.check_update, style='Info.TButton')
        check_update_btn.pack(side='left', padx=5)
        
        visit_website_btn = ttk.Button(button_frame, text="访问官网", 
                                       command=self.visit_website, style='Info.TButton')
        visit_website_btn.pack(side='left', padx=5)
        
        contact_btn = ttk.Button(button_frame, text="联系我们", 
                                 command=self.contact_us, style='Info.TButton')
        contact_btn.pack(side='left', padx=5)
    
    def set_default_dates(self):
        today = datetime.now()
        one_year_ago = today - timedelta(days=365)
        
        self.start_date_var.set(one_year_ago.strftime('%Y-%m-%d'))
        self.end_date_var.set(today.strftime('%Y-%m-%d'))
    
    def toggle_ma_options(self):
        if self.ma_cross_enable.get():
            self.ma_options_frame.pack(fill='x', pady=5)
        else:
            self.ma_options_frame.pack_forget()
    
    def toggle_macd_options(self):
        if self.macd_cross_enable.get():
            self.macd_options_frame.pack(fill='x', pady=5)
        else:
            self.macd_options_frame.pack_forget()
    
    def toggle_rsi_options(self):
        if self.rsi_extreme_enable.get():
            self.rsi_options_frame.pack(fill='x', pady=5)
        else:
            self.rsi_options_frame.pack_forget()
    
    def search_stock(self):
        stock_code = self.stock_code_var.get().strip()
        if not stock_code:
            messagebox.showwarning("警告", "请输入股票代码")
            return
        
        self.progress_bar.pack(fill='x', pady=5)
        self.status_var.set("正在查询股票数据...")
        
        thread = threading.Thread(target=self._search_stock_thread, args=(stock_code,))
        thread.daemon = True
        thread.start()
    
    def _search_stock_thread(self, stock_code):
        try:
            period = self.period_var.get()
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            
            kline_data = self.data_service.get_kline_data(
                stock_code, period, start_date, end_date, use_cache=True
            )
            
            if kline_data is None or len(kline_data) == 0:
                self.message_queue.put(('error', f"无法获取股票 {stock_code} 的数据"))
                return
            
            indicators = self.indicator_calculator.calculate_all(kline_data)
            
            stock_info = self.data_service.get_stock_info(stock_code)
            
            self.message_queue.put(('search_result', {
                'stock_code': stock_code,
                'kline_data': kline_data,
                'indicators': indicators,
                'stock_info': stock_info
            }))
            
        except Exception as e:
            self.message_queue.put(('error', f"查询失败: {str(e)}"))
    
    def update_chart(self):
        if not hasattr(self, 'current_stock') or not self.current_stock:
            messagebox.showinfo("提示", "请先查询股票数据")
            return
        
        try:
            self.fig.clear()
            
            ax1 = self.fig.add_subplot(211)
            ax2 = self.fig.add_subplot(212)
            
            kline_data = self.stock_data[self.current_stock]['kline_data']
            indicators = self.stock_data[self.current_stock]['indicators']
            
            import pandas as pd
            dates = pd.to_datetime(kline_data['日期'])
            
            opens = kline_data['开盘'].values
            highs = kline_data['最高'].values
            lows = kline_data['最低'].values
            closes = kline_data['收盘'].values
            
            colors = ['red' if close >= open else 'green' 
                     for close, open in zip(closes, opens)]
            
            for i, (date, open_price, high, low, close_price, color) in enumerate(
                    zip(dates, opens, highs, lows, closes, colors)):
                ax1.plot([date, date], [low, high], color=color, linewidth=0.6)
                if open_price != close_price:
                    ax1.bar(date, abs(close_price - open_price), bottom=min(open_price, close_price), 
                           color=color, width=0.6, edgecolor=color)
                else:
                    ax1.plot([date, date], [open_price, close_price], color=color, linewidth=1)
            
            import numpy as np
            if self.ma5_var.get() and 'ma5' in indicators:
                ma5 = np.array(indicators['ma5'])
                valid_idx = ~np.isnan(ma5)
                ax1.plot(dates[valid_idx], ma5[valid_idx], label='MA5', color='orange', alpha=0.7)
            
            if self.ma10_var.get() and 'ma10' in indicators:
                ma10 = np.array(indicators['ma10'])
                valid_idx = ~np.isnan(ma10)
                ax1.plot(dates[valid_idx], ma10[valid_idx], label='MA10', color='purple', alpha=0.7)
            
            if self.ma20_var.get() and 'ma20' in indicators:
                ma20 = np.array(indicators['ma20'])
                valid_idx = ~np.isnan(ma20)
                ax1.plot(dates[valid_idx], ma20[valid_idx], label='MA20', color='brown', alpha=0.7)
            
            if self.ma60_var.get() and 'ma60' in indicators:
                ma60 = np.array(indicators['ma60'])
                valid_idx = ~np.isnan(ma60)
                ax1.plot(dates[valid_idx], ma60[valid_idx], label='MA60', color='pink', alpha=0.7)
            
            if self.bb_var.get() and 'bb_upper' in indicators:
                bb_upper = np.array(indicators['bb_upper'])
                bb_middle = np.array(indicators['bb_middle'])
                bb_lower = np.array(indicators['bb_lower'])
                
                valid_idx = ~np.isnan(bb_upper)
                ax1.plot(dates[valid_idx], bb_upper[valid_idx], label='布林带上轨', 
                        color='gray', linestyle='--', alpha=0.7)
                ax1.plot(dates[valid_idx], bb_middle[valid_idx], label='布林带中轨', 
                        color='blue', linestyle='--', alpha=0.7)
                ax1.plot(dates[valid_idx], bb_lower[valid_idx], label='布林带下轨', 
                        color='gray', linestyle='--', alpha=0.7)
            
            ax1.set_title(f"{self.current_stock} K线图")
            ax1.set_ylabel("价格")
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax1.xaxis.set_major_locator(mdates.MonthLocator())
            plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)
            
            volumes = kline_data['成交量'].values
            ax2.bar(dates, volumes, color='blue', alpha=0.6)
            ax2.set_ylabel("成交量")
            ax2.set_xlabel("日期")
            ax2.grid(True, alpha=0.3)
            
            ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x/10000:.0f}万'))
            
            ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            ax2.xaxis.set_major_locator(mdates.MonthLocator())
            plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)
            
            self.fig.tight_layout()
            
            self.canvas.draw()
            
            self.status_var.set("图表已更新")
            
        except Exception as e:
            messagebox.showerror("错误", f"更新图表失败: {str(e)}")
    
    def clear_search(self):
        self.stock_code_var.set("000001")
        self.set_default_dates()
        self.period_var.set("daily")
        
        self.fig.clear()
        self.canvas.draw()
        
        self.info_text.delete('1.0', 'end')
        
        self.current_stock = None
        self.stock_data = {}
        
        self.status_var.set("已清除搜索内容")
    
    def filter_stocks(self):
        filters = []
        
        if self.ma_cross_enable.get():
            filters.append({
                'type': 'ma_cross',
                'params': {
                    'period': int(self.ma_period_var.get()),
                    'cross_type': self.ma_cross_type_var.get()
                }
            })
        
        if self.macd_cross_enable.get():
            filters.append({
                'type': 'macd_cross',
                'params': {
                    'cross_type': self.macd_cross_type_var.get()
                }
            })
        
        if self.rsi_extreme_enable.get():
            filters.append({
                'type': 'rsi_extreme',
                'params': {
                    'period': int(self.rsi_period_var.get()),
                    'extreme_type': self.rsi_extreme_type_var.get()
                }
            })
        
        if len(filters) == 0:
            messagebox.showwarning("警告", "请至少选择一个筛选条件")
            return
        
        self.filter_progress_bar.pack(side='left', fill='x', expand=True, padx=10)
        self.filter_status_var.set("正在筛选股票，请稍候...")
        
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        thread = threading.Thread(target=self._filter_stocks_thread, args=(filters,))
        thread.daemon = True
        thread.start()
    
    def _filter_stocks_thread(self, filters):
        try:
            filtered_stocks = self.stock_filter.filter(filters, limit=100)
            self.message_queue.put(('filter_result', filtered_stocks))
            
        except Exception as e:
            self.message_queue.put(('error', f"筛选失败: {str(e)}"))
    
    def clear_filter(self):
        self.ma_cross_enable.set(False)
        self.macd_cross_enable.set(False)
        self.rsi_extreme_enable.set(False)
        
        self.ma_options_frame.pack_forget()
        self.macd_options_frame.pack_forget()
        self.rsi_options_frame.pack_forget()
        
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        self.result_count_var.set("找到 0 只股票")
        self.filter_status_var.set("请设置筛选条件并点击'开始筛选'")
    
    def export_results(self):
        results = []
        for item in self.result_tree.get_children():
            values = self.result_tree.item(item)['values']
            results.append({
                '代码': values[0],
                '名称': values[1],
                '当前价': values[2],
                '涨跌幅': values[3],
                '成交量(万)': values[4],
                '市值(亿)': values[5]
            })
        
        if len(results) == 0:
            messagebox.showinfo("提示", "没有可导出的结果")
            return
        
        try:
            import pandas as pd
            df = pd.DataFrame(results)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"stock_filter_results_{timestamp}.xlsx"
            
            df.to_excel(filename, index=False)
            
            messagebox.showinfo("成功", f"结果已导出到: {filename}")
            
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {str(e)}")
    
    def on_result_double_click(self, event):
        selection = self.result_tree.selection()
        if selection:
            item = self.result_tree.item(selection[0])
            stock_code = item['values'][0]
            
            notebook = self.root.nametowidget(self.root.winfo_children()[0].winfo_children()[1])
            notebook.select(0)
            
            self.stock_code_var.set(stock_code)
            self.search_stock()
    
    def check_update(self):
        messagebox.showinfo("检查更新", "当前已是最新版本")
    
    def visit_website(self):
        messagebox.showinfo("访问官网", "官网正在建设中...")
    
    def contact_us(self):
        messagebox.showinfo("联系我们", "邮箱: support@stockanalyzer.com")
    
    def process_messages(self):
        try:
            while True:
                try:
                    msg_type, msg_data = self.message_queue.get_nowait()
                    
                    if msg_type == 'search_result':
                        self.handle_search_result(msg_data)
                    elif msg_type == 'filter_result':
                        self.handle_filter_result(msg_data)
                    elif msg_type == 'error':
                        self.handle_error(msg_data)
                    
                except queue.Empty:
                    break
                
        except Exception as e:
            print(f"处理消息时出错: {e}")
        
        self.root.after(100, self.process_messages)
    
    def handle_search_result(self, data):
        try:
            stock_code = data['stock_code']
            kline_data = data['kline_data']
            indicators = data['indicators']
            stock_info = data['stock_info']
            
            self.current_stock = stock_code
            self.stock_data[stock_code] = {
                'kline_data': kline_data,
                'indicators': indicators,
                'stock_info': stock_info
            }
            
            self.update_stock_info(stock_info)
            
            self.update_chart()
            
            self.progress_bar.pack_forget()
            self.status_var.set(f"查询完成: {stock_code}")
            
        except Exception as e:
            print(f"处理搜索结果时出错: {e}")
    
    def handle_filter_result(self, filtered_stocks):
        try:
            for item in self.result_tree.get_children():
                self.result_tree.delete(item)
            
            for stock in filtered_stocks:
                change_class = 'positive' if stock['change_percent'] >= 0 else 'negative'
                self.result_tree.insert('', 'end', values=(
                    stock['code'],
                    stock['name'],
                    f"{stock['price']:.2f}",
                    f"{stock['change_percent']:+.2f}%",
                    f"{stock['volume']/10000:.2f}",
                    f"{stock['market_value']/100000000:.2f}"
                ), tags=(change_class,))
            
            self.result_count_var.set(f"找到 {len(filtered_stocks)} 只股票")
            
            self.filter_progress_bar.pack_forget()
            self.filter_status_var.set(f"筛选完成，找到 {len(filtered_stocks)} 只符合条件的股票")
            
        except Exception as e:
            print(f"处理筛选结果时出错: {e}")
    
    def handle_error(self, error_msg):
        try:
            messagebox.showerror("错误", error_msg)
            
            self.progress_bar.pack_forget()
            self.filter_progress_bar.pack_forget()
            
            self.status_var.set("发生错误")
            self.filter_status_var.set("筛选失败")
            
        except Exception as e:
            print(f"处理错误消息时出错: {e}")
    
    def update_stock_info(self, stock_info):
        try:
            if stock_info:
                info_text = f"""代码: {stock_info['code']}
名称: {stock_info['name']}
当前价: {stock_info['price']:.2f}
涨跌幅: {stock_info['change_percent']:+.2f}%
成交量: {stock_info['volume']/10000:.2f}万
市值: {stock_info['market_value']/100000000:.2f}亿"""
                
                self.info_text.delete('1.0', 'end')
                self.info_text.insert('1.0', info_text)
            else:
                self.info_text.delete('1.0', 'end')
                self.info_text.insert('1.0', "未找到股票信息")
                
        except Exception as e:
            print(f"更新股票信息时出错: {e}")
    
    def on_closing(self):
        if messagebox.askokcancel("退出", "确定要退出A股股市分析系统吗？"):
            self.root.destroy()


def main():
    root = tk.Tk()
    app = StockAnalyzerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
