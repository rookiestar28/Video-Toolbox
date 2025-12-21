@echo off
setlocal
cd /d "%~dp0"

chcp 65001 >nul

echo ==========================================
echo        FFMPEG Automation Launcher
echo        AIGC Engineering Toolkit v1.7
echo ==========================================
echo.
echo Select Language / 選擇語言:
echo 1. Traditional Chinese (繁體中文)
echo 2. English
echo.

set /p lang_choice="Enter choice (1/2): "
if "%lang_choice%"=="1" (
    set LANG_ARG=tc
) else (
    set LANG_ARG=en
)

echo.
echo [System] Checking environment...

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [Error] Python is not found in PATH!
    echo Please install Python 3.10+ and add it to PATH.
    pause
    exit /b
)

if not exist "main.py" (
    echo [Error] main.py not found in the current directory!
    pause
    exit /b
)

if not exist "venv" (
    echo [System] Creating virtual environment...
    python -m venv venv
    if not exist "venv\Scripts\activate.bat" (
        echo [Error] Failed to create virtual environment!
        pause
        exit /b
    )
)

echo [System] Activating virtual environment...
call venv\Scripts\activate.bat

echo [System] Checking dependencies...

python -m pip install --upgrade pip >nul 2>nul

python -c "import tqdm; import imageio_ffmpeg" >nul 2>nul
if %errorlevel% neq 0 (
    echo [System] Installing dependencies...
    if exist "requirements.txt" (
        pip install -r requirements.txt
    ) else (
        echo [Info] requirements.txt not found. Installing defaults directly...
        pip install tqdm imageio-ffmpeg
    )
) else (
    echo [System] Dependencies are ready.
)

echo.
echo [System] Starting Application...
echo ------------------------------------------
python main.py %LANG_ARG%

echo.
if %errorlevel% neq 0 (
    echo [ERROR] Application exited with error code: %errorlevel%
) else (
    echo [System] Application exited normally.
)
pause