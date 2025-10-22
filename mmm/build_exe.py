#!/usr/bin/env python3
"""
打包脚本 - 将湿度仿真系统打包为可执行文件
使用方法: python build_exe.py
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


def check_pyinstaller():
    """检查是否安装了PyInstaller"""
    try:
        import PyInstaller
        return True
    except ImportError:
        return False


def install_dependencies():
    """安装必要的依赖包"""
    print("正在安装依赖包...")

    requirements = [
        "numpy>=1.21.0",
        "matplotlib>=3.5.0",
        "pandas>=1.3.0",
        "openpyxl>=3.0.0",
        "pyinstaller>=5.0.0"
    ]

    for package in requirements:
        print(f"安装 {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])


def build_executable():
    """构建可执行文件"""
    print("开始构建可执行文件...")

    # PyInstaller配置
    spec_content = f"""
# -*- mode: python ; coding: utf-8 -*-

import sys
from PyInstaller.utils.hooks import collect_all

# 收集所有必要的文件
datas = []
hiddenimports = []

# Matplotlib相关
mpl_data = collect_all('matplotlib')
datas.extend(mpl_data[0])
hiddenimports.extend(mpl_data[1])

# Pandas相关  
pandas_data = collect_all('pandas')
datas.extend(pandas_data[0])
hiddenimports.extend(pandas_data[1])

# Numpy相关
numpy_data = collect_all('numpy')
datas.extend(numpy_data[0])
hiddenimports.extend(numpy_data[1])

# Tkinter相关
if sys.platform == 'win32':
    hiddenimports.append('tkinter')

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='HumidityTesterSim',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico' if os.path.exists('icon.ico') else None,
)
"""

    # 写入spec文件
    with open("HumidityTesterSim.spec", "w", encoding="utf-8") as f:
        f.write(spec_content)

    # 运行PyInstaller
    try:
        subprocess.check_call([
            sys.executable, "-m", "PyInstaller",
            "HumidityTesterSim.spec",
            "--onefile",
            "--windowed",
            "--clean"
        ])

        print("构建成功！")
        print(f"可执行文件位置: dist/HumidityTesterSim.exe")

    except subprocess.CalledProcessError as e:
        print(f"构建失败: {e}")
        return False

    return True


def create_installer():
    """创建安装包（可选）"""
    print("创建安装包...")

    # 创建发布目录
    dist_dir = Path("dist")
    release_dir = Path("release")
    release_dir.mkdir(exist_ok=True)

    # 复制文件
    exe_file = dist_dir / "HumidityTesterSim.exe"
    if exe_file.exists():
        shutil.copy2(exe_file, release_dir / "湿度测试装置仿真系统.exe")
        print(f"已复制可执行文件到: {release_dir}")

    # 创建说明文件
    readme_content = """多场景智能湿度测试装置 - 仿真系统

使用说明:
1. 直接运行 "湿度测试装置仿真系统.exe" 即可启动程序
2. 程序会自动模拟空气湿度和土壤湿度的监测
3. 可以通过界面设置不同的测试场景和报警阈值
4. 支持数据导出到Excel格式

系统要求:
- Windows 7/8/10/11
- 至少4GB内存
- 屏幕分辨率1280x800以上

技术支持:
基于实际项目方案开发的仿真系统
"""

    with open(release_dir / "使用说明.txt", "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("安装包创建完成！")


def main():
    """主函数"""
    print("=" * 50)
    print("多场景智能湿度测试装置 - 仿真系统打包工具")
    print("=" * 50)

    # 检查工作目录
    if not os.path.exists("main.py"):
        print("错误: 请在项目根目录运行此脚本")
        input("按回车键退出...")
        return

    # 检查PyInstaller
    if not check_pyinstaller():
        print("检测到未安装PyInstaller，正在安装...")
        install_dependencies()

    # 构建可执行文件
    if build_executable():
        create_installer()

        print("\n" + "=" * 50)
        print("打包完成！")
        print("可执行文件: dist/HumidityTesterSim.exe")
        print("发布文件: release/目录")
        print("=" * 50)
    else:
        print("\n打包失败，请检查错误信息")

    input("\n按回车键退出...")


if __name__ == "__main__":
    main()