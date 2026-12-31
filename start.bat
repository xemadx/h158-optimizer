@echo off
chcp 65001 >nul
title H158-381 Optimizer
cd /d "%~dp0"
python -X utf8 app.py
if errorlevel 1 (
    echo.
    echo [Error] Make sure Python 3.9+ is installed and in PATH.
    pause
)
