#!/usr/bin/env python3
"""
Демонстрационный скрипт для показа возможностей бота
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database.models import Database
from game_engine.card import CardGenerator
from game_engine.game import GameManager
from utils.image_generator import CardImageGenerator
from utils.visual_effects import VisualEffects
import io

def demo_card_generation():
    """Демонстрация генерации карточек"""
    print("🎴 Демонстрация генерации карточек")
    print("=" * 50)
    
    # Создаем тестовые подарки
    test_gifts = [
        {
            'gift_id': 'demo_gift_1',
            'name': 'Золотой дракон',
            'description': 'Редкий золотой дракон с магическими способностями',
            'image_url': 'https://example.com/dragon.jpg'
        },
        {
            'gift_id': 'demo_gift_2',
            'name': 'Огненный меч',
            'description': 'Пламенный меч воина',
            'image_url': 'https://example.com/sword.jpg'
        },
        {
            'gift_id': 'demo_gift_3',
            'name': 'Магический кристалл',
            'description': 'Кристалл с зачарованной энергией',
            'image_url': 'https://example.com/crystal.jpg'
        }
    ]
    
    print("Создаем карточки из подарков:")
    for gift in test_gifts:
        card = CardGenerator.create_card_from_gift(gift)
        print(f"  📦 {gift['name']} → 🎴 {card.name}")
        print(f"     Тип: {card.card_type} | Редкость: {card.rarity}")
        print(f"     💰{card.mana_cost} ⚔️{card.attack} ❤️{card.health}")
        if card.abilities:
            print(f"     Способности: {', '.join(card.abilities)}")
        print()

def demo_image_generation():
    """Демонстрация генерации изображений"""
    print("🖼️ Демонстрация генерации изображений")
    print("=" * 50)
    
    generator = CardImageGenerator()
    
    # Создаем тестовую карту
    test_card = {
        'id': 1,
        'name': 'Легендарный дракон',
        'card_type': 'minion',
        'rarity': 'legendary',
        'mana_cost': 8,
        'attack': 8,
        'health': 8,
        'description': 'Мощный дракон с огненным дыханием',
        'image_url': None
    }
    
    print("Создаем изображение карточки...")
    card_img = generator.generate_card_image(test_card)
    print(f"✅ Изображение создано: {card_img.size[0]}x{card_img.size[1]} пикселей")
    
    # Сохраняем изображение для демонстрации
    card_img.save('demo_card.png')
    print("💾 Изображение сохранено как 'demo_card.png'")
    
    # Создаем игровое поле
    print("\nСоздаем изображение игрового поля...")
    test_game_state = {
        'player1_health': 25,
        'player2_health': 30,
        'player1_mana': 6,
        'player2_mana': 5,
        'current_turn': 4,
        'current_player': 12345,
        'player1_field': [test_card],
        'player2_field': [],
        'player1_hand': [],
        'player2_hand': [],
        'status': 'active',
        'winner': None
    }
    
    field_img = generator.generate_game_field_image(test_game_state)
    print(f"✅ Игровое поле создано: {field_img.size[0]}x{field_img.size[1]} пикселей")
    
    # Сохраняем изображение поля
    field_img.save('demo_field.png')
    print("💾 Игровое поле сохранено как 'demo_field.png'")

def demo_game_mechanics():
    """Демонстрация игровой механики"""
    print("\n🎮 Демонстрация игровой механики")
    print("=" * 50)
    
    game_manager = GameManager()
    
    # Создаем игру
    print("Создаем игру между игроками 12345 и 67890...")
    game = game_manager.create_game(12345, 67890)
    print(f"✅ Игра #{game.session_id} создана")
    
    # Создаем тестовые колоды
    test_deck = [
        {
            'id': 1,
            'name': 'Огненный элементаль',
            'card_type': 'minion',
            'rarity': 'rare',
            'mana_cost': 3,
            'attack': 4,
            'health': 3,
            'description': 'Существо огня'
        },
        {
            'id': 2,
            'name': 'Молния',
            'card_type': 'spell',
            'rarity': 'common',
            'mana_cost': 2,
            'attack': 3,
            'health': 0,
            'description': 'Заклинание молнии'
        },
        {
            'id': 3,
            'name': 'Меч воина',
            'card_type': 'weapon',
            'rarity': 'epic',
            'mana_cost': 4,
            'attack': 5,
            'health': 0,
            'description': 'Оружие воина'
        }
    ]
    
    print("Начинаем игру...")
    game.start_game(test_deck, test_deck)
    print("✅ Игра начата")
    
    # Показываем начальное состояние
    state = game.get_game_state()
    print(f"\n📊 Начальное состояние:")
    print(f"   Игрок 1: ❤️{state['player1_health']} 💰{state['player1_mana']}")
    print(f"   Игрок 2: ❤️{state['player2_health']} 💰{state['player2_mana']}")
    print(f"   Ход: {state['current_turn']}, ходит: {state['current_player']}")
    
    # Играем карту
    if state['player1_hand']:
        card = state['player1_hand'][0]
        print(f"\n🎴 Игрок 1 играет карту: {card['name']}")
        result = game.play_card(12345, card)
        if result['success']:
            print(f"✅ {result['message']}")
        else:
            print(f"❌ {result['message']}")
    
    # Показываем состояние после хода
    state = game.get_game_state()
    print(f"\n📊 Состояние после хода:")
    print(f"   Игрок 1: ❤️{state['player1_health']} 💰{state['player1_mana']}")
    print(f"   Игрок 2: ❤️{state['player2_health']} 💰{state['player2_mana']}")
    print(f"   Существа на поле игрока 1: {len(state['player1_field'])}")
    print(f"   Существа на поле игрока 2: {len(state['player2_field'])}")

def demo_visual_effects():
    """Демонстрация визуальных эффектов"""
    print("\n✨ Демонстрация визуальных эффектов")
    print("=" * 50)
    
    effects = VisualEffects()
    
    print("Добавляем эффекты:")
    effects.add_damage_effect(100, 100, 5, "#FF0000")
    print("  ⚡ Эффект урона")
    
    effects.add_heal_effect(200, 200, 3)
    print("  💚 Эффект лечения")
    
    effects.add_card_play_effect(300, 300, "Огненный дракон")
    print("  🎴 Эффект игры карты")
    
    effects.add_explosion_effect(400, 400, 50)
    print("  💥 Эффект взрыва")
    
    effects.add_lightning_effect(100, 100, 500, 500)
    print("  ⚡ Эффект молнии")
    
    print(f"\n📊 Всего эффектов: {len(effects.effects)}")
    
    # Обновляем эффекты
    print("Обновляем эффекты...")
    for i in range(5):
        effects.update_effects()
        active_effects = len(effects.effects)
        print(f"  Кадр {i+1}: {active_effects} активных эффектов")
    
    print("✅ Демонстрация эффектов завершена")

def main():
    """Основная функция демонстрации"""
    print("🎮 ДЕМОНСТРАЦИЯ TELEGRAM CARD GAME BOT")
    print("=" * 60)
    print()
    
    try:
        # Демонстрация генерации карточек
        demo_card_generation()
        
        # Демонстрация генерации изображений
        demo_image_generation()
        
        # Демонстрация игровой механики
        demo_game_mechanics()
        
        # Демонстрация визуальных эффектов
        demo_visual_effects()
        
        print("\n🎉 ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА!")
        print("=" * 60)
        print("✅ Все основные функции бота работают корректно")
        print("📁 Созданы демонстрационные файлы:")
        print("   - demo_card.png (изображение карточки)")
        print("   - demo_field.png (игровое поле)")
        print("\n🚀 Бот готов к запуску!")
        print("   Используйте: python3 run.py")
        
    except Exception as e:
        print(f"\n❌ Ошибка во время демонстрации: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
