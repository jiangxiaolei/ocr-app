@echo off
chcp 65001 >nul
title 踏勘表 OCR 识别系统

echo.
echo ========================================
echo   踏勘表 OCR 识别系统 - 安装启动
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 请先安装 Python！https://www.python.org/downloads/
    pause
    exit /b
)

:: 创建虚拟环境（首次）
if not exist "venv\Scripts\python.exe" (
    echo [1/3] 创建虚拟环境...
    python -m venv venv
)

:: 激活虚拟环境
call venv\Scripts\activate

:: 检查 .env
if not exist ".env" (
    echo.
    echo [警告] 未找到 .env 文件！
    echo 请复制 .env.example 为 .env 并填入你的 API Key
    echo.
    pause
    exit /b
)

:: 安装依赖（首次）
if not exist "venv\.deps_installed" (
    echo [2/3] 安装依赖...
    pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    type nul > venv\.deps_installed
)

echo [3/3] 启动服务...
echo.
echo 服务启动后，浏览器打开 http://localhost:8080
echo 按 Ctrl+C 停止服务
echo.

python app.py
pause
