#!/usr/bin/env python3
"""
Тестовый скрипт для проверки функциональности бота
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models import Database
from game_engine.card import CardGenerator
from game_engine.game import GameManager
from utils.image_generator import CardImageGenerator
from utils.visual_effects import VisualEffects

def test_database():
    """Тестируем базу данных"""
    print("🗄️ Тестируем базу данных...")
    
    db = Database()
    
    # Добавляем тестового пользователя
    db.add_user(12345, "test_user", "Test", "User")
    print("✅ Пользователь добавлен")
    
    # Проверяем пользователя
    user = db.get_user(12345)
    if user:
        print(f"✅ Пользователь найден: {user['first_name']} {user['last_name']}")
    else:
        print("❌ Пользователь не найден")
        return False
    
    return True

def test_card_generation():
    """Тестируем генерацию карточек"""
    print("\n🎴 Тестируем генерацию карточек...")
    
    # Создаем тестовые подарки
    test_gifts = [
        {
            'gift_id': 'test_gift_1',
            'name': 'Золотой дракон',
            'description': 'Редкий золотой дракон с магическими способностями',
            'image_url': 'https://example.com/dragon.jpg'
        },
        {
            'gift_id': 'test_gift_2',
            'name': 'Огненный меч',
            'description': 'Пламенный меч воина',
            'image_url': 'https://example.com/sword.jpg'
        }
    ]
    
    cards = []
    for gift in test_gifts:
        card = CardGenerator.create_card_from_gift(gift)
        cards.append(card)
        print(f"✅ Карта создана: {card.name} ({card.rarity}, {card.card_type})")
    
    return cards

def test_image_generation():
    """Тестируем генерацию изображений"""
    print("\n🖼️ Тестируем генерацию изображений...")
    
    try:
        generator = CardImageGenerator()
        
        # Создаем тестовую карту
        test_card = {
            'id': 1,
            'name': 'Тестовая карта',
            'card_type': 'minion',
            'rarity': 'rare',
            'mana_cost': 3,
            'attack': 4,
            'health': 5,
            'description': 'Тестовая карта для проверки генерации изображения'
        }
        
        # Генерируем изображение
        card_img = generator.generate_card_image(test_card)
        print(f"✅ Изображение карты создано: {card_img.size}")
        
        # Тестируем игровое поле
        test_game_state = {
            'player1_health': 30,
            'player2_health': 25,
            'player1_mana': 5,
            'player2_mana': 4,
            'current_turn': 3,
            'current_player': 12345,
            'player1_field': [test_card],
            'player2_field': [],
            'player1_hand': [],
            'player2_hand': [],
            'status': 'active',
            'winner': None
        }
        
        field_img = generator.generate_game_field_image(test_game_state)
        print(f"✅ Изображение игрового поля создано: {field_img.size}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка генерации изображений: {e}")
        return False

def test_game_mechanics():
    """Тестируем игровую механику"""
    print("\n🎮 Тестируем игровую механику...")
    
    try:
        game_manager = GameManager()
        
        # Создаем игру
        game = game_manager.create_game(12345, 67890)
        print(f"✅ Игра создана: #{game.session_id}")
        
        # Создаем тестовые колоды
        test_deck = [
            {
                'id': 1,
                'name': 'Тестовое существо',
                'card_type': 'minion',
                'rarity': 'common',
                'mana_cost': 2,
                'attack': 3,
                'health': 2,
                'description': 'Простое существо'
            },
            {
                'id': 2,
                'name': 'Тестовое заклинание',
                'card_type': 'spell',
                'rarity': 'rare',
                'mana_cost': 1,
                'attack': 2,
                'health': 0,
                'description': 'Простое заклинание'
            }
        ]
        
        # Начинаем игру
        game.start_game(test_deck, test_deck)
        print("✅ Игра начата")
        
        # Проверяем состояние
        state = game.get_game_state()
        print(f"✅ Состояние игры: ход {state['current_turn']}, игрок {state['current_player']}")
        
        # Тестируем игру карты
        if state['player1_hand']:
            card = state['player1_hand'][0]
            result = game.play_card(12345, card)
            if result['success']:
                print(f"✅ Карта сыграна: {card['name']}")
            else:
                print(f"❌ Ошибка игры карты: {result['message']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка игровой механики: {e}")
        return False

def test_visual_effects():
    """Тестируем визуальные эффекты"""
    print("\n✨ Тестируем визуальные эффекты...")
    
    try:
        effects = VisualEffects()
        
        # Добавляем эффекты
        effects.add_damage_effect(100, 100, 5)
        effects.add_heal_effect(200, 200, 3)
        effects.add_card_play_effect(300, 300, "Тестовая карта")
        
        print("✅ Эффекты добавлены")
        
        # Обновляем эффекты
        effects.update_effects()
        print("✅ Эффекты обновлены")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка визуальных эффектов: {e}")
        return False

def test_achievements():
    """Тестируем систему достижений"""
    print("\n🏆 Тестируем систему достижений...")
    
    try:
        from achievements import AchievementSystem
        
        achievement_system = AchievementSystem()
        achievement_system.init_achievements_table()
        
        # Тестируем проверку достижений
        new_achievements = achievement_system.check_achievements(12345)
        print(f"✅ Проверка достижений: найдено {len(new_achievements)} новых")
        
        # Тестируем получение достижений пользователя
        user_achievements = achievement_system.get_user_achievements(12345)
        print(f"✅ Получение достижений пользователя: {len(user_achievements)} достижений")
        
        # Тестируем обновление статистики
        achievement_system.update_user_stats(12345, 'games_played', 1)
        print("✅ Обновление статистики пользователя")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка системы достижений: {e}")
        return False

def main():
    """Основная функция тестирования"""
    print("🧪 Запуск тестов бота...\n")
    
    tests = [
        test_database,
        test_card_generation,
        test_image_generation,
        test_game_mechanics,
        test_visual_effects,
        test_achievements
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Критическая ошибка в тесте: {e}")
    
    print(f"\n📊 Результаты тестирования: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print("🎉 Все тесты пройдены успешно!")
        return True
    else:
        print("⚠️ Некоторые тесты не пройдены")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
