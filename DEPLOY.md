# Инструкция по деплою ProCopywriter AI

## Способ 1: Локальный запуск (Windows)

### Установка

1. Установите Python 3.11 или выше с [python.org](https://www.python.org/downloads/)

2. Откройте командную строку в папке проекта

3. Создайте виртуальное окружение:
```bash
python -m venv venv
```

4. Активируйте виртуальное окружение:
```bash
venv\Scripts\activate
```

5. Установите зависимости:
```bash
pip install -r requirements.txt
```

6. Настройте `.env` файл с вашими данными

7. Запустите бота:
```bash
python bot.py
```

**Или просто дважды кликните на `start.bat`**

### Автозапуск при загрузке Windows

1. Нажмите `Win + R`
2. Введите `shell:startup`
3. Создайте ярлык на `start.bat` в открывшейся папке

---

## Способ 2: Деплой на VPS (Linux)

### Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python 3.11
sudo apt install python3.11 python3.11-venv python3-pip -y

# Клонирование проекта
git clone <your-repo-url>
cd Kopirayter_bot
```

### Установка зависимостей

```bash
# Создание виртуального окружения
python3.11 -m venv venv

# Активация
source venv/bin/activate

# Установка пакетов
pip install -r requirements.txt
```

### Настройка .env

```bash
nano .env
```

Добавьте ваши данные и сохраните (Ctrl+O, Enter, Ctrl+X)

### Запуск через systemd (автозапуск)

Создайте service файл:

```bash
sudo nano /etc/systemd/system/procopywriter.service
```

Вставьте:

```ini
[Unit]
Description=ProCopywriter AI Telegram Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/Kopirayter_bot
Environment="PATH=/path/to/Kopirayter_bot/venv/bin"
ExecStart=/path/to/Kopirayter_bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Замените:**
- `your_username` на ваше имя пользователя Linux
- `/path/to/Kopirayter_bot` на полный путь к проекту

Активация сервиса:

```bash
sudo systemctl daemon-reload
sudo systemctl enable procopywriter
sudo systemctl start procopywriter
```

Проверка статуса:

```bash
sudo systemctl status procopywriter
```

Логи:

```bash
sudo journalctl -u procopywriter -f
```

---

## Способ 3: Docker (Рекомендуется)

### Создание Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
```

### Создание docker-compose.yml

```yaml
version: '3.8'

services:
  bot:
    build: .
    container_name: procopywriter_bot
    restart: unless-stopped
    env_file:
      - .env
    volumes:
      - ./bot_data.db:/app/bot_data.db
```

### Запуск

```bash
# Сборка и запуск
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка
docker-compose down

# Перезапуск
docker-compose restart
```

---

## Способ 4: Heroku

### Подготовка

Создайте `Procfile`:

```
worker: python bot.py
```

Создайте `runtime.txt`:

```
python-3.11.7
```

### Деплой

```bash
# Установка Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Логин
heroku login

# Создание приложения
heroku create your-bot-name

# Установка переменных окружения
heroku config:set BOT_TOKEN="your_token"
heroku config:set POLZA_API_KEY="your_key"
heroku config:set ADMIN_ID="your_id"

# Деплой
git push heroku main

# Проверка логов
heroku logs --tail
```

---

## Способ 5: Railway / Render

### Railway

1. Зайдите на [railway.app](https://railway.app)
2. Создайте новый проект из GitHub репозитория
3. Добавьте переменные окружения в настройках
4. Railway автоматически определит Python проект и запустит

### Render

1. Зайдите на [render.com](https://render.com)
2. Создайте новый "Background Worker"
3. Подключите GitHub репозиторий
4. Укажите команду запуска: `python bot.py`
5. Добавьте переменные окружения
6. Деплой

---

## Мониторинг и обслуживание

### Логи

**Linux systemd:**
```bash
sudo journalctl -u procopywriter -f
```

**Docker:**
```bash
docker-compose logs -f
```

### Обновление

```bash
# Остановка бота
sudo systemctl stop procopywriter  # или docker-compose down

# Обновление кода
git pull

# Обновление зависимостей
source venv/bin/activate
pip install -r requirements.txt --upgrade

# Запуск
sudo systemctl start procopywriter  # или docker-compose up -d
```

### Бэкап базы данных

```bash
# Создание бэкапа
cp bot_data.db bot_data.db.backup-$(date +%Y%m%d)

# Автоматический бэкап через cron (каждый день в 3:00)
crontab -e

# Добавьте:
0 3 * * * cp /path/to/bot_data.db /path/to/backups/bot_data.db.backup-$(date +\%Y\%m\%d)
```

---

## Troubleshooting

### Бот не отвечает
1. Проверьте логи
2. Убедитесь, что процесс запущен
3. Проверьте интернет-соединение
4. Проверьте корректность BOT_TOKEN

### Ошибки API
1. Проверьте POLZA_API_KEY
2. Проверьте баланс на polza.ai
3. Проверьте доступность API (может быть временный сбой)

### База данных
Если база повреждена:
```bash
# Удалите старую базу
rm bot_data.db

# Перезапустите бота (создастся новая база)
python bot.py
```

---

## Безопасность

1. **Никогда не коммитьте .env в git!**
2. Используйте сильные токены
3. Регулярно обновляйте зависимости:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt --upgrade
   ```
4. Мониторьте логи на подозрительную активность
5. Делайте регулярные бэкапы базы данных

---

## Производительность

Для высоких нагрузок:

1. Используйте PostgreSQL вместо SQLite
2. Настройте Redis для кэширования
3. Увеличьте количество воркеров
4. Используйте load balancer для нескольких инстансов

---

Готово! Ваш бот готов к продакшену.
