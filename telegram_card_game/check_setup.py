#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для проверки настроек бота
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Проверка версии Python"""
    print("🐍 Проверяем версию Python...")
    if sys.version_info < (3, 8):
        print(f"❌ Требуется Python 3.8+, у вас {sys.version}")
        return False
    print(f"✅ Python {sys.version.split()[0]}")
    return True

def check_dependencies():
    """Проверка зависимостей"""
    print("\n📦 Проверяем зависимости...")
    
    required_packages = [
        'telegram',
        'requests',
        'PIL',
        'dotenv'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Отсутствуют пакеты: {', '.join(missing_packages)}")
        print("📝 Установите их командой: pip install -r requirements.txt")
        return False
    
    return True

def check_env_file():
    """Проверка .env файла"""
    print("\n⚙️ Проверяем конфигурацию...")
    
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ Файл .env не найден!")
        print("📝 Создайте его на основе env_template.txt")
        return False
    
    print("✅ Файл .env найден")
    
    # Проверяем содержимое
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        bot_token = os.getenv('BOT_TOKEN')
        if not bot_token or bot_token == 'YOUR_BOT_TOKEN_HERE':
            print("❌ BOT_TOKEN не настроен!")
            return False
        
        print("✅ BOT_TOKEN настроен")
        
        # Проверяем опциональные настройки
        api_id = os.getenv('TELEGRAM_API_ID')
        api_hash = os.getenv('TELEGRAM_API_HASH')
        
        if api_id and api_hash:
            print("✅ Telegram API credentials настроены")
        else:
            print("⚠️ Telegram API credentials не настроены (опционально)")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка чтения .env: {e}")
        return False

def check_database():
    """Проверка базы данных"""
    print("\n🗄️ Проверяем базу данных...")
    
    try:
        from database.models import Database
        db = Database()
        print("✅ База данных инициализирована")
        return True
    except Exception as e:
        print(f"❌ Ошибка базы данных: {e}")
        return False

def check_bot_imports():
    """Проверка импортов бота"""
    print("\n🤖 Проверяем импорты бота...")
    
    try:
        from bot import main
        print("✅ Основные модули бота импортированы")
        return True
    except Exception as e:
        print(f"❌ Ошибка импорта бота: {e}")
        return False

def main():
    """Основная функция проверки"""
    print("🔍 ПРОВЕРКА НАСТРОЕК TELEGRAM CARD GAME BOT")
    print("=" * 60)
    
    checks = [
        check_python_version,
        check_dependencies,
        check_env_file,
        check_database,
        check_bot_imports
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        if check():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"📊 Результат: {passed}/{total} проверок пройдено")
    
    if passed == total:
        print("🎉 Все проверки пройдены! Бот готов к запуску.")
        print("🚀 Запустите бота командой: python start_bot.py")
        return True
    else:
        print("❌ Некоторые проверки не пройдены.")
        print("📖 См. LAUNCH_GUIDE.md для инструкций")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
