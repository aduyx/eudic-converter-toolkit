@echo off
chcp 65001 >nul
title 欧路词典转换工具包

echo.
echo ========================================
echo    欧路词典转换工具包 v1.0
echo    适用于 Windows 11 系统
echo ========================================
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未检测到Python环境
    echo.
    echo 请先安装Python 3.8或更高版本:
    echo 1. 访问 https://www.python.org/downloads/
    echo 2. 下载并安装最新版本的Python
    echo 3. 安装时勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: 显示Python版本
echo ✅ Python环境检测通过
python --version
echo.

:: 检查必要文件
if not exist "启动转换.py" (
    echo ❌ 错误: 找不到启动转换.py文件
    echo 请确保在正确的目录中运行此批处理文件
    pause
    exit /b 1
)

if not exist "工具" (
    echo ❌ 错误: 找不到工具文件夹
    echo 请确保工具文件夹存在且包含必要的转换脚本
    pause
    exit /b 1
)

echo ✅ 文件检查通过
echo.

:: 创建必要的目录
if not exist "输入文件" mkdir "输入文件"
if not exist "输出文件" mkdir "输出文件"
if not exist "logs" mkdir "logs"
if not exist "temp" mkdir "temp"

echo ✅ 目录结构检查完成
echo.

:: 询问用户选择运行模式
echo 请选择运行模式:
echo.
echo [1] 图形界面模式 (推荐)
echo [2] 环境检测
echo [3] 命令行帮助
echo [4] 退出
echo.
set /p choice=请输入选择 (1-4): 

if "%choice%"=="1" goto gui_mode
if "%choice%"=="2" goto env_check
if "%choice%"=="3" goto cmd_help
if "%choice%"=="4" goto exit
goto invalid_choice

:gui_mode
echo.
echo 🚀 启动图形界面模式...
echo.
python "启动转换.py"
if errorlevel 1 (
    echo.
    echo ❌ 图形界面启动失败
    echo 可能原因:
    echo 1. tkinter模块未安装
    echo 2. Python环境配置问题
    echo.
    echo 正在尝试环境检测...
    python "环境检测.py"
)
goto end

:env_check
echo.
echo 🔍 运行环境检测...
echo.
python "环境检测.py"
goto end

:cmd_help
echo.
echo 📖 命令行使用帮助:
echo.
echo 转换单个文件:
echo   python 工具\eudic_converter.py --input "输入文件\example.txt" --output "输出文件"
echo.
echo 分析词典文件:
echo   python 工具\eudic_analyzer.py --file "输入文件\dictionary.eudic"
echo.
echo 查看词典内容:
echo   python 工具\eudic_reader.py --file "输入文件\dictionary.eudic"
echo.
echo 转换为JS/TXT格式:
echo   python 工具\eudic_to_js_txt_converter.py --input "输入文件" --output "输出文件"
echo.
goto end

:invalid_choice
echo.
echo ❌ 无效选择，请输入 1-4 之间的数字
echo.
pause
goto :eof

:exit
echo.
echo 👋 感谢使用欧路词典转换工具包！
goto end

:end
echo.
echo ========================================
echo 按任意键退出...
pause >nul