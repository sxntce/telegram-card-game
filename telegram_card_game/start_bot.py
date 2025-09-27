#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для запуска Telegram Card Game Bot
"""

import sys
import os
import logging
from pathlib import Path

# Добавляем текущую директорию в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def check_requirements():
    """Проверка необходимых файлов и настроек"""
    print("🔍 Проверяем требования...")
    
    # Проверяем наличие .env файла
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ Файл .env не найден!")
        print("📝 Создайте файл .env на основе env_template.txt")
        print("   cp env_template.txt .env")
        print("   # Затем отредактируйте .env файл")
        return False
    
    # Проверяем наличие токена бота
    try:
        from config import BOT_TOKEN
        if BOT_TOKEN == 'YOUR_BOT_TOKEN_HERE' or not BOT_TOKEN:
            print("❌ BOT_TOKEN не настроен!")
            print("📝 Установите токен бота в файле .env")
            return False
    except ImportError as e:
        print(f"❌ Ошибка импорта config: {e}")
        return False
    
    print("✅ Все требования выполнены!")
    return True

def setup_logging():
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('bot.log')
        ]
    )

def main():
    """Основная функция запуска"""
    print("🎮 Telegram Card Game Bot")
    print("=" * 50)
    
    # Проверяем требования
    if not check_requirements():
        print("\n❌ Не удалось запустить бота")
        print("📖 См. QUICKSTART.md для инструкций")
        return False
    
    # Настраиваем логирование
    setup_logging()
    
    try:
        # Запускаем health server для Railway
        from health_server import start_health_server
        start_health_server()
        print("✅ Health server запущен")
        
        # Импортируем и запускаем бота
        from bot import main as bot_main
        print("\n🚀 Запускаем бота...")
        bot_main()
        
    except KeyboardInterrupt:
        print("\n⏹️ Бот остановлен пользователем")
        return True
        
    except Exception as e:
        print(f"\n❌ Ошибка запуска бота: {e}")
        print("📖 Проверьте логи в файле bot.log")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
