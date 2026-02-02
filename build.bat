@echo off
echo ========================================
echo   Arcade Collection - Build Script
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo Building Arcade Collection executable...
echo.

REM Build the executable
pyinstaller --onefile --noconsole --name ArcadeCollection launcher.py

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo   Build Successful!
    echo ========================================
    echo.
    echo The executable is located at:
    echo   dist\ArcadeCollection.exe
    echo.
    echo You can copy and distribute this file.
    echo ========================================
) else (
    echo.
    echo ========================================
    echo   Build Failed!
    echo ========================================
    echo.
    echo Check the output above for errors.
)

echo.
pause
