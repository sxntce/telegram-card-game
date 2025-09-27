#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Скрипт для запуска телеграм бота карточной игры
"""

import sys
import os

# Добавляем текущую директорию в путь
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from bot import main

if __name__ == '__main__':
    print("🎮 Запуск карточной игры...")
    print("=" * 50)
    main()
