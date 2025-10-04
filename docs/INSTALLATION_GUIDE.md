# Инструкция по установке KeyKeeper

## 🚀 Быстрая установка

### Автоматическая установка (рекомендуется)

1. **Скачайте архив проекта** или клонируйте репозиторий:
```bash
git clone <repository-url>
cd keykeeper
```

2. **Запустите автоматическую установку:**
```bash
# Windows
scripts\start-system.bat

# Linux/Mac
scripts/start-system.sh
```

Скрипт автоматически:
- Проверит наличие всех зависимостей
- Запустит Docker контейнеры
- Инициализирует OpenBao
- Установит зависимости для веб-портала
- Запустит все компоненты системы

## 📋 Ручная установка

### Предварительные требования

#### Обязательные компоненты:
- **Docker 20.10+** - [Скачать Docker](https://www.docker.com/get-started)
- **Docker Compose 2.0+** - входит в состав Docker Desktop
- **Python 3.9+** - [Скачать Python](https://www.python.org/downloads/)
- **Node.js 16+** - [Скачать Node.js](https://nodejs.org/)
- **Git** - [Скачать Git](https://git-scm.com/)

#### Проверка установки:
```bash
# Проверка Docker
docker --version
docker-compose --version

# Проверка Python
python --version  # или python3 --version

# Проверка Node.js
node --version
npm --version

# Проверка Git
git --version
```

### Шаг 1: Подготовка проекта

1. **Клонирование репозитория:**
```bash
git clone <repository-url>
cd keykeeper
```

2. **Проверка структуры проекта:**
```bash
ls -la
# Должны быть видны папки: backend, desktop-client, web-portal, scripts, docs
```

### Шаг 2: Запуск сервисов

1. **Запуск Docker контейнеров:**
```bash
docker-compose up -d
```

2. **Проверка статуса сервисов:**
```bash
docker-compose ps
```

3. **Просмотр логов (опционально):**
```bash
docker-compose logs -f
```

### Шаг 3: Инициализация OpenBao

1. **Ожидание запуска OpenBao (30 секунд):**
```bash
sleep 30
```

2. **Инициализация секретов:**
```bash
# Linux/Mac
./scripts/init-openbao.sh

# Windows
scripts\init-openbao.bat
```

### Шаг 4: Настройка веб-портала

1. **Переход в папку веб-портала:**
```bash
cd web-portal
```

2. **Установка зависимостей:**
```bash
npm install
```

3. **Запуск веб-портала:**
```bash
npm start
```

4. **Проверка доступности:**
   - Откройте браузер и перейдите на http://localhost:3000

### Шаг 5: Настройка десктопного клиента

1. **Переход в папку клиента:**
```bash
cd ../desktop-client
```

2. **Создание виртуального окружения:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Установка зависимостей:**
```bash
pip install -r requirements.txt
```

4. **Запуск клиента:**
```bash
python main.py
```

## 🔧 Конфигурация

### Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
# Database
DATABASE_URL=postgresql://keykeeper:keykeeper123@localhost:5432/keykeeper

# OpenBao
OPENBAO_URL=http://localhost:8200
OPENBAO_TOKEN=dev-token-123

# JWT
JWT_SECRET=your-super-secret-jwt-key-change-in-production
JWT_EXPIRE_MINUTES=30

# Email (опционально)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Redis
REDIS_URL=redis://localhost:6379
```

### Настройка портов

По умолчанию используются следующие порты:
- **OpenBao:** 8200
- **Backend API:** 8000
- **PostgreSQL:** 5432
- **Redis:** 6379
- **Web Portal:** 3000
- **Keycloak:** 8080

Для изменения портов отредактируйте файл `docker-compose.yml`.

## 🧪 Тестирование установки

### Проверка сервисов

1. **OpenBao:**
```bash
curl http://localhost:8200/v1/sys/health
```

2. **Backend API:**
```bash
curl http://localhost:8000/health
```

3. **Web Portal:**
   - Откройте http://localhost:3000 в браузере

4. **PostgreSQL:**
```bash
docker exec -it keykeeper-postgres psql -U keykeeper -d keykeeper -c "SELECT version();"
```

### Тестовые пользователи

После успешной установки доступны следующие тестовые пользователи:

| Пользователь | Пароль | Роль | Описание |
|-------------|--------|------|----------|
| `user1` | `password123` | user | Обычный пользователь |
| `manager1` | `password123` | manager | Менеджер |
| `security1` | `password123` | security | Сотрудник ИБ |
| `admin` | `password123` | admin | Администратор |

### Демонстрационные секреты

Созданы следующие тестовые секреты:
- **production-db** - Данные для подключения к Production БД
- **api-keys** - API ключи для внешних сервисов
- **external-services** - Настройки внешних сервисов

## 🐛 Устранение неполадок

### Проблемы с Docker

1. **Docker не запускается:**
   - Убедитесь, что Docker Desktop запущен
   - Проверьте, что виртуализация включена в BIOS

2. **Порты заняты:**
   - Остановите другие сервисы, использующие порты 3000, 8000, 8200
   - Или измените порты в `docker-compose.yml`

3. **Недостаточно памяти:**
   - Увеличьте лимит памяти для Docker Desktop
   - Закройте другие приложения

### Проблемы с Python

1. **Ошибка импорта модулей:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

2. **Проблемы с виртуальным окружением:**
```bash
# Удалите старое окружение
rm -rf venv  # Linux/Mac
rmdir /s venv  # Windows

# Создайте новое
python -m venv venv
```

### Проблемы с Node.js

1. **Ошибки при установке зависимостей:**
```bash
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

2. **Проблемы с портом 3000:**
   - Измените порт в `package.json` или остановите другие сервисы

### Проблемы с OpenBao

1. **OpenBao не отвечает:**
```bash
# Проверьте статус контейнера
docker-compose ps openbao

# Перезапустите контейнер
docker-compose restart openbao
```

2. **Ошибки инициализации:**
```bash
# Проверьте логи
docker-compose logs openbao

# Перезапустите инициализацию
./scripts/init-openbao.sh
```

## 📞 Получение помощи

### Логи и диагностика

1. **Просмотр логов всех сервисов:**
```bash
docker-compose logs
```

2. **Логи конкретного сервиса:**
```bash
docker-compose logs backend
docker-compose logs openbao
docker-compose logs postgres
```

3. **Статус контейнеров:**
```bash
docker-compose ps
```

### Полезные команды

1. **Полная перезагрузка системы:**
```bash
docker-compose down
docker-compose up -d
./scripts/init-openbao.sh
```

2. **Очистка данных (ОСТОРОЖНО!):**
```bash
docker-compose down -v
docker system prune -a
```

3. **Обновление образов:**
```bash
docker-compose pull
docker-compose up -d
```

## ✅ Проверочный список

После установки убедитесь, что:

- [ ] Docker контейнеры запущены (`docker-compose ps`)
- [ ] OpenBao доступен (http://localhost:8200)
- [ ] Backend API отвечает (http://localhost:8000/health)
- [ ] Веб-портал открывается (http://localhost:3000)
- [ ] Десктопный клиент запускается
- [ ] Можно войти с тестовыми пользователями
- [ ] Созданы демонстрационные секреты
- [ ] Система уведомлений работает

Если все пункты выполнены, система KeyKeeper готова к использованию! 🎉

