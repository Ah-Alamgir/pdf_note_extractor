@echo off
title PDF NoteMaster - Glass Edition Launcher
cd /d "%~dp0"
start "" pyw -3.14 main.py
if errorlevel 1 (
    py -3.14 main.py
    if errorlevel 1 py main.py
)
