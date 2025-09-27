# 🚀 Руководство по запуску бота

## 📋 Шаг 1: Установка зависимостей

```bash
# Установите Python 3.8+ если еще не установлен
python3 --version

# Установите зависимости
pip install -r requirements.txt
```

## 🤖 Шаг 2: Создание Telegram бота

### 2.1 Создание бота через BotFather

1. Откройте Telegram и найдите [@BotFather](https://t.me/BotFather)
2. Отправьте команду `/newbot`
3. Введите имя бота (например: "Card Game Bot")
4. Введите username бота (например: "card_game_bot")
5. Скопируйте полученный токен

### 2.2 Получение Telegram API credentials (опционально)

Для получения подарков из Telegram:

1. Перейдите на https://my.telegram.org
2. Войдите в свой аккаунт
3. Перейдите в "API development tools"
4. Создайте новое приложение
5. Скопируйте `api_id` и `api_hash`

## ⚙️ Шаг 3: Настройка конфигурации

### 3.1 Создание .env файла

```bash
# Скопируйте шаблон
cp env_template.txt .env

# Отредактируйте файл .env
nano .env
```

### 3.2 Заполнение .env файла

```env
# Обязательные настройки
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Опциональные настройки (для получения подарков)
TELEGRAM_API_ID=12345678
TELEGRAM_API_HASH=abcdef1234567890abcdef1234567890

# Настройки игры
MAX_MANA=10
STARTING_HEALTH=30
STARTING_MANA=1

# Настройки системы подарков
GIFT_TRANSFER_ENABLED=true
GIFT_TRANSFER_FEE=0.05

# Логирование
LOG_LEVEL=INFO
```

## 🚀 Шаг 4: Запуск бота

### 4.1 Быстрый запуск

```bash
# Используйте скрипт запуска
python start_bot.py
```

### 4.2 Ручной запуск

```bash
# Прямой запуск
python bot.py

# Или через run.py
python run.py
```

### 4.3 Запуск в фоне (Linux/Mac)

```bash
# Запуск в фоне
nohup python start_bot.py > bot.log 2>&1 &

# Проверка статуса
ps aux | grep python

# Остановка
pkill -f "python start_bot.py"
```

## 🧪 Шаг 5: Тестирование

### 5.1 Проверка работы бота

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Проверьте ответ бота

### 5.2 Тестирование функций

```bash
# Запуск тестов
python test_bot.py

# Демонстрация функций
python demo.py
```

## 📱 Шаг 6: Использование бота

### Основные команды

- `/start` - Начать игру и регистрация
- `/cards` - Посмотреть ваши карточки
- `/play` - Найти противника для игры
- `/game` - Управление текущей игрой
- `/market` - Торговая площадка
- `/profile` - Ваш профиль
- `/achievements` - Достижения
- `/help` - Справка

### Игровой процесс

1. **Получение карточек**: Бот автоматически сканирует ваши подарки
2. **Сборка колоды**: Выбирайте карточки для игры
3. **PvP сражения**: Сражайтесь с другими игроками
4. **Торговля**: Покупайте и продавайте карточки

## 🔧 Шаг 7: Устранение неполадок

### Частые проблемы

**"Bot token not found"**
```bash
# Проверьте .env файл
cat .env | grep BOT_TOKEN

# Убедитесь, что токен корректный
```

**"Database not found"**
```bash
# База данных создается автоматически при первом запуске
# Проверьте права доступа
ls -la game.db
```

**"Telegram API not initialized"**
```bash
# Проверьте API credentials
cat .env | grep TELEGRAM_API
```

### Логи

```bash
# Просмотр логов
tail -f bot.log

# Поиск ошибок
grep ERROR bot.log
```

### Перезапуск

```bash
# Остановка бота
pkill -f "python start_bot.py"

# Запуск заново
python start_bot.py
```

## 📊 Шаг 8: Мониторинг

### Проверка статуса

```bash
# Процессы бота
ps aux | grep python

# Использование памяти
top -p $(pgrep -f "python start_bot.py")

# Размер базы данных
ls -lh game.db
```

### Логирование

```bash
# Ротация логов
logrotate -f /etc/logrotate.d/bot

# Очистка старых логов
find . -name "*.log" -mtime +7 -delete
```

## 🚀 Шаг 9: Развертывание

### Локальный сервер

```bash
# Создание systemd сервиса
sudo nano /etc/systemd/system/card-game-bot.service

[Unit]
Description=Telegram Card Game Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/telegram_card_game
ExecStart=/usr/bin/python3 start_bot.py
Restart=always

[Install]
WantedBy=multi-user.target

# Запуск сервиса
sudo systemctl enable card-game-bot
sudo systemctl start card-game-bot
```

### Docker (опционально)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "start_bot.py"]
```

## ✅ Проверочный список

- [ ] Python 3.8+ установлен
- [ ] Зависимости установлены (`pip install -r requirements.txt`)
- [ ] Telegram бот создан через BotFather
- [ ] Токен бота получен
- [ ] Файл .env создан и настроен
- [ ] Бот запущен без ошибок
- [ ] Команда /start работает
- [ ] Логи записываются в bot.log

## 🆘 Поддержка

Если возникли проблемы:

1. Проверьте логи в `bot.log`
2. Убедитесь в корректности настроек в `.env`
3. Проверьте, что все зависимости установлены
4. Создайте Issue в репозитории

---

**Бот готов к использованию! 🎮✨**
