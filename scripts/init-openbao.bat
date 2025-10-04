@echo off
echo 🔐 Инициализация OpenBao для KeyKeeper...

REM Ожидание запуска OpenBao
echo ⏳ Ожидание запуска OpenBao...
timeout /t 10 /nobreak >nul

REM Проверка доступности OpenBao
echo 🔍 Проверка доступности OpenBao...
for /L %%i in (1,1,30) do (
    curl -s http://localhost:8200/v1/sys/health >nul 2>&1
    if !errorlevel! equ 0 (
        echo ✅ OpenBao доступен
        goto :init_secrets
    )
    echo ⏳ Попытка %%i/30...
    timeout /t 2 /nobreak >nul
)

:init_secrets
echo 📝 Создание демонстрационных секретов...

REM Секрет для Production DB
curl -X POST ^
  -H "X-Vault-Token: dev-token-123" ^
  -H "Content-Type: application/json" ^
  -d "{\"data\": {\"host\": \"prod-db.company.com\", \"port\": \"5432\", \"database\": \"production\", \"username\": \"prod_user\", \"password\": \"super_secret_password_123\", \"ssl_mode\": \"require\"}}" ^
  http://localhost:8200/v1/secret/data/production-db

REM Секрет для API ключей
curl -X POST ^
  -H "X-Vault-Token: dev-token-123" ^
  -H "Content-Type: application/json" ^
  -d "{\"data\": {\"api_key\": \"sk-1234567890abcdef\", \"secret_key\": \"secret_9876543210fedcba\", \"endpoint\": \"https://api.company.com/v1\"}}" ^
  http://localhost:8200/v1/secret/data/api-keys

REM Секрет для внешних сервисов
curl -X POST ^
  -H "X-Vault-Token: dev-token-123" ^
  -H "Content-Type: application/json" ^
  -d "{\"data\": {\"smtp_host\": \"smtp.company.com\", \"smtp_user\": \"noreply@company.com\", \"smtp_password\": \"email_password_456\", \"smtp_port\": \"587\"}}" ^
  http://localhost:8200/v1/secret/data/external-services

echo ✅ Демонстрационные секреты созданы!
echo.
echo 📋 Созданные секреты:
echo   • production-db - Данные для подключения к Production БД
echo   • api-keys - API ключи для внешних сервисов
echo   • external-services - Настройки внешних сервисов
echo.
echo 🚀 OpenBao готов к работе!
pause

