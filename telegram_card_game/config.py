# Конфигурация бота
import os
from dotenv import load_dotenv

load_dotenv()

# Токен бота (получите у @BotFather в Telegram)
BOT_TOKEN = os.getenv('BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE')

# Telegram API (для получения подарков)
TELEGRAM_API_ID = os.getenv('TELEGRAM_API_ID', '')
TELEGRAM_API_HASH = os.getenv('TELEGRAM_API_HASH', '')

# Настройки базы данных
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///game.db')

# Настройки игры
MAX_MANA = int(os.getenv('MAX_MANA', 10))
STARTING_HEALTH = int(os.getenv('STARTING_HEALTH', 30))
STARTING_MANA = int(os.getenv('STARTING_MANA', 1))

# Настройки карточек
CARD_TYPES = {
    'minion': 'Существо',
    'spell': 'Заклинание', 
    'weapon': 'Оружие'
}

RARITIES = {
    'common': 'Обычная',
    'rare': 'Редкая',
    'epic': 'Эпическая',
    'legendary': 'Легендарная'
}

# Настройки системы подарков
GIFT_TRANSFER_ENABLED = os.getenv('GIFT_TRANSFER_ENABLED', 'true').lower() == 'true'
GIFT_TRANSFER_FEE = float(os.getenv('GIFT_TRANSFER_FEE', '0.05'))

# Настройки логирования
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
