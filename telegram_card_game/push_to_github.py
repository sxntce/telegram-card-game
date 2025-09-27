#!/usr/bin/env python3
"""
Скрипт для загрузки проекта на GitHub с токеном доступа
"""

import subprocess
import os
import webbrowser

def push_with_token():
    """Загрузка с использованием токена доступа"""
    
    print("🚀 Загрузка проекта на GitHub")
    print("=" * 40)
    
    # Проверяем, есть ли токен
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("⚠️  GitHub токен не найден")
        print("📝 Для загрузки с токеном:")
        print("   1. Перейдите на https://github.com/settings/tokens")
        print("   2. Создайте новый токен с правами 'repo'")
        print("   3. Установите переменную окружения:")
        print("      export GITHUB_TOKEN=your_token_here")
        print()
        
        # Открываем страницу токенов
        webbrowser.open("https://github.com/settings/tokens")
        
        print("⏳ После создания токена выполните:")
        print("   export GITHUB_TOKEN=your_token_here")
        print("   python3 push_to_github.py")
        return False
    
    # Обновляем URL с токеном
    repo_url = f"https://{token}@github.com/sxntce/telegram-card-game.git"
    
    try:
        # Обновляем удаленный репозиторий
        subprocess.run([
            "git", "remote", "set-url", "origin", repo_url
        ], check=True)
        
        print("✅ Удаленный репозиторий обновлен с токеном")
        
        # Загружаем код
        print("🔄 Загрузка кода на GitHub...")
        result = subprocess.run([
            "git", "push", "-u", "origin", "main"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Код успешно загружен на GitHub!")
            print("🌐 Ваш репозиторий: https://github.com/sxntce/telegram-card-game")
            return True
        else:
            print("❌ Ошибка загрузки:")
            print(result.stderr)
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Ошибка: {e}")
        return False

def push_manually():
    """Инструкции для ручной загрузки"""
    
    print("📝 Ручная загрузка на GitHub:")
    print()
    print("1. Убедитесь, что репозиторий создан на GitHub:")
    print("   https://github.com/sxntce/telegram-card-game")
    print()
    print("2. Выполните команды:")
    print("   git push -u origin main")
    print()
    print("3. Если нужна авторизация, используйте:")
    print("   - Username: sxntce")
    print("   - Password: ваш GitHub токен (не пароль!)")
    print()
    print("4. Для создания токена:")
    print("   https://github.com/settings/tokens")

def check_repo_exists():
    """Проверка существования репозитория"""
    
    print("🔍 Проверка репозитория на GitHub...")
    
    # Открываем репозиторий в браузере
    repo_url = "https://github.com/sxntce/telegram-card-game"
    webbrowser.open(repo_url)
    
    print(f"🌐 Открыт репозиторий: {repo_url}")
    print("📝 Если репозиторий не существует, создайте его:")
    print("   1. Нажмите 'Create repository'")
    print("   2. Название: telegram-card-game")
    print("   3. Описание: 🎮 Full-featured visual card game for Telegram")
    print("   4. Публичный репозиторий")
    print("   5. НЕ добавляйте README, .gitignore, лицензию")

if __name__ == "__main__":
    print("🎮 Telegram Card Game - GitHub Upload")
    print("=" * 50)
    
    # Проверяем репозиторий
    check_repo_exists()
    
    print()
    print("⏳ Нажмите Enter после создания репозитория...")
    try:
        input()
    except EOFError:
        pass
    
    # Пытаемся загрузить
    if not push_with_token():
        print()
        push_manually()
