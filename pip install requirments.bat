@echo off
chcp 65001
title Install Dependencies
echo ==============================================
echo          MultiCalculator Dependencies
echo ==============================================

echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python not found! Install Python first.
    pause
    exit /b 1
)

echo Installing libraries...
python -m pip install matplotlib numpy sympy pyinstaller -i https://pypi.tuna.tsinghua.edu.cn/simple

echo ==============================================
echo                 FINISHED
echo ==============================================
pause