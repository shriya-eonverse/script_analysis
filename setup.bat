@echo off
REM Setup script for Script Analysis AI on Windows

echo ============================================================
echo Script Analysis AI - Setup
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.7+ from https://www.python.org/
    pause
    exit /b 1
)

echo [1/4] Python version:
python --version
echo.

REM Check if Chrome is installed
echo [2/4] Checking for Chrome browser...
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe" >nul 2>&1
if errorlevel 1 (
    echo WARNING: Chrome browser not found in registry
    echo Please install Chrome from https://www.google.com/chrome/
    echo Then re-run this setup
    pause
)
echo Chrome check complete
echo.

REM Install Python dependencies
echo [3/4] Installing Python dependencies...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)
echo Dependencies installed successfully
echo.

REM Create required directories
echo [4/4] Creating required directories...
if not exist "data" mkdir data
if not exist "data\scripts" mkdir data\scripts
if not exist "data\imdb_data" mkdir data\imdb_data
if not exist "data\processed" mkdir data\processed
if not exist "data\final_dataset" mkdir data\final_dataset
if not exist "outputs" mkdir outputs
if not exist "outputs\universal" mkdir outputs\universal
if not exist "outputs\universal\json" mkdir outputs\universal\json
if not exist "analysis" mkdir analysis
echo Directories created
echo.

echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Run the pipeline: python run_complete_pipeline.py --count 10
echo 2. Check results in: data/final_dataset/movies.csv
echo.
pause
