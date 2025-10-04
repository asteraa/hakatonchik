@echo off
echo Starting KeyKeeper Desktop Client...
echo.

REM Проверяем наличие Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    echo Please install Python 3.9+ and try again
    pause
    exit /b 1
)

REM Проверяем наличие виртуального окружения
if not exist "desktop-client\venv" (
    echo Creating virtual environment...
    cd desktop-client
    python -m venv venv
    cd ..
)

REM Активируем виртуальное окружение
echo Activating virtual environment...
call desktop-client\venv\Scripts\activate.bat

REM Устанавливаем зависимости
echo Installing dependencies...
cd desktop-client
pip install -r requirements.txt

REM Запускаем приложение
echo Starting KeyKeeper Desktop Client...
python main.py

pause

