# 🚀 Настройка Telegram Card Game Bot

## 📋 Предварительные требования

- Python 3.8+
- Telegram Bot Token
- Telegram API credentials (для получения подарков)
- Ethereum wallet (для NFT функциональности)

## 🔧 Установка

### 1. Клонирование и установка зависимостей

```bash
git clone <repository-url>
cd telegram_card_game
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```env
# Telegram Bot
BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_API_ID=your_telegram_api_id
TELEGRAM_API_HASH=your_telegram_api_hash

# Database
DATABASE_URL=sqlite:///game.db

# NFT Configuration
NFT_CONTRACT_ADDRESS=0x...
NFT_NETWORK=ethereum
NFT_PRIVATE_KEY=your_private_key_here

# Game Settings
MAX_MANA=10
STARTING_HEALTH=30
STARTING_MANA=1
```

### 3. Получение Telegram API credentials

1. Перейдите на https://my.telegram.org
2. Войдите в свой аккаунт
3. Перейдите в "API development tools"
4. Создайте новое приложение
5. Скопируйте `api_id` и `api_hash`

### 4. Создание Telegram бота

1. Напишите [@BotFather](https://t.me/BotFather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям для создания бота
4. Скопируйте полученный токен

### 5. Настройка NFT (опционально)

Для включения NFT функциональности:

1. Создайте Ethereum кошелек
2. Получите приватный ключ
3. Разверните ERC-721 контракт
4. Укажите адрес контракта в `.env`

## 🎮 Запуск

### Разработка

```bash
python run.py
```

### Тестирование

```bash
python test_bot.py
```

### Демонстрация

```bash
python demo.py
```

## 📱 Использование

### Команды бота

- `/start` - Начать игру и регистрация
- `/cards` - Посмотреть ваши карточки
- `/play` - Найти противника для игры
- `/game` - Управление текущей игрой
- `/market` - Торговая площадка
- `/profile` - Ваш профиль
- `/achievements` - Достижения
- `/help` - Справка

### Игровой процесс

1. **Получение карточек**: Бот автоматически сканирует ваши Telegram подарки и создает из них карточки
2. **Сборка колоды**: Выбирайте карточки для своей игровой колоды
3. **PvP сражения**: Сражайтесь с другими игроками в реальном времени
4. **Торговля**: Покупайте и продавайте карточки на торговой площадке
5. **NFT**: Превращайте редкие карточки в NFT токены

## 🔧 Разработка

### Структура проекта

```
telegram_card_game/
├── bot.py                 # Главный файл бота
├── config.py             # Конфигурация
├── requirements.txt      # Зависимости
├── database/
│   └── models.py         # Модели базы данных
├── game_engine/
│   ├── card.py          # Система карточек
│   └── game.py          # Игровая механика
├── handlers/
│   ├── commands.py      # Обработчики команд
│   ├── callbacks.py     # Обработчики callback-запросов
│   └── visual_commands.py # Визуальные команды
├── utils/
│   ├── image_generator.py    # Генератор изображений
│   ├── visual_effects.py     # Визуальные эффекты
│   ├── telegram_integration.py # Интеграция с Telegram
│   └── nft_integration.py    # NFT интеграция
└── assets/              # Ресурсы
```

### Добавление новых функций

1. Создайте обработчик в `handlers/`
2. Добавьте команду в `bot.py`
3. Обновите базу данных при необходимости
4. Добавьте тесты

### Тестирование

```bash
# Запуск всех тестов
python test_bot.py

# Запуск демонстрации
python demo.py

# Проверка линтера
python -m flake8 .
```

## 🚨 Устранение неполадок

### Частые проблемы

1. **Ошибка "Bot token not found"**
   - Проверьте, что `BOT_TOKEN` установлен в `.env`
   - Убедитесь, что токен действителен

2. **Ошибка "Telegram API not initialized"**
   - Проверьте `TELEGRAM_API_ID` и `TELEGRAM_API_HASH`
   - Убедитесь, что учетные данные корректны

3. **Ошибка "Database not found"**
   - Запустите бота один раз для создания базы данных
   - Проверьте права доступа к файлу базы данных

4. **Ошибка "NFT contract not found"**
   - Проверьте `NFT_CONTRACT_ADDRESS`
   - Убедитесь, что контракт развернут в указанной сети

### Логи

Логи сохраняются в файл `bot.log`. Для отладки включите verbose режим:

```bash
python run.py --verbose
```

## 📞 Поддержка

Если у вас возникли проблемы:

1. Проверьте логи в `bot.log`
2. Убедитесь, что все зависимости установлены
3. Проверьте настройки в `.env`
4. Создайте Issue в репозитории

## 🔒 Безопасность

- Никогда не делитесь приватными ключами
- Используйте тестовые сети для разработки
- Регулярно обновляйте зависимости
- Следите за логами на предмет подозрительной активности

---

**Удачной разработки! 🎮✨**
