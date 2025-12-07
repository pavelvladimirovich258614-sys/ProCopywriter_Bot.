# Инструкция по переносу ProCopywriter AI Bot на Linux сервер

## 1. ФАЙЛЫ ДЛЯ ЗАГРУЗКИ ЧЕРЕЗ FileZilla

### ✅ ОБЯЗАТЕЛЬНО загружать:

**Корневая директория:**
```
bot.py
config.py
database.py
requirements.txt
start.sh              ← Новый файл для Linux!
procopywriter.service ← Файл для автозапуска
.env                  ← НЕ ЗАБУДЬТЕ! Ваши токены
```

**Папки (со всем содержимым):**
```
handlers/
keyboards/
services/
utils/
```

**Документация (опционально):**
```
README.md
QUICK_START.md
DEPLOY.md
PROJECT_INFO.md
LICENSE
CHECKLIST.md
EXAMPLES.md
START_HERE.txt
```

---

## 2. ЧТО НЕ НУЖНО ЗАГРУЖАТЬ

### ❌ СТРОГО НЕ КОПИРОВАТЬ:

```
venv/              ← Виртуальное окружение Windows - НЕ загружать!
__pycache__/       ← Кэш Python - создастся автоматически
.git/              ← Git репозиторий - не нужен на сервере
.gitignore         ← Git файл - не нужен
bot_data.db        ← База данных - начнем с чистого листа
start.bat          ← Windows файл - не работает на Linux
.claude/           ← Служебная папка IDE
*.log              ← Лог-файлы - создадутся заново
```

---

## 3. ПОДГОТОВКА К ПЕРЕНОСУ

### Проверка requirements.txt
✅ Актуальные зависимости:
```
aiogram>=3.15.0
aiosqlite>=0.20.0
openai>=1.58.0
python-dotenv>=1.0.0
```

### Проверка .env файла
Убедитесь, что `.env` содержит:
```env
BOT_TOKEN=ваш_токен_бота
POLZA_API_KEY=ваш_ключ_polza
ADMIN_ID=ваш_telegram_id
```

---

## 4. ДЕЙСТВИЯ НА LINUX СЕРВЕРЕ

### Шаг 1: Установка Python и зависимостей
```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Python 3 и pip
sudo apt install python3 python3-pip python3-venv -y

# Проверка версии
python3 --version  # Должно быть 3.8+
```

### Шаг 2: Создание директории проекта
```bash
# Создайте папку для бота
mkdir -p ~/Kopirayter_bot
cd ~/Kopirayter_bot
```

### Шаг 3: Загрузка файлов через FileZilla
1. Подключитесь к серверу через SFTP
2. Перейдите в `~/Kopirayter_bot`
3. Перетащите все файлы из списка "ОБЯЗАТЕЛЬНО загружать"

### Шаг 4: Установка прав на выполнение
```bash
cd ~/Kopirayter_bot
chmod +x start.sh
```

### Шаг 5: Первый запуск
```bash
./start.sh
```

**Что произойдет:**
- Автоматически создастся виртуальное окружение `venv/`
- Установятся все зависимости из `requirements.txt`
- Создастся база данных `bot_data.db`
- Бот запустится

Для остановки: `Ctrl + C`

---

## 5. АВТОЗАПУСК ЧЕРЕЗ SYSTEMD (опционально)

### Шаг 1: Отредактируйте procopywriter.service
Откройте файл на сервере:
```bash
nano procopywriter.service
```

Замените:
- `USER` → ваш логин Linux (узнать: `whoami`)
- `/path/to/Kopirayter_bot` → полный путь (узнать: `pwd`)

Пример:
```ini
User=ubuntu
WorkingDirectory=/home/ubuntu/Kopirayter_bot
Environment="PATH=/home/ubuntu/Kopirayter_bot/venv/bin"
ExecStart=/home/ubuntu/Kopirayter_bot/venv/bin/python3 /home/ubuntu/Kopirayter_bot/bot.py
```

### Шаг 2: Установите сервис
```bash
sudo cp procopywriter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable procopywriter
sudo systemctl start procopywriter
```

### Шаг 3: Проверка
```bash
# Статус бота
sudo systemctl status procopywriter

# Логи в реальном времени
sudo journalctl -u procopywriter -f

# Перезапуск
sudo systemctl restart procopywriter

# Остановка
sudo systemctl stop procopywriter
```

---

## 6. ПРОВЕРКА РАБОТЫ

После запуска проверьте:
1. **База данных создана:** `ls -lh bot_data.db`
2. **Логи без ошибок:** в консоли должно быть `[OK] Bot @username started successfully!`
3. **Telegram:** отправьте `/start` боту

---

## 7. СТРУКТУРА ФАЙЛОВ НА СЕРВЕРЕ

После переноса структура должна выглядеть так:

```
~/Kopirayter_bot/
├── bot.py
├── config.py
├── database.py
├── requirements.txt
├── start.sh                    ← Исполняемый
├── procopywriter.service
├── .env                        ← С вашими токенами
├── bot_data.db                 ← Создастся автоматически
├── handlers/
│   ├── __init__.py
│   ├── admin.py
│   ├── basic.py
│   ├── copywriting.py
│   └── models.py
├── keyboards/
│   ├── __init__.py
│   └── main_kb.py
├── services/
│   ├── __init__.py
│   └── polza_service.py
├── utils/
│   ├── __init__.py
│   └── middleware.py
└── venv/                       ← Создастся автоматически
    └── ...
```

---

## 8. ПРОВЕРКА ПОРТОВ И FIREWALL

Telegram бот не требует открытых портов (использует polling).
Но если у вас включен firewall, убедитесь, что разрешен исходящий трафик:

```bash
# Проверка firewall (Ubuntu/Debian)
sudo ufw status

# Если нужно разрешить исходящий HTTPS
sudo ufw allow out 443/tcp
```

---

## 9. ЧАСТЫЕ ПРОБЛЕМЫ

### Ошибка: "Permission denied" при запуске start.sh
```bash
chmod +x start.sh
```

### Ошибка: "python3: command not found"
```bash
sudo apt install python3 python3-pip -y
```

### Ошибка: "No module named 'venv'"
```bash
sudo apt install python3-venv -y
```

### Бот не отвечает
1. Проверьте токен в `.env`
2. Проверьте логи: `sudo journalctl -u procopywriter -n 50`
3. Проверьте интернет: `ping api.telegram.org`

---

## 10. БЕЗОПАСНОСТЬ

**ВАЖНО:**
- Никогда не публикуйте `.env` файл
- Установите права на `.env`: `chmod 600 .env`
- Используйте отдельного пользователя (не root) для запуска бота

```bash
# Установка правильных прав
chmod 600 .env
chmod 644 *.py
chmod 755 start.sh
```

---

## ГОТОВО! 🚀

Ваш бот теперь работает на Linux сервере и будет автоматически запускаться при перезагрузке системы.

**Полезные команды:**
```bash
# Перезапуск бота
sudo systemctl restart procopywriter

# Просмотр логов
sudo journalctl -u procopywriter -f

# Остановка бота
sudo systemctl stop procopywriter

# Обновление кода (после изменений)
cd ~/Kopirayter_bot
sudo systemctl stop procopywriter
# Загрузите новые файлы через FileZilla
sudo systemctl start procopywriter
```
