#!/bin/bash

echo "🚀 Запуск системы KeyKeeper..."
echo ""

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен. Пожалуйста, установите Docker и попробуйте снова."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен. Пожалуйста, установите Docker Compose и попробуйте снова."
    exit 1
fi

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
docker-compose down

# Запуск сервисов
echo "🐳 Запуск сервисов..."
docker-compose up -d

# Ожидание запуска сервисов
echo "⏳ Ожидание запуска сервисов..."
sleep 15

# Инициализация OpenBao
echo "🔐 Инициализация OpenBao..."
./scripts/init-openbao.sh

# Проверка статуса сервисов
echo ""
echo "📊 Статус сервисов:"
echo "  • OpenBao: http://localhost:8200"
echo "  • Backend API: http://localhost:8000"
echo "  • PostgreSQL: localhost:5432"
echo "  • Keycloak: http://localhost:8080"
echo ""

# Запуск веб-портала
echo "🌐 Запуск веб-портала..."
cd web-portal
if [ ! -d "node_modules" ]; then
    echo "📦 Установка зависимостей веб-портала..."
    npm install
fi

echo "🚀 Запуск веб-портала на http://localhost:3000"
npm start &
WEB_PORTAL_PID=$!

cd ..

# Запуск десктопного клиента
echo "🖥️ Запуск десктопного клиента..."
cd desktop-client
if [ ! -d "venv" ]; then
    echo "📦 Создание виртуального окружения..."
    python3 -m venv venv
fi

echo "📦 Установка зависимостей десктопного клиента..."
source venv/bin/activate
pip install -r requirements.txt

echo "🚀 Запуск десктопного клиента..."
python main.py &
DESKTOP_CLIENT_PID=$!

cd ..

echo ""
echo "✅ Система KeyKeeper запущена!"
echo ""
echo "🌐 Веб-портал: http://localhost:3000"
echo "🖥️ Десктопное приложение: Запущено"
echo ""
echo "👤 Тестовые пользователи:"
echo "  • user1 / password123"
echo "  • manager1 / password123"
echo "  • admin / password123"
echo ""
echo "📋 Демонстрационные секреты:"
echo "  • production-db"
echo "  • api-keys"
echo "  • external-services"
echo ""
echo "Для остановки системы нажмите Ctrl+C"

# Обработка сигнала завершения
trap 'echo ""; echo "🛑 Остановка системы..."; kill $WEB_PORTAL_PID $DESKTOP_CLIENT_PID 2>/dev/null; docker-compose down; echo "✅ Система остановлена"; exit 0' INT

# Ожидание
wait

