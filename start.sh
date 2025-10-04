#!/bin/bash

echo "Starting KeyKeeper Desktop Client..."
echo

# Проверяем наличие Python
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed or not in PATH"
    echo "Please install Python 3.9+ and try again"
    exit 1
fi

# Проверяем наличие виртуального окружения
if [ ! -d "desktop-client/venv" ]; then
    echo "Creating virtual environment..."
    cd desktop-client
    python3 -m venv venv
    cd ..
fi

# Активируем виртуальное окружение
echo "Activating virtual environment..."
source desktop-client/venv/bin/activate

# Устанавливаем зависимости
echo "Installing dependencies..."
cd desktop-client
pip install -r requirements.txt

# Запускаем приложение
echo "Starting KeyKeeper Desktop Client..."
python main.py

