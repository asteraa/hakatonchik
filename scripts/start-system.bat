@echo off
echo 🚀 Запуск системы KeyKeeper...
echo.

REM Проверка наличия Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker не установлен. Пожалуйста, установите Docker и попробуйте снова.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose не установлен. Пожалуйста, установите Docker Compose и попробуйте снова.
    pause
    exit /b 1
)

REM Остановка существующих контейнеров
echo 🛑 Остановка существующих контейнеров...
docker-compose down

REM Запуск сервисов
echo 🐳 Запуск сервисов...
docker-compose up -d

REM Ожидание запуска сервисов
echo ⏳ Ожидание запуска сервисов...
timeout /t 15 /nobreak >nul

REM Инициализация OpenBao
echo 🔐 Инициализация OpenBao...
call scripts\init-openbao.bat

REM Проверка статуса сервисов
echo.
echo 📊 Статус сервисов:
echo   • OpenBao: http://localhost:8200
echo   • Backend API: http://localhost:8000
echo   • PostgreSQL: localhost:5432
echo   • Keycloak: http://localhost:8080
echo.

REM Запуск веб-портала
echo 🌐 Запуск веб-портала...
cd web-portal
if not exist "node_modules" (
    echo 📦 Установка зависимостей веб-портала...
    npm install
)

echo 🚀 Запуск веб-портала на http://localhost:3000
start "KeyKeeper Web Portal" cmd /k "npm start"

cd ..

REM Запуск десктопного клиента
echo 🖥️ Запуск десктопного клиента...
cd desktop-client
if not exist "venv" (
    echo 📦 Создание виртуального окружения...
    python -m venv venv
)

echo 📦 Установка зависимостей десктопного клиента...
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo 🚀 Запуск десктопного клиента...
start "KeyKeeper Desktop Client" cmd /k "python main.py"

cd ..

echo.
echo ✅ Система KeyKeeper запущена!
echo.
echo 🌐 Веб-портал: http://localhost:3000
echo 🖥️ Десктопное приложение: Запущено
echo.
echo 👤 Тестовые пользователи:
echo   • user1 / password123
echo   • manager1 / password123
echo   • admin / password123
echo.
echo 📋 Демонстрационные секреты:
echo   • production-db
echo   • api-keys
echo   • external-services
echo.
echo Для остановки системы используйте docker-compose down
pause

