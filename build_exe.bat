@echo off
title Building PDF NoteMaster Studio (.exe)
cd /d "%~dp0"
echo Building standalone Windows executable: dist\PDF_NoteMaster.exe ...
py -3.14 -m PyInstaller --noconfirm --clean --onefile --windowed ^
    --name "PDF_NoteMaster" ^
    --icon "assets\app_icon.ico" ^
    --collect-all webview ^
    --collect-all pythonnet ^
    --collect-all clr_loader ^
    --exclude-module customtkinter ^
    --exclude-module numpy ^
    --exclude-module lxml ^
    --exclude-module psutil ^
    --exclude-module torch ^
    --exclude-module scipy ^
    --exclude-module matplotlib ^
    --add-data "ui;ui" ^
    --add-data "assets;assets" ^
    main.py
echo.
if exist "dist\PDF_NoteMaster.exe" (
    echo Build Successful: dist\PDF_NoteMaster.exe
) else (
    echo Build Failed!
)
