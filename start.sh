#!/bin/bash

cd "$(dirname "$0")" || exit

echo "=========================================="
echo "      FFMPEG Automation Launcher"
echo "      (macOS / Linux Support) v1.7"
echo "=========================================="
echo ""
echo "Please select language / 請選擇語言:"
echo "1. Traditional Chinese (繁體中文)"
echo "2. English"
echo ""

read -p "Enter choice (1/2): " lang_choice

if [ "$lang_choice" = "1" ]; then
    LANG_ARG="tc"
else
    LANG_ARG="en"
fi

echo ""
echo "[System] Checking environment..."

if ! command -v python3 &> /dev/null; then
    echo "[Error] Python 3 could not be found."
    echo "Please install Python 3 and try again."
    exit 1
fi

if [ ! -f "main.py" ]; then
    echo "[Error] main.py not found in the current directory!"
    echo "Please ensure you have main.py in the same folder."
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "[System] Creating virtual environment..."
    python3 -m venv venv
    if [ ! -d "venv" ]; then
        echo "[Error] Failed to create venv."
        exit 1
    fi
fi

echo "[System] Activating virtual environment..."
source venv/bin/activate

echo "[System] Checking dependencies..."

if python -c "import tqdm; import imageio_ffmpeg" &> /dev/null; then
    echo "[System] Dependencies are ready."
else
    echo "[System] Installing dependencies..."
    
    pip install --upgrade pip
    
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
    else
        echo "[Info] requirements.txt not found. Installing defaults directly..."
        pip install tqdm imageio-ffmpeg
    fi
fi

echo ""
echo "[System] Starting Application..."
echo "------------------------------------------"

python main.py $LANG_ARG

exit_code=$?

echo ""
if [ $exit_code -ne 0 ]; then
    echo "[ERROR] Application exited with error code: $exit_code"
else
    echo "[System] Application exited normally."
fi

echo "Press any key to exit..."
read -n 1 -s