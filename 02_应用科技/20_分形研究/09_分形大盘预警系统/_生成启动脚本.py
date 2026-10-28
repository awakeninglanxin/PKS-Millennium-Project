# -*- coding: utf-8 -*-
"""生成 启动分形预警.bat / 停止分形预警.bat （GBK + CRLF）"""
import os
from pathlib import Path

BASE = Path(r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\20_分形研究\09_分形大盘预警系统")

START = r'''@echo off
chcp 936 >nul
title 分形大盘预警系统 - 智能启动
setlocal enabledelayedexpansion

set "PORT=5002"
set "URL=http://127.0.0.1:%PORT%/"
set "APP=%~dp0app.py"
set "LOGDIR=%~dp0logs"
if not exist "%LOGDIR%" mkdir "%LOGDIR%"

echo ================================================
echo   分形大盘预警系统 v1.1 - 智能启动
echo   真实数据模式 (腾讯行情 K 线)
echo ================================================
echo.

echo [1/4] 检测端口 %PORT% ...
netstat -ano | findstr ":%PORT% " | findstr /I "LISTENING" >nul
if %errorlevel%==0 (
    echo      端口 %PORT% 已在监听, 复用现有服务。
    goto READY
)
echo      端口空闲, 准备启动。

echo.
echo [2/4] 探测可用的 Python 环境 (需 flask+pandas+numpy) ...
set "PYEXE="
for %%P in (
    "C:\Users\ThinkPad\.workbuddy\binaries\python\envs\fractal-env\Scripts\python.exe"
    "D:\Program Files\Python312\python.exe"
    "C:\Users\ThinkPad\.workbuddy\binaries\python\versions\3.13.12\python.exe"
    "python"
) do (
    if not defined PYEXE (
        "%%~P" -c "import flask,pandas,numpy" >nul 2>&1
        if !errorlevel!==0 (
            set "PYEXE=%%~P"
            echo      选中: %%~P
        )
    )
)
if not defined PYEXE (
    echo.
    echo [X] 未找到带 flask/pandas/numpy 的 Python。
    echo     请先安装:  pip install flask pandas numpy
    echo.
    pause
    exit /b 1
)

echo.
echo [3/4] 启动服务（最小化窗口, 关闭本窗口不影响）...
REM 关键: 重定向必须用 cmd /c 包一层, 否则 >log 会作用在 start 本身而不是 python
start "分形预警服务" /MIN cmd /c ""%PYEXE%" -u "%APP%" 1>"%LOGDIR%\app.log" 2>&1"
echo      已提交启动请求。

echo.
echo [4/4] 等待服务就绪（首次需拉取 20 只权重股近 400 天行情, 约 30-90 秒）
echo      每个点代表一次探测, 请耐心等待:
set /a TRY=0

:WAIT
set /a TRY+=1
if !TRY! GTR 75 (
    echo.
    echo [X] 等待超时，约 5 分钟。请查看日志:
    echo     %LOGDIR%\app.log
    echo.
    pause
    exit /b 1
)
REM 用 ping 做延时: 不依赖 timeout 命令 (PATH 含 Git Bash 时会误命中 GNU timeout)
ping -n 3 127.0.0.1 >nul
curl -s --noproxy "*" -o nul -m 5 "%URL%" >nul 2>&1
if !errorlevel!==0 goto READY
<nul set /p "=."
goto WAIT

:READY
echo.
echo ================================================
echo   服务已就绪: %URL%
echo   正在打开浏览器 ...
echo ================================================
echo.
echo   提示:
echo     - 服务以最小化窗口运行, 关闭本窗口不影响
echo     - 日志文件: %LOGDIR%\app.log
echo     - 停止服务: 运行同目录 [停止分形预警.bat]
echo.
start "" "%URL%"
ping -n 7 127.0.0.1 >nul
'''

STOP = r'''@echo off
chcp 936 >nul
title 分形大盘预警系统 - 停止服务
echo ================================================
echo   停止分形大盘预警服务（端口 5002）
echo ================================================
echo.

set "FOUND=0"
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":5002 " ^| findstr /I "LISTENING"') do (
    echo   发现监听进程 PID=%%a, 正在终止 ...
    taskkill /PID %%a /F >nul 2>&1
    set "FOUND=1"
)

if "%FOUND%"=="0" (
    echo   端口 5002 无监听进程, 服务未在运行。
) else (
    echo   已终止。
)

taskkill /FI "WINDOWTITLE eq 分形预警服务*" /F >nul 2>&1
echo.
echo 完成。
ping -n 5 127.0.0.1 >nul
'''

for name, content in (("启动分形预警.bat", START), ("停止分形预警.bat", STOP)):
    p = BASE / name
    with open(p, "w", encoding="gbk", newline="\r\n") as f:
        f.write(content)
    print(f"OK  {p}  {p.stat().st_size} bytes")
