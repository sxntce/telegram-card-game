#!/bin/bash

# Telegram Card Game Bot - Быстрый запуск
# Использование: ./quick_start.sh

echo "🎮 Telegram Card Game Bot - Быстрый запуск"
echo "=========================================="

# Проверяем Python
echo "🐍 Проверяем Python..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден! Установите Python 3.8+"
    exit 1
fi

# Проверяем версию Python
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
if [[ $(echo "$python_version < 3.8" | bc -l) -eq 1 ]]; then
    echo "❌ Требуется Python 3.8+, у вас $python_version"
    exit 1
fi
echo "✅ Python $python_version"

# Устанавливаем зависимости
echo "📦 Устанавливаем зависимости..."
pip3 install -r requirements.txt

# Проверяем .env файл
echo "⚙️ Проверяем конфигурацию..."
if [ ! -f ".env" ]; then
    echo "📝 Создаем .env файл..."
    cp env_template.txt .env
    echo "❌ Файл .env создан из шаблона"
    echo "📝 Отредактируйте .env файл и установите BOT_TOKEN"
    echo "📖 См. LAUNCH_GUIDE.md для инструкций"
    exit 1
fi

# Проверяем BOT_TOKEN
if grep -q "YOUR_BOT_TOKEN_HERE" .env; then
    echo "❌ BOT_TOKEN не настроен!"
    echo "📝 Отредактируйте .env файл и установите токен бота"
    echo "📖 См. LAUNCH_GUIDE.md для инструкций"
    exit 1
fi

echo "✅ Конфигурация готова"

# Запускаем проверку
echo "🔍 Запускаем проверку настроек..."
python3 check_setup.py

if [ $? -eq 0 ]; then
    echo ""
    echo "🚀 Запускаем бота..."
    python3 start_bot.py
else
    echo "❌ Проверка не пройдена"
    echo "📖 См. LAUNCH_GUIDE.md для устранения проблем"
    exit 1
fi
