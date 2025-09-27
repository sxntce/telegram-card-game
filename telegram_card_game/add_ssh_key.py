#!/usr/bin/env python3
"""
Скрипт для добавления SSH ключа в GitHub
"""

import webbrowser
import subprocess
import os

def add_ssh_key_to_github():
    """Добавление SSH ключа в GitHub"""
    
    print("🔑 Настройка SSH ключа для GitHub")
    print("=" * 40)
    
    # Получаем публичный ключ
    try:
        with open(os.path.expanduser("~/.ssh/id_ed25519.pub"), "r") as f:
            public_key = f.read().strip()
    except FileNotFoundError:
        print("❌ SSH ключ не найден. Создайте его сначала.")
        return False
    
    print("📋 Ваш публичный SSH ключ:")
    print(f"   {public_key}")
    print()
    
    print("📝 Инструкции для добавления ключа в GitHub:")
    print("1. Откройте https://github.com/settings/keys")
    print("2. Нажмите 'New SSH key'")
    print("3. Заполните форму:")
    print("   - Title: sxntce-macbook (или любое другое название)")
    print("   - Key: скопируйте ключ выше")
    print("4. Нажмите 'Add SSH key'")
    print()
    
    # Открываем страницу настроек SSH ключей
    webbrowser.open("https://github.com/settings/keys")
    
    print("⏳ После добавления ключа нажмите Enter для продолжения...")
    input()
    
    # Тестируем подключение
    print("🔍 Тестирование SSH подключения к GitHub...")
    result = subprocess.run(
        ["ssh", "-T", "git@github.com"],
        capture_output=True,
        text=True,
        timeout=10
    )
    
    if result.returncode == 0 or "successfully authenticated" in result.stderr:
        print("✅ SSH подключение к GitHub работает!")
        return True
    else:
        print("❌ SSH подключение не работает. Проверьте настройки.")
        print(f"   Ошибка: {result.stderr}")
        return False

def update_remote_to_ssh():
    """Обновление удаленного репозитория на SSH"""
    
    print("🔄 Обновление удаленного репозитория на SSH...")
    
    # Меняем URL на SSH
    subprocess.run([
        "git", "remote", "set-url", "origin", 
        "git@github.com:sxntce/telegram-card-game.git"
    ])
    
    print("✅ Удаленный репозиторий обновлен на SSH")
    
    # Проверяем настройки
    result = subprocess.run(["git", "remote", "-v"], capture_output=True, text=True)
    print("📋 Текущие настройки удаленного репозитория:")
    print(result.stdout)

def push_to_github():
    """Загрузка кода на GitHub"""
    
    print("🚀 Загрузка кода на GitHub...")
    
    try:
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
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        return False

if __name__ == "__main__":
    print("🎮 Telegram Card Game - SSH Setup")
    print("=" * 40)
    
    # Добавляем SSH ключ
    if add_ssh_key_to_github():
        # Обновляем удаленный репозиторий
        update_remote_to_ssh()
        
        # Загружаем код
        if push_to_github():
            print("\n🎉 Готово! Ваш проект успешно загружен на GitHub!")
            print("🌐 URL: https://github.com/sxntce/telegram-card-game")
        else:
            print("\n❌ Не удалось загрузить код. Попробуйте вручную:")
            print("   git push -u origin main")
    else:
        print("\n❌ Не удалось настроить SSH. Попробуйте HTTPS:")
        print("   git push -u origin main")
