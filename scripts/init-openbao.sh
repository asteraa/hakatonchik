#!/bin/bash

echo "🔐 Инициализация OpenBao для KeyKeeper..."

# Ожидание запуска OpenBao
echo "⏳ Ожидание запуска OpenBao..."
sleep 10

# Проверка доступности OpenBao
echo "🔍 Проверка доступности OpenBao..."
for i in {1..30}; do
    if curl -s http://localhost:8200/v1/sys/health > /dev/null 2>&1; then
        echo "✅ OpenBao доступен"
        break
    fi
    echo "⏳ Попытка $i/30..."
    sleep 2
done

# Инициализация секретов для демонстрации
echo "📝 Создание демонстрационных секретов..."

# Секрет для Production DB
curl -X POST \
  -H "X-Vault-Token: dev-token-123" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "host": "prod-db.company.com",
      "port": "5432",
      "database": "production",
      "username": "prod_user",
      "password": "super_secret_password_123",
      "ssl_mode": "require"
    }
  }' \
  http://localhost:8200/v1/secret/data/production-db

# Секрет для API ключей
curl -X POST \
  -H "X-Vault-Token: dev-token-123" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "api_key": "sk-1234567890abcdef",
      "secret_key": "secret_9876543210fedcba",
      "endpoint": "https://api.company.com/v1"
    }
  }' \
  http://localhost:8200/v1/secret/data/api-keys

# Секрет для внешних сервисов
curl -X POST \
  -H "X-Vault-Token: dev-token-123" \
  -H "Content-Type: application/json" \
  -d '{
    "data": {
      "smtp_host": "smtp.company.com",
      "smtp_user": "noreply@company.com",
      "smtp_password": "email_password_456",
      "smtp_port": "587"
    }
  }' \
  http://localhost:8200/v1/secret/data/external-services

echo "✅ Демонстрационные секреты созданы!"
echo ""
echo "📋 Созданные секреты:"
echo "  • production-db - Данные для подключения к Production БД"
echo "  • api-keys - API ключи для внешних сервисов"
echo "  • external-services - Настройки внешних сервисов"
echo ""
echo "🚀 OpenBao готов к работе!"

