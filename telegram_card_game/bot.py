# Главный файл бота
import logging
from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from telegram import Update
from config import BOT_TOKEN
from handlers.commands import (
    start_command, cards_command, play_command, 
    market_command, profile_command, help_command, achievements_command
)
from handlers.visual_commands import (
    visual_cards_command, visual_game_command, 
    visual_play_command, visual_card_detail_command, visual_market_command
)
from handlers.callbacks import handle_callback

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def main():
    """Основная функция запуска бота"""
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("cards", visual_cards_command))  # Визуальная версия
    application.add_handler(CommandHandler("play", visual_play_command))    # Визуальная версия
    application.add_handler(CommandHandler("game", visual_game_command))    # Новая команда для игры
    application.add_handler(CommandHandler("market", visual_market_command)) # Визуальная версия
    application.add_handler(CommandHandler("profile", profile_command))
    application.add_handler(CommandHandler("achievements", achievements_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Добавляем обработчик callback-запросов
    application.add_handler(CallbackQueryHandler(handle_callback))
    
    # Запускаем бота
    print("🤖 Бот запускается...")
    print("📝 Не забудьте установить BOT_TOKEN в config.py!")
    print("🎮 Для остановки нажмите Ctrl+C")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
