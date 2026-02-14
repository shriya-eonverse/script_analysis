#!/bin/bash

# Setup script for Script Analysis AI on Linux/Mac

echo "============================================================"
echo "Script Analysis AI - Setup"
echo "============================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.7+ using:"
    echo "  - Ubuntu/Debian: sudo apt-get install python3"
    echo "  - Mac: brew install python3"
    exit 1
fi

echo "[1/4] Python version:"
python3 --version
echo ""

# Check if Chrome/Chromium is installed
echo "[2/4] Checking for Chrome/Chromium browser..."
if command -v google-chrome &> /dev/null; then
    echo "Found: Google Chrome"
elif command -v chromium &> /dev/null; then
    echo "Found: Chromium"
elif command -v chromium-browser &> /dev/null; then
    echo "Found: Chromium Browser"
else
    echo "WARNING: Chrome/Chromium browser not found"
    echo "Please install Chrome:"
    echo "  - Ubuntu/Debian: sudo apt-get install google-chrome-stable"
    echo "  - Mac: brew install --cask google-chrome"
fi
echo ""

# Install Python dependencies
echo "[3/4] Installing Python dependencies..."
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi
echo "Dependencies installed successfully"
echo ""

# Create required directories
echo "[4/4] Creating required directories..."
mkdir -p data/scripts data/imdb_data data/processed data/final_dataset
mkdir -p outputs/universal/json outputs/universal/reports
mkdir -p analysis
echo "Directories created"
echo ""

echo "============================================================"
echo "Setup Complete!"
echo "============================================================"
echo ""
echo "Next steps:"
echo "1. Run the pipeline: python3 run_complete_pipeline.py --count 10"
echo "2. Check results in: data/final_dataset/movies.csv"
echo ""
