#!/usr/bin/env python3
"""
Скрипт для создания репозитория на GitHub через API
"""

import requests
import json
import os
import webbrowser
from urllib.parse import quote

def create_github_repo():
    """Создание репозитория на GitHub"""
    
    print("🚀 Создание репозитория на GitHub")
    print("=" * 50)
    
    # Данные репозитория
    repo_data = {
        "name": "telegram-card-game",
        "description": "🎮 Full-featured visual card game for Telegram with real gift integration",
        "homepage": "",
        "private": False,
        "has_issues": True,
        "has_projects": True,
        "has_wiki": True,
        "has_downloads": True,
        "auto_init": False  # Не создаем README, так как он уже есть
    }
    
    print("📋 Данные репозитория:")
    print(f"   Название: {repo_data['name']}")
    print(f"   Описание: {repo_data['description']}")
    print(f"   Публичный: {not repo_data['private']}")
    print()
    
    # Проверяем, есть ли токен доступа
    token = os.getenv('GITHUB_TOKEN')
    if not token:
        print("⚠️  GitHub токен не найден в переменных окружения")
        print("📝 Для автоматического создания репозитория:")
        print("   1. Перейдите на https://github.com/settings/tokens")
        print("   2. Создайте новый токен с правами 'repo'")
        print("   3. Установите переменную окружения:")
        print("      export GITHUB_TOKEN=your_token_here")
        print()
        print("🔄 Или создайте репозиторий вручную через веб-интерфейс")
        return create_repo_manually()
    
    # Создаем репозиторий через API
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    url = "https://api.github.com/user/repos"
    
    try:
        print("🔄 Создание репозитория через GitHub API...")
        response = requests.post(url, headers=headers, json=repo_data)
        
        if response.status_code == 201:
            repo_info = response.json()
            print("✅ Репозиторий успешно создан!")
            print(f"   URL: {repo_info['html_url']}")
            print(f"   SSH: {repo_info['ssh_url']}")
            print(f"   HTTPS: {repo_info['clone_url']}")
            
            # Открываем репозиторий в браузере
            webbrowser.open(repo_info['html_url'])
            
            return repo_info['clone_url']
        else:
            print(f"❌ Ошибка создания репозитория: {response.status_code}")
            print(f"   Ответ: {response.text}")
            return create_repo_manually()
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return create_repo_manually()

def create_repo_manually():
    """Инструкции для ручного создания репозитория"""
    
    print("📝 Создание репозитория вручную:")
    print()
    print("1. Откройте https://github.com/new")
    print("2. Заполните форму:")
    print("   - Repository name: telegram-card-game")
    print("   - Description: 🎮 Full-featured visual card game for Telegram with real gift integration")
    print("   - Visibility: Public")
    print("   - НЕ добавляйте README, .gitignore, лицензию (они уже есть)")
    print("3. Нажмите 'Create repository'")
    print()
    
    # Открываем страницу создания репозитория
    webbrowser.open("https://github.com/new")
    
    return "https://github.com/sxntce/telegram-card-game.git"

def setup_remote_and_push():
    """Настройка удаленного репозитория и загрузка"""
    
    print("🔗 Настройка удаленного репозитория...")
    
    # URL репозитория
    repo_url = "https://github.com/sxntce/telegram-card-game.git"
    
    # Команды для выполнения
    commands = [
        f"git remote add origin {repo_url}",
        "git branch -M main",
        "git push -u origin main"
    ]
    
    print("📋 Выполните следующие команды:")
    print()
    for i, cmd in enumerate(commands, 1):
        print(f"{i}. {cmd}")
    
    print()
    print("🚀 Или выполните все команды одной строкой:")
    print(" && ".join(commands))
    
    return commands

if __name__ == "__main__":
    print("🎮 Telegram Card Game - GitHub Setup")
    print("=" * 50)
    
    # Создаем репозиторий
    repo_url = create_github_repo()
    
    print()
    print("🔗 Настройка Git и загрузка:")
    print("=" * 30)
    
    # Настраиваем удаленный репозиторий
    commands = setup_remote_and_push()
    
    print()
    print("✅ Готово! После выполнения команд ваш проект будет на GitHub")
    print(f"🌐 URL: https://github.com/sxntce/telegram-card-game")
