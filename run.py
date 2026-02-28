#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股股市分析系统启动脚本
"""

import os
import sys
import subprocess
import threading
import time
from pathlib import Path

def check_dependencies():
    """检查依赖包是否安装"""
    print("正在检查依赖包...")
    
    try:
        import flask
        import akshare
        import pandas
        import numpy
        import talib
        import plotly
        import requests
        print("✓ 所有依赖包已安装")
        return True
    except ImportError as e:
        print(f"✗ 缺少依赖包: {e}")
        print("正在安装依赖包...")
        return install_dependencies()

def install_dependencies():
    """安装依赖包"""
    try:
        # 获取当前脚本所在目录
        current_dir = Path(__file__).parent
        requirements_file = current_dir / 'requirements.txt'
        
        if requirements_file.exists():
            subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)], check=True)
            print("✓ 依赖包安装完成")
            return True
        else:
            print("✗ requirements.txt 文件不存在")
            return False
    except subprocess.CalledProcessError as e:
        print(f"✗ 依赖包安装失败: {e}")
        return False

def create_directories():
    """创建必要的目录"""
    print("正在创建必要的目录...")
    
    directories = [
        'data',
        'data/cache',
        'data/config',
        'static',
        'static/css',
        'static/js',
        'static/images',
        'templates'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建目录: {directory}")

def check_environment():
    """检查运行环境"""
    print("正在检查运行环境...")
    
    # 检查Python版本
    if sys.version_info < (3, 7):
        print("✗ Python版本过低，需要Python 3.7或更高版本")
        return False
    
    print(f"✓ Python版本: {sys.version}")
    
    # 检查操作系统
    print(f"✓ 操作系统: {os.name}")
    
    return True

def start_application():
    """启动Flask应用"""
    print("正在启动A股股市分析系统...")
    
    try:
        from app import app
        from config import config
        
        # 设置环境变量
        os.environ['FLASK_ENV'] = 'development'
        
        # 获取配置
        config_name = os.environ.get('FLASK_CONFIG', 'default')
        app_config = config[config_name]
        
        print(f"✓ 使用配置: {config_name}")
        print(f"✓ 启动地址: http://{app_config.HOST}:{app_config.PORT}")
        print("=" * 50)
        print("🚀 A股股市分析系统已启动!")
        print("📊 请在浏览器中访问上述地址")
        print("💡 按 Ctrl+C 停止服务")
        print("=" * 50)
        
        # 启动Flask应用
        app.run(
            host=app_config.HOST,
            port=app_config.PORT,
            debug=app_config.DEBUG,
            threaded=True
        )
        
    except Exception as e:
        print(f"✗ 启动失败: {e}")
        return False

def open_browser():
    """自动打开浏览器"""
    import webbrowser
    import time
    
    time.sleep(2)  # 等待服务器启动
    
    try:
        from config import config
        config_name = os.environ.get('FLASK_CONFIG', 'default')
        app_config = config[config_name]
        url = f"http://{app_config.HOST}:{app_config.PORT}"
        webbrowser.open(url)
        print(f"✓ 已自动打开浏览器: {url}")
    except Exception as e:
        print(f"⚠ 自动打开浏览器失败: {e}")

def main():
    """主函数"""
    print("=" * 50)
    print("🎯 A股股市分析系统")
    print("📈 基于技术指标的专业股票筛选和分析平台")
    print("=" * 50)
    
    # 检查运行环境
    if not check_environment():
        print("✗ 环境检查失败")
        sys.exit(1)
    
    # 创建必要的目录
    create_directories()
    
    # 检查依赖包
    if not check_dependencies():
        print("✗ 依赖包检查失败")
        sys.exit(1)
    
    # 在新线程中打开浏览器
    if os.environ.get('FLASK_ENV') == 'development':
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
    
    # 启动应用
    try:
        start_application()
    except KeyboardInterrupt:
        print("\n👋 感谢使用A股股市分析系统!")
        sys.exit(0)
    except Exception as e:
        print(f"✗ 系统运行错误: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
