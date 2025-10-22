#!/usr/bin/env python3
"""
多场景智能湿度测试装置 - 仿真系统
作者: 基于项目方案开发
版本: 1.0
"""

import sys
import os
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("humidity_simulator.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger("HumiditySimulator")


def main():
    """主函数"""
    try:
        # 检查依赖
        check_dependencies()

        logger.info("启动湿度测试装置仿真系统...")

        # 导入并启动GUI
        from gui import HumiditySimulatorApp
        import tkinter as tk

        root = tk.Tk()
        app = HumiditySimulatorApp(root)
        root.mainloop()

        logger.info("仿真系统正常退出")

    except Exception as e:
        logger.error(f"程序运行出错: {e}")
        input("按回车键退出...")
        sys.exit(1)


def check_dependencies():
    """检查必要的依赖包"""
    required_packages = ['numpy', 'matplotlib', 'pandas', 'tkinter']
    missing_packages = []

    for package in required_packages:
        try:
            if package == 'tkinter':
                import tkinter
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("缺少必要的依赖包:")
        for pkg in missing_packages:
            print(f"  - {pkg}")
        print("\n请运行: pip install -r requirements.txt")
        input("按回车键退出...")
        sys.exit(1)


if __name__ == "__main__":
    main()