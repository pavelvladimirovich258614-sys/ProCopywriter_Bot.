#!/bin/bash

# ProCopywriter AI Bot - Linux Start Script
# Автоматический запуск с созданием venv при необходимости

echo "========================================"
echo "ProCopywriter AI Bot - Starting..."
echo "========================================"
echo ""

# Проверяем наличие виртуального окружения
if [ ! -d "venv" ]; then
    echo ""
    echo "[FIRST RUN] Virtual environment not found."
    echo "Creating virtual environment..."
    echo ""
    python3 -m venv venv

    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to create virtual environment!"
        echo "Make sure python3-venv is installed:"
        echo "  sudo apt install python3-venv"
        echo ""
        exit 1
    fi

    echo ""
    echo "[OK] Virtual environment created"
    echo ""

    # Активируем виртуальное окружение
    source venv/bin/activate

    echo "Installing dependencies..."
    echo ""
    pip install --upgrade pip
    pip install -r requirements.txt

    if [ $? -ne 0 ]; then
        echo ""
        echo "ERROR: Failed to install dependencies!"
        echo "Check internet connection and requirements.txt file."
        echo ""
        exit 1
    fi

    echo ""
    echo "[OK] All dependencies installed"
    echo ""
else
    # Виртуальное окружение уже существует
    source venv/bin/activate
    echo "[OK] Virtual environment activated"
    echo ""
fi

# Проверяем наличие .env файла
if [ ! -f ".env" ]; then
    echo ""
    echo "ERROR: .env file not found!"
    echo "Please create .env file with your credentials."
    echo ""
    echo "Example:"
    echo "BOT_TOKEN=your_bot_token"
    echo "POLZA_API_KEY=your_api_key"
    echo "ADMIN_ID=your_telegram_id"
    echo ""
    exit 1
fi

# Запускаем бота
echo "========================================"
echo "Starting bot..."
echo "========================================"
echo ""
python3 bot.py

# При завершении
echo ""
echo "========================================"
echo "Bot stopped."
echo "========================================"
