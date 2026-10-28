@echo off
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
