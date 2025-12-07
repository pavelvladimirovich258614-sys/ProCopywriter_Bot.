@echo off
chcp 65001 >nul
echo ========================================
echo ProCopywriter AI Bot - Starting...
echo ========================================
echo.

REM Check if virtual environment exists
if not exist venv\ (
    echo.
    echo [FIRST RUN] Virtual environment not found.
    echo Creating virtual environment...
    echo.
    python -m venv venv
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to create virtual environment!
        echo Make sure Python is installed correctly.
        echo.
        pause
        exit /b 1
    )
    echo.
    echo [OK] Virtual environment created
    echo.

    REM Activate virtual environment
    call venv\Scripts\activate.bat

    echo Installing dependencies...
    echo.
    pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ERROR: Failed to install dependencies!
        echo Check internet connection and requirements.txt file.
        echo.
        pause
        exit /b 1
    )
    echo.
    echo [OK] All dependencies installed
    echo.
) else (
    REM Virtual environment already exists
    call venv\Scripts\activate.bat
    echo [OK] Virtual environment activated
    echo.
)

REM Check if .env file exists
if not exist .env (
    echo.
    echo ERROR: .env file not found!
    echo Please create .env file with your credentials.
    echo.
    echo Example:
    echo BOT_TOKEN=your_bot_token
    echo POLZA_API_KEY=your_api_key
    echo ADMIN_ID=your_telegram_id
    echo.
    pause
    exit /b 1
)

REM Start the bot
echo ========================================
echo Starting bot...
echo ========================================
echo.
python bot.py

REM Pause at the end to see logs or errors
echo.
echo ========================================
echo Bot stopped.
echo ========================================
pause
