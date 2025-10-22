#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
欧路词典转换工具包 - 主启动脚本
提供图形界面和命令行界面
"""

import sys
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import subprocess
import configparser
from pathlib import Path
import json
from datetime import datetime

class EuDicConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("欧路词典转换工具包 v1.0")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # 加载配置
        self.config = self.load_config()
        
        # 创建界面
        self.create_widgets()
        
        # 设置样式
        self.setup_styles()
        
    def load_config(self):
        """加载配置文件"""
        config = configparser.ConfigParser()
        config_file = "config.ini"
        
        if os.path.exists(config_file):
            config.read(config_file, encoding='utf-8')
        else:
            # 创建默认配置
            self.create_default_config(config)
            
        return config
        
    def create_default_config(self, config):
        """创建默认配置"""
        config['PATHS'] = {
            'input_dir': '输入文件',
            'output_dir': '输出文件',
            'tools_dir': '工具'
        }
        config['CONVERSION'] = {
            'default_format': 'eudic',
            'keep_original': 'true',
            'auto_backup': 'true'
        }
        
    def setup_styles(self):
        """设置界面样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置颜色
        style.configure('Title.TLabel', font=('微软雅黑', 16, 'bold'))
        style.configure('Heading.TLabel', font=('微软雅黑', 12, 'bold'))
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 标题
        title_label = ttk.Label(main_frame, text="欧路词典转换工具包", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 创建选项卡
        notebook = ttk.Notebook(main_frame)
        notebook.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 文件转换选项卡
        self.create_conversion_tab(notebook)
        
        # 批量处理选项卡
        self.create_batch_tab(notebook)
        
        # 工具选项卡
        self.create_tools_tab(notebook)
        
        # 设置选项卡
        self.create_settings_tab(notebook)
        
        # 日志区域
        self.create_log_area(main_frame)
        
        # 状态栏
        self.create_status_bar(main_frame)
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
    def create_conversion_tab(self, notebook):
        """创建文件转换选项卡"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="文件转换")
        
        # 输入文件选择
        ttk.Label(frame, text="输入文件:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        input_frame = ttk.Frame(frame)
        input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.input_file_var = tk.StringVar()
        input_entry = ttk.Entry(input_frame, textvariable=self.input_file_var, width=60)
        input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(input_frame, text="浏览", command=self.browse_input_file).grid(row=0, column=1)
        
        input_frame.columnconfigure(0, weight=1)
        
        # 输出目录选择
        ttk.Label(frame, text="输出目录:", style='Heading.TLabel').grid(row=2, column=0, sticky=tk.W, pady=(0, 5))
        
        output_frame = ttk.Frame(frame)
        output_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.output_dir_var = tk.StringVar(value=self.config.get('PATHS', 'output_dir', fallback='输出文件'))
        output_entry = ttk.Entry(output_frame, textvariable=self.output_dir_var, width=60)
        output_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(output_frame, text="浏览", command=self.browse_output_dir).grid(row=0, column=1)
        
        output_frame.columnconfigure(0, weight=1)
        
        # 转换选项
        options_frame = ttk.LabelFrame(frame, text="转换选项", padding="10")
        options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 输出格式
        ttk.Label(options_frame, text="输出格式:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.format_var = tk.StringVar(value="eudic")
        format_combo = ttk.Combobox(options_frame, textvariable=self.format_var, 
                                   values=["eudic", "txt", "json"], state="readonly", width=15)
        format_combo.grid(row=0, column=1, sticky=tk.W)
        
        # 其他选项
        self.keep_original_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="保留原始文件", 
                       variable=self.keep_original_var).grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        self.auto_backup_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="自动备份", 
                       variable=self.auto_backup_var).grid(row=1, column=1, sticky=tk.W, pady=(5, 0))
        
        # 转换按钮
        button_frame = ttk.Frame(frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(button_frame, text="开始转换", command=self.start_conversion, 
                  style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="清空", command=self.clear_conversion).pack(side=tk.LEFT)
        
        frame.columnconfigure(0, weight=1)
        
    def create_batch_tab(self, notebook):
        """创建批量处理选项卡"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="批量处理")
        
        # 输入目录
        ttk.Label(frame, text="输入目录:", style='Heading.TLabel').grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        batch_input_frame = ttk.Frame(frame)
        batch_input_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.batch_input_var = tk.StringVar(value=self.config.get('PATHS', 'input_dir', fallback='输入文件'))
        batch_input_entry = ttk.Entry(batch_input_frame, textvariable=self.batch_input_var, width=60)
        batch_input_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(batch_input_frame, text="浏览", command=self.browse_batch_input).grid(row=0, column=1)
        
        batch_input_frame.columnconfigure(0, weight=1)
        
        # 文件过滤
        filter_frame = ttk.LabelFrame(frame, text="文件过滤", padding="10")
        filter_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(filter_frame, text="文件扩展名:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.file_ext_var = tk.StringVar(value="*.txt,*.csv,*.json")
        ttk.Entry(filter_frame, textvariable=self.file_ext_var, width=30).grid(row=0, column=1, sticky=tk.W)
        
        # 批量选项
        batch_options_frame = ttk.LabelFrame(frame, text="批量选项", padding="10")
        batch_options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.recursive_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(batch_options_frame, text="包含子目录", 
                       variable=self.recursive_var).grid(row=0, column=0, sticky=tk.W)
        
        self.parallel_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(batch_options_frame, text="并行处理", 
                       variable=self.parallel_var).grid(row=0, column=1, sticky=tk.W, padx=(20, 0))
        
        # 进度条
        ttk.Label(frame, text="处理进度:").grid(row=4, column=0, sticky=tk.W, pady=(10, 5))
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 批量处理按钮
        batch_button_frame = ttk.Frame(frame)
        batch_button_frame.grid(row=6, column=0, columnspan=3, pady=(10, 0))
        
        ttk.Button(batch_button_frame, text="开始批量处理", command=self.start_batch_processing, 
                  style='Accent.TButton').pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(batch_button_frame, text="停止", command=self.stop_processing).pack(side=tk.LEFT)
        
        frame.columnconfigure(0, weight=1)
        
    def create_tools_tab(self, notebook):
        """创建工具选项卡"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="工具")
        
        # 工具列表
        tools_frame = ttk.LabelFrame(frame, text="可用工具", padding="10")
        tools_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 工具按钮
        tools = [
            ("词典分析器", "分析词典文件结构和内容", self.run_analyzer),
            ("格式转换器", "转换词典文件格式", self.run_converter),
            ("词典阅读器", "查看词典文件内容", self.run_reader),
            ("JS/TXT转换器", "转换为JS或TXT格式", self.run_js_converter),
            ("环境检测", "检测系统环境", self.run_env_check)
        ]
        
        for i, (name, desc, command) in enumerate(tools):
            tool_frame = ttk.Frame(tools_frame)
            tool_frame.grid(row=i, column=0, sticky=(tk.W, tk.E), pady=2)
            
            ttk.Button(tool_frame, text=name, command=command, width=15).grid(row=0, column=0, padx=(0, 10))
            ttk.Label(tool_frame, text=desc).grid(row=0, column=1, sticky=tk.W)
            
            tool_frame.columnconfigure(1, weight=1)
            
        tools_frame.columnconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        
    def create_settings_tab(self, notebook):
        """创建设置选项卡"""
        frame = ttk.Frame(notebook, padding="10")
        notebook.add(frame, text="设置")
        
        # 路径设置
        paths_frame = ttk.LabelFrame(frame, text="路径设置", padding="10")
        paths_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 工具目录
        ttk.Label(paths_frame, text="工具目录:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.tools_dir_var = tk.StringVar(value=self.config.get('PATHS', 'tools_dir', fallback='工具'))
        ttk.Entry(paths_frame, textvariable=self.tools_dir_var, width=40).grid(row=0, column=1, padx=(10, 0))
        
        # 性能设置
        perf_frame = ttk.LabelFrame(frame, text="性能设置", padding="10")
        perf_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(perf_frame, text="最大并发数:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.max_workers_var = tk.IntVar(value=4)
        ttk.Spinbox(perf_frame, from_=1, to=16, textvariable=self.max_workers_var, width=10).grid(row=0, column=1, padx=(10, 0))
        
        # 保存设置按钮
        ttk.Button(frame, text="保存设置", command=self.save_settings).grid(row=2, column=0, pady=(10, 0))
        
        frame.columnconfigure(0, weight=1)
        
    def create_log_area(self, parent):
        """创建日志区域"""
        log_frame = ttk.LabelFrame(parent, text="运行日志", padding="5")
        log_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=8, wrap=tk.WORD)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        parent.rowconfigure(2, weight=1)
        
    def create_status_bar(self, parent):
        """创建状态栏"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(5, 0))
        
        self.status_var = tk.StringVar(value="就绪")
        ttk.Label(status_frame, textvariable=self.status_var).pack(side=tk.LEFT)
        
        # 时间显示
        self.time_var = tk.StringVar()
        ttk.Label(status_frame, textvariable=self.time_var).pack(side=tk.RIGHT)
        
        self.update_time()
        
    def update_time(self):
        """更新时间显示"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_var.set(current_time)
        self.root.after(1000, self.update_time)
        
    def log_message(self, message):
        """添加日志消息"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()
        
    def browse_input_file(self):
        """浏览输入文件"""
        filename = filedialog.askopenfilename(
            title="选择输入文件",
            filetypes=[
                ("所有支持的文件", "*.txt;*.csv;*.json;*.eudic"),
                ("文本文件", "*.txt"),
                ("CSV文件", "*.csv"),
                ("JSON文件", "*.json"),
                ("EuDic文件", "*.eudic"),
                ("所有文件", "*.*")
            ]
        )
        if filename:
            self.input_file_var.set(filename)
            
    def browse_output_dir(self):
        """浏览输出目录"""
        dirname = filedialog.askdirectory(title="选择输出目录")
        if dirname:
            self.output_dir_var.set(dirname)
            
    def browse_batch_input(self):
        """浏览批量输入目录"""
        dirname = filedialog.askdirectory(title="选择批量输入目录")
        if dirname:
            self.batch_input_var.set(dirname)
            
    def start_conversion(self):
        """开始转换"""
        input_file = self.input_file_var.get()
        output_dir = self.output_dir_var.get()
        
        if not input_file:
            messagebox.showerror("错误", "请选择输入文件")
            return
            
        if not output_dir:
            messagebox.showerror("错误", "请选择输出目录")
            return
            
        self.log_message(f"开始转换文件: {input_file}")
        self.status_var.set("转换中...")
        
        # 在新线程中执行转换
        thread = threading.Thread(target=self._do_conversion, args=(input_file, output_dir))
        thread.daemon = True
        thread.start()
        
    def _do_conversion(self, input_file, output_dir):
        """执行转换（在后台线程中）"""
        try:
            # 这里调用实际的转换脚本
            script_path = os.path.join(self.tools_dir_var.get(), "eudic_converter.py")
            
            cmd = [
                sys.executable, script_path,
                "--input", input_file,
                "--output", output_dir,
                "--format", self.format_var.get()
            ]
            
            if self.keep_original_var.get():
                cmd.append("--keep-original")
                
            if self.auto_backup_var.get():
                cmd.append("--backup")
                
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            
            if result.returncode == 0:
                self.log_message("转换完成！")
                self.status_var.set("转换完成")
                messagebox.showinfo("成功", "文件转换完成！")
            else:
                error_msg = result.stderr or "转换失败"
                self.log_message(f"转换失败: {error_msg}")
                self.status_var.set("转换失败")
                messagebox.showerror("错误", f"转换失败: {error_msg}")
                
        except Exception as e:
            self.log_message(f"转换过程中发生错误: {e}")
            self.status_var.set("发生错误")
            messagebox.showerror("错误", f"转换过程中发生错误: {e}")
            
    def clear_conversion(self):
        """清空转换设置"""
        self.input_file_var.set("")
        self.log_message("已清空转换设置")
        
    def start_batch_processing(self):
        """开始批量处理"""
        input_dir = self.batch_input_var.get()
        
        if not input_dir or not os.path.exists(input_dir):
            messagebox.showerror("错误", "请选择有效的输入目录")
            return
            
        self.log_message(f"开始批量处理目录: {input_dir}")
        self.status_var.set("批量处理中...")
        
        # 在新线程中执行批量处理
        thread = threading.Thread(target=self._do_batch_processing, args=(input_dir,))
        thread.daemon = True
        thread.start()
        
    def _do_batch_processing(self, input_dir):
        """执行批量处理（在后台线程中）"""
        try:
            # 这里实现批量处理逻辑
            self.log_message("批量处理功能开发中...")
            self.status_var.set("就绪")
        except Exception as e:
            self.log_message(f"批量处理过程中发生错误: {e}")
            self.status_var.set("发生错误")
            
    def stop_processing(self):
        """停止处理"""
        self.log_message("停止处理")
        self.status_var.set("已停止")
        
    def run_analyzer(self):
        """运行分析器"""
        self.run_tool("eudic_analyzer.py", "词典分析器")
        
    def run_converter(self):
        """运行转换器"""
        self.run_tool("eudic_converter.py", "格式转换器")
        
    def run_reader(self):
        """运行阅读器"""
        self.run_tool("eudic_reader.py", "词典阅读器")
        
    def run_js_converter(self):
        """运行JS转换器"""
        self.run_tool("eudic_to_js_txt_converter.py", "JS/TXT转换器")
        
    def run_env_check(self):
        """运行环境检测"""
        self.run_tool("../环境检测.py", "环境检测")
        
    def run_tool(self, script_name, tool_name):
        """运行工具"""
        try:
            script_path = os.path.join(self.tools_dir_var.get(), script_name)
            
            if not os.path.exists(script_path):
                messagebox.showerror("错误", f"找不到工具文件: {script_path}")
                return
                
            self.log_message(f"启动{tool_name}...")
            
            # 在新窗口中运行工具
            subprocess.Popen([sys.executable, script_path], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == 'nt' else 0)
                           
        except Exception as e:
            self.log_message(f"启动{tool_name}失败: {e}")
            messagebox.showerror("错误", f"启动{tool_name}失败: {e}")
            
    def save_settings(self):
        """保存设置"""
        try:
            # 更新配置
            if not self.config.has_section('PATHS'):
                self.config.add_section('PATHS')
            if not self.config.has_section('PERFORMANCE'):
                self.config.add_section('PERFORMANCE')
                
            self.config.set('PATHS', 'tools_dir', self.tools_dir_var.get())
            self.config.set('PERFORMANCE', 'max_workers', str(self.max_workers_var.get()))
            
            # 保存到文件
            with open('config.ini', 'w', encoding='utf-8') as f:
                self.config.write(f)
                
            self.log_message("设置已保存")
            messagebox.showinfo("成功", "设置已保存")
            
        except Exception as e:
            self.log_message(f"保存设置失败: {e}")
            messagebox.showerror("错误", f"保存设置失败: {e}")

def main():
    """主函数"""
    # 检查是否有命令行参数
    if len(sys.argv) > 1:
        # 命令行模式
        print("欧路词典转换工具包 - 命令行模式")
        print("使用 --help 查看帮助信息")
        return
        
    # 图形界面模式
    try:
        root = tk.Tk()
        app = EuDicConverterGUI(root)
        
        # 设置窗口图标（如果有的话）
        try:
            root.iconbitmap('icon.ico')
        except:
            pass
            
        root.mainloop()
        
    except ImportError:
        print("无法启动图形界面，tkinter模块不可用")
        print("请使用命令行模式或安装tkinter")
    except Exception as e:
        print(f"启动图形界面失败: {e}")

if __name__ == "__main__":
    main()