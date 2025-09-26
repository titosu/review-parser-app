#!/usr/bin/env python3
"""
电商评论数据解析工具 - Windows本地打包脚本
此脚本用于在有Python环境的Windows计算机上打包应用程序
"""

import os
import sys
import subprocess
import shutil

def check_python():
    """检查Python环境"""
    try:
        result = subprocess.run([sys.executable, "--version"], 
                              capture_output=True, text=True, check=True)
        print(f"Python环境检查通过: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError:
        print("错误: Python环境检查失败")
        return False

def check_pip():
    """检查pip"""
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True, check=True)
        print(f"pip环境检查通过: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError:
        print("错误: pip环境检查失败")
        return False

def install_requirements():
    """安装项目依赖"""
    if not os.path.exists("requirements.txt"):
        print("错误: 找不到 requirements.txt 文件")
        return False
        
    try:
        print("正在安装项目依赖...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("依赖安装完成")
        return True
    except subprocess.CalledProcessError:
        print("错误: 安装依赖失败")
        return False

def install_pyinstaller():
    """安装PyInstaller"""
    try:
        print("正在安装PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], 
                      check=True)
        print("PyInstaller安装完成")
        return True
    except subprocess.CalledProcessError:
        print("错误: 安装PyInstaller失败")
        return False

def build_executable():
    """打包应用程序"""
    if not os.path.exists("final_pyqt_gui.py"):
        print("错误: 找不到主程序文件 final_pyqt_gui.py")
        return False
        
    try:
        print("正在打包应用程序...")
        subprocess.run([sys.executable, "-m", "PyInstaller", "--onefile", "--windowed", "final_pyqt_gui.py"], 
                      check=True)
        print("打包完成！")
        return True
    except subprocess.CalledProcessError:
        print("错误: 打包应用程序失败")
        return False

def main():
    """主函数"""
    print("电商评论数据解析工具 - Windows本地打包程序")
    print("=" * 50)
    print()
    
    # 检查必要文件
    required_files = ["final_pyqt_gui.py", "parse_reviews.py", "requirements.txt"]
    for file in required_files:
        if not os.path.exists(file):
            print(f"错误: 找不到必要文件 {file}")
            return False
    
    # 检查环境并打包
    if not check_python():
        return False
        
    if not check_pip():
        return False
        
    if not install_requirements():
        return False
        
    if not install_pyinstaller():
        return False
        
    if not build_executable():
        return False
    
    # 显示结果
    if os.path.exists("dist/final_pyqt_gui.exe"):
        exe_path = os.path.abspath("dist/final_pyqt_gui.exe")
        print()
        print("打包成功完成！")
        print(f"生成的可执行文件位于: {exe_path}")
        print()
        print("您可以将此文件复制到任何Windows计算机上直接运行")
        return True
    else:
        print("错误: 未找到生成的可执行文件")
        return False

if __name__ == "__main__":
    try:
        success = main()
        if success:
            input("\n按回车键退出...")
        else:
            input("\n打包失败，按回车键退出...")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n用户取消操作")
        sys.exit(1)