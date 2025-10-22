#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
欧路词典转换工具包 - 环境检测脚本
检测系统环境是否满足运行要求
"""

import sys
import os
import platform
import subprocess
import importlib
from pathlib import Path

class EnvironmentChecker:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []
        
    def print_header(self):
        """打印检测开始信息"""
        print("=" * 60)
        print("🔍 欧路词典转换工具包 - 环境检测")
        print("=" * 60)
        print()
        
    def check_system(self):
        """检测操作系统"""
        print("📋 系统信息检测...")
        
        # 操作系统
        system = platform.system()
        version = platform.version()
        architecture = platform.architecture()[0]
        
        print(f"   操作系统: {system}")
        print(f"   系统版本: {version}")
        print(f"   系统架构: {architecture}")
        
        if system != "Windows":
            self.warnings.append("本工具专为Windows 11设计，其他系统可能存在兼容性问题")
        
        if "Windows-10" in version or "Windows-11" in version:
            self.info.append("✅ 操作系统版本兼容")
        else:
            self.warnings.append("建议使用Windows 10/11系统")
            
        print()
        
    def check_python(self):
        """检测Python环境"""
        print("🐍 Python环境检测...")
        
        # Python版本
        python_version = sys.version_info
        print(f"   Python版本: {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        if python_version >= (3, 8):
            self.info.append("✅ Python版本满足要求")
        else:
            self.errors.append("❌ Python版本过低，需要3.8或更高版本")
            
        # Python路径
        python_path = sys.executable
        print(f"   Python路径: {python_path}")
        
        # 检测pip
        try:
            import pip
            pip_version = pip.__version__
            print(f"   pip版本: {pip_version}")
            self.info.append("✅ pip可用")
        except ImportError:
            self.errors.append("❌ pip未安装或不可用")
            
        print()
        
    def check_required_modules(self):
        """检测必需的Python模块"""
        print("📦 Python模块检测...")
        
        required_modules = [
            'os', 'sys', 'struct', 'json', 'datetime', 
            'pathlib', 'configparser', 'argparse'
        ]
        
        optional_modules = [
            'tkinter', 'threading', 'multiprocessing'
        ]
        
        # 检测必需模块
        for module in required_modules:
            try:
                importlib.import_module(module)
                print(f"   ✅ {module}")
            except ImportError:
                print(f"   ❌ {module}")
                self.errors.append(f"缺少必需模块: {module}")
                
        # 检测可选模块
        for module in optional_modules:
            try:
                importlib.import_module(module)
                print(f"   ✅ {module} (可选)")
            except ImportError:
                print(f"   ⚠️  {module} (可选，缺失)")
                self.warnings.append(f"缺少可选模块: {module}")
                
        print()
        
    def check_disk_space(self):
        """检测磁盘空间"""
        print("💾 磁盘空间检测...")
        
        current_dir = Path.cwd()
        
        try:
            # Windows系统磁盘空间检测
            if platform.system() == "Windows":
                import shutil
                total, used, free = shutil.disk_usage(current_dir)
                
                total_gb = total // (1024**3)
                free_gb = free // (1024**3)
                
                print(f"   当前磁盘总空间: {total_gb} GB")
                print(f"   可用空间: {free_gb} GB")
                
                if free_gb >= 1:
                    self.info.append("✅ 磁盘空间充足")
                else:
                    self.warnings.append("⚠️  磁盘空间不足，建议至少保留1GB空间")
                    
        except Exception as e:
            self.warnings.append(f"无法检测磁盘空间: {e}")
            
        print()
        
    def check_memory(self):
        """检测内存"""
        print("🧠 内存检测...")
        
        try:
            if platform.system() == "Windows":
                # 使用wmic命令检测内存
                result = subprocess.run(
                    ['wmic', 'computersystem', 'get', 'TotalPhysicalMemory'],
                    capture_output=True, text=True, shell=True
                )
                
                if result.returncode == 0:
                    lines = result.stdout.strip().split('\n')
                    if len(lines) >= 2:
                        memory_bytes = int(lines[1].strip())
                        memory_gb = memory_bytes // (1024**3)
                        
                        print(f"   系统内存: {memory_gb} GB")
                        
                        if memory_gb >= 4:
                            self.info.append("✅ 内存充足")
                        else:
                            self.warnings.append("⚠️  内存较少，建议4GB以上")
                else:
                    self.warnings.append("无法检测系统内存")
            else:
                self.warnings.append("非Windows系统，跳过内存检测")
                
        except Exception as e:
            self.warnings.append(f"内存检测失败: {e}")
            
        print()
        
    def check_files(self):
        """检测工具文件"""
        print("📁 工具文件检测...")
        
        required_files = [
            "工具/eudic_analyzer.py",
            "工具/eudic_converter.py", 
            "工具/eudic_reader.py",
            "工具/eudic_to_js_txt_converter.py"
        ]
        
        optional_files = [
            "工具/eudic_builder/EuDicBuilder.exe",
            "工具/eudic_builder/CvtStarDict2Txt.exe"
        ]
        
        # 检测必需文件
        for file_path in required_files:
            if os.path.exists(file_path):
                print(f"   ✅ {file_path}")
            else:
                print(f"   ❌ {file_path}")
                self.errors.append(f"缺少必需文件: {file_path}")
                
        # 检测可选文件
        for file_path in optional_files:
            if os.path.exists(file_path):
                print(f"   ✅ {file_path} (可选)")
            else:
                print(f"   ⚠️  {file_path} (可选，缺失)")
                self.warnings.append(f"缺少可选文件: {file_path}")
                
        print()
        
    def check_directories(self):
        """检测目录结构"""
        print("📂 目录结构检测...")
        
        required_dirs = ["工具", "输入文件", "输出文件", "文档"]
        
        for dir_name in required_dirs:
            if os.path.exists(dir_name):
                print(f"   ✅ {dir_name}/")
            else:
                print(f"   ❌ {dir_name}/")
                try:
                    os.makedirs(dir_name, exist_ok=True)
                    print(f"      已自动创建目录: {dir_name}/")
                    self.info.append(f"自动创建目录: {dir_name}")
                except Exception as e:
                    self.errors.append(f"无法创建目录 {dir_name}: {e}")
                    
        print()
        
    def print_summary(self):
        """打印检测总结"""
        print("=" * 60)
        print("📊 检测结果总结")
        print("=" * 60)
        
        if self.info:
            print("\n✅ 正常项目:")
            for item in self.info:
                print(f"   {item}")
                
        if self.warnings:
            print("\n⚠️  警告项目:")
            for item in self.warnings:
                print(f"   {item}")
                
        if self.errors:
            print("\n❌ 错误项目:")
            for item in self.errors:
                print(f"   {item}")
        else:
            print("\n🎉 恭喜！环境检测通过，可以正常使用转换工具！")
            
        print("\n" + "=" * 60)
        
        # 给出建议
        if self.errors:
            print("🔧 建议:")
            print("   请先解决上述错误项目，然后重新运行环境检测")
        elif self.warnings:
            print("💡 建议:")
            print("   警告项目不影响基本功能，但建议解决以获得更好体验")
        else:
            print("🚀 您可以开始使用欧路词典转换工具了！")
            print("   双击 '启动转换.bat' 开始转换，或查看 README.md 了解详细使用方法")
            
    def run_check(self):
        """运行完整检测"""
        self.print_header()
        self.check_system()
        self.check_python()
        self.check_required_modules()
        self.check_disk_space()
        self.check_memory()
        self.check_directories()
        self.check_files()
        self.print_summary()

def main():
    """主函数"""
    # 切换到脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    checker = EnvironmentChecker()
    
    try:
        checker.run_check()
    except KeyboardInterrupt:
        print("\n\n检测被用户中断")
    except Exception as e:
        print(f"\n\n检测过程中发生错误: {e}")
    finally:
        print("\n按任意键退出...")
        try:
            input()
        except:
            pass

if __name__ == "__main__":
    main()