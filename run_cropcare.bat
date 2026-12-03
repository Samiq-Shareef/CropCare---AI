
@echo off
setlocal

cd /d "%~dp0"
title CropCare AI

echo.
echo ======================================
echo          CROPCARE AI
echo     AI-Based Crop Disease Detection
echo ======================================
echo.

REM Check virtual environment
if not exist "venv\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found.
    echo Please check the venv folder.
    pause
    exit /b 1
)

REM Check main application
if not exist "app_redesigned23.py" (
    echo ERROR: app_redesigned23.py not found.
    pause
    exit /b 1
)

echo Starting CropCare AI...
echo.

REM Launch Streamlit
"venv\Scripts\python.exe" -m streamlit run "app_redesigned23.py"

if errorlevel 1 (
    echo.
    echo CropCare AI stopped with an error.
)

pause
endlocal
