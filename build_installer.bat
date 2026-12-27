@echo off
title Building PDF NoteMaster Studio Installer (.exe)
cd /d "%~dp0"

echo [1/2] Building PyInstaller onedir bundle: dist\PDF_NoteMaster_App ...
py -3.14 -m PyInstaller --noconfirm --clean PDF_NoteMaster_Installer.spec
if errorlevel 1 (
    echo PyInstaller build failed!
    exit /b 1
)

echo.
echo [2/2] Compiling Inno Setup installer: installer\PDF_NoteMaster_Setup.exe ...
set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=C:\Program Files\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
    echo Inno Setup 6 ^(ISCC.exe^) not found. Install it via: winget install JRSoftware.InnoSetup
    exit /b 1
)

"%ISCC%" installer.iss
if errorlevel 1 (
    echo Inno Setup compilation failed!
    exit /b 1
)

echo.
if exist "installer\PDF_NoteMaster_Setup.exe" (
    echo Build Successful: installer\PDF_NoteMaster_Setup.exe
) else (
    echo Installer output missing!
    exit /b 1
)
