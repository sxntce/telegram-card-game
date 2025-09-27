#!/usr/bin/env python3
"""
Демонстрация визуализации Telegram бота
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.image_generator import CardImageGenerator
from utils.visual_effects import VisualEffects
from game_engine.card import CardGenerator
from PIL import Image, ImageDraw, ImageFont
import io

def create_card_showcase():
    """Создаем галерею карточек разных типов и редкостей"""
    print("🎴 Создаем галерею карточек...")
    
    generator = CardImageGenerator()
    
    # Создаем карточки разных типов и редкостей
    showcase_cards = [
        {
            'id': 1,
            'name': 'Золотой дракон',
            'card_type': 'minion',
            'rarity': 'legendary',
            'mana_cost': 8,
            'attack': 8,
            'health': 8,
            'description': 'Мощный дракон с огненным дыханием и магическими способностями',
            'image_url': None
        },
        {
            'id': 2,
            'name': 'Огненная молния',
            'card_type': 'spell',
            'rarity': 'epic',
            'mana_cost': 4,
            'attack': 6,
            'health': 0,
            'description': 'Заклинание, наносящее урон по области',
            'image_url': None
        },
        {
            'id': 3,
            'name': 'Меч воина',
            'card_type': 'weapon',
            'rarity': 'rare',
            'mana_cost': 3,
            'attack': 5,
            'health': 0,
            'description': 'Острое оружие для ближнего боя',
            'image_url': None
        },
        {
            'id': 4,
            'name': 'Гоблин-разведчик',
            'card_type': 'minion',
            'rarity': 'common',
            'mana_cost': 1,
            'attack': 2,
            'health': 1,
            'description': 'Быстрое существо для ранней игры',
            'image_url': None
        },
        {
            'id': 5,
            'name': 'Магический щит',
            'card_type': 'spell',
            'rarity': 'common',
            'mana_cost': 2,
            'attack': 0,
            'health': 0,
            'description': 'Защищает от урона на один ход',
            'image_url': None
        },
        {
            'id': 6,
            'name': 'Легендарный артефакт',
            'card_type': 'weapon',
            'rarity': 'legendary',
            'mana_cost': 10,
            'attack': 12,
            'health': 0,
            'description': 'Древний артефакт невероятной силы',
            'image_url': None
        }
    ]
    
    # Создаем изображения карточек
    card_images = []
    for i, card in enumerate(showcase_cards):
        print(f"  Создаем карточку: {card['name']} ({card['rarity']})")
        card_img = generator.generate_card_image(card)
        card_images.append(card_img)
        
        # Сохраняем отдельно
        filename = f"showcase_card_{i+1}_{card['rarity']}.png"
        card_img.save(filename)
        print(f"    💾 Сохранено как {filename}")
    
    return card_images

def create_game_scenarios():
    """Создаем различные игровые сценарии"""
    print("\n🎮 Создаем игровые сценарии...")
    
    generator = CardImageGenerator()
    
    # Сценарий 1: Начало игры
    print("  Сценарий 1: Начало игры")
    early_game_state = {
        'player1_health': 30,
        'player2_health': 30,
        'player1_mana': 2,
        'player2_mana': 2,
        'current_turn': 2,
        'current_player': 12345,
        'player1_field': [],
        'player2_field': [],
        'player1_hand': [],
        'player2_hand': [],
        'status': 'active',
        'winner': None
    }
    
    field_img = generator.generate_game_field_image(early_game_state)
    field_img.save("scenario_early_game.png")
    print("    💾 Сохранено как scenario_early_game.png")
    
    # Сценарий 2: Середина игры
    print("  Сценарий 2: Середина игры")
    mid_game_state = {
        'player1_health': 25,
        'player2_health': 18,
        'player1_mana': 5,
        'player2_mana': 4,
        'current_turn': 5,
        'current_player': 67890,
        'player1_field': [
            {'name': 'Гоблин-разведчик', 'attack': 2, 'health': 1},
            {'name': 'Огненный элементаль', 'attack': 4, 'health': 3}
        ],
        'player2_field': [
            {'name': 'Магический кристалл', 'attack': 3, 'health': 2}
        ],
        'player1_hand': [],
        'player2_hand': [],
        'status': 'active',
        'winner': None
    }
    
    field_img = generator.generate_game_field_image(mid_game_state)
    field_img.save("scenario_mid_game.png")
    print("    💾 Сохранено как scenario_mid_game.png")
    
    # Сценарий 3: Конец игры
    print("  Сценарий 3: Конец игры")
    end_game_state = {
        'player1_health': 5,
        'player2_health': 2,
        'player1_mana': 8,
        'player2_mana': 7,
        'current_turn': 8,
        'current_player': 12345,
        'player1_field': [
            {'name': 'Золотой дракон', 'attack': 8, 'health': 8},
            {'name': 'Огненный элементаль', 'attack': 4, 'health': 3}
        ],
        'player2_field': [
            {'name': 'Магический кристалл', 'attack': 3, 'health': 2}
        ],
        'player1_hand': [],
        'player2_hand': [],
        'status': 'active',
        'winner': None
    }
    
    field_img = generator.generate_game_field_image(end_game_state)
    field_img.save("scenario_end_game.png")
    print("    💾 Сохранено как scenario_end_game.png")

def create_effects_showcase():
    """Создаем демонстрацию визуальных эффектов"""
    print("\n✨ Создаем демонстрацию эффектов...")
    
    generator = CardImageGenerator()
    effects = VisualEffects()
    
    # Создаем базовое игровое поле
    base_state = {
        'player1_health': 20,
        'player2_health': 15,
        'player1_mana': 6,
        'player2_mana': 5,
        'current_turn': 6,
        'current_player': 12345,
        'player1_field': [
            {'name': 'Тестовое существо', 'attack': 4, 'health': 3}
        ],
        'player2_field': [],
        'player1_hand': [],
        'player2_hand': [],
        'status': 'active',
        'winner': None
    }
    
    # Создаем кадры с разными эффектами
    frames = []
    
    # Кадр 1: Базовое поле
    field_img = generator.generate_game_field_image(base_state)
    frames.append(("base_field", field_img))
    
    # Кадр 2: Эффект урона
    effects.add_damage_effect(200, 300, 5, "#FF0000")
    field_img = generator.generate_game_field_image(base_state)
    field_img = effects.render_effects(field_img)
    frames.append(("damage_effect", field_img))
    effects.update_effects()
    
    # Кадр 3: Эффект лечения
    effects.add_heal_effect(300, 200, 3)
    field_img = generator.generate_game_field_image(base_state)
    field_img = effects.render_effects(field_img)
    frames.append(("heal_effect", field_img))
    effects.update_effects()
    
    # Кадр 4: Эффект игры карты
    effects.add_card_play_effect(400, 300, "Огненная молния")
    field_img = generator.generate_game_field_image(base_state)
    field_img = effects.render_effects(field_img)
    frames.append(("card_play_effect", field_img))
    effects.update_effects()
    
    # Кадр 5: Эффект взрыва
    effects.add_explosion_effect(300, 250, 60)
    field_img = generator.generate_game_field_image(base_state)
    field_img = effects.render_effects(field_img)
    frames.append(("explosion_effect", field_img))
    effects.update_effects()
    
    # Кадр 6: Эффект молнии
    effects.add_lightning_effect(200, 200, 500, 400)
    field_img = generator.generate_game_field_image(base_state)
    field_img = effects.render_effects(field_img)
    frames.append(("lightning_effect", field_img))
    
    # Сохраняем кадры
    for name, img in frames:
        filename = f"effect_{name}.png"
        img.save(filename)
        print(f"    💾 Сохранено как {filename}")

def create_ui_mockup():
    """Создаем мокап интерфейса бота"""
    print("\n📱 Создаем мокап интерфейса...")
    
    # Создаем мокап Telegram сообщения
    mockup = Image.new('RGB', (400, 600), (255, 255, 255))
    draw = ImageDraw.Draw(mockup)
    
    # Заголовок
    draw.rectangle([0, 0, 400, 60], fill=(0, 123, 255))
    draw.text((20, 20), "🎮 Telegram Card Game Bot", fill=(255, 255, 255))
    
    # Основное сообщение
    y = 80
    messages = [
        "🎴 Ваши карточки (3):",
        "",
        "🟡 Золотой дракон (Легендарная)",
        "💰8 ⚔️8 ❤️8",
        "",
        "🟣 Огненная молния (Эпическая)",
        "💰4 ⚔️6 ❤️0",
        "",
        "🔵 Меч воина (Редкая)",
        "💰3 ⚔️5 ❤️0",
        "",
        "Выберите действие:"
    ]
    
    for msg in messages:
        if msg:
            draw.text((20, y), msg, fill=(0, 0, 0))
        y += 20
    
    # Кнопки
    button_y = 350
    buttons = [
        "🎴 Мои карточки",
        "⚔️ Играть",
        "💰 Рынок",
        "👤 Профиль",
        "🏆 Достижения"
    ]
    
    for i, button in enumerate(buttons):
        x = 20 + (i % 2) * 180
        y = button_y + (i // 2) * 50
        
        # Рисуем кнопку
        draw.rounded_rectangle([x, y, x+160, y+40], radius=10, fill=(240, 240, 240))
        draw.rounded_rectangle([x+2, y+2, x+158, y+38], radius=8, outline=(200, 200, 200), width=2)
        
        # Текст кнопки
        draw.text((x+10, y+12), button, fill=(0, 0, 0))
    
    # Сохраняем мокап
    mockup.save("telegram_ui_mockup.png")
    print("    💾 Сохранено как telegram_ui_mockup.png")

def main():
    """Основная функция демонстрации визуализации"""
    print("🎨 ДЕМОНСТРАЦИЯ ВИЗУАЛИЗАЦИИ TELEGRAM BOT")
    print("=" * 60)
    
    try:
        # Создаем галерею карточек
        create_card_showcase()
        
        # Создаем игровые сценарии
        create_game_scenarios()
        
        # Создаем мокап интерфейса
        create_ui_mockup()
        
        print("\n🎉 ВИЗУАЛИЗАЦИЯ СОЗДАНА!")
        print("=" * 60)
        print("📁 Созданные файлы:")
        
        # Показываем список созданных файлов
        import glob
        png_files = glob.glob("*.png")
        for file in sorted(png_files):
            print(f"   - {file}")
        
        print(f"\n📊 Всего создано: {len(png_files)} изображений")
        print("\n🚀 Откройте файлы для просмотра визуализации!")
        
    except Exception as e:
        print(f"\n❌ Ошибка создания визуализации: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
