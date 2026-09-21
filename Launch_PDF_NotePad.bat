@echo off
title PDF NoteMaster Launcher
cd /d "%~dp0"
start "" pyw main.py
if errorlevel 1 (
    echo Launching with standard python interpreter...
    py main.py
)
