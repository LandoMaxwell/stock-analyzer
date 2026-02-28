#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A股股市分析系统 - 桌面版本启动脚本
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
        import tkinter
        import akshare
        import pandas
        import numpy
        import talib
        import matplotlib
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
    
    # 检查是否支持GUI
    try:
        import tkinter
        root = tkinter.Tk()
        root.withdraw()  # 隐藏测试窗口
        root.destroy()
        print("✓ GUI环境可用")
    except Exception as e:
        print(f"✗ GUI环境不可用: {e}")
        return False
    
    return True

def start_application():
    """启动桌面应用"""
    print("正在启动A股股市分析系统桌面版...")
    
    try:
        import desktop_app
        
        print("=" * 50)
        print("🚀 A股股市分析系统桌面版已启动!")
        print("📊 请使用图形界面进行操作")
        print("💡 点击窗口右上角的 × 按钮退出")
        print("=" * 50)
        
        # 启动桌面应用
        desktop_app.main()
        
    except Exception as e:
        print(f"✗ 启动失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("🎯 A股股市分析系统 - 桌面版")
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
    
    # 启动应用
    try:
        start_application()
    except KeyboardInterrupt:
        print("\n👋 感谢使用A股股市分析系统桌面版!")
        sys.exit(0)
    except Exception as e:
        print(f"✗ 系统运行错误: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
