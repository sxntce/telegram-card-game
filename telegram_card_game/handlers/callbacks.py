# Обработчики callback-запросов
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.models import Database
from game_engine.game import GameManager
import json

# Глобальные объекты
db = Database()
game_manager = GameManager()

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик всех callback-запросов"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id
    
    if data == "my_cards":
        await show_my_cards(query, user_id)
    elif data == "refresh_cards":
        await refresh_cards(query, user_id)
    elif data == "card_stats":
        await show_card_stats(query, user_id)
    elif data == "find_game":
        await find_game(query, user_id)
    elif data == "marketplace":
        await show_marketplace(query, user_id)
    elif data == "buy_cards":
        await show_buy_cards(query, user_id)
    elif data == "sell_cards":
        await show_sell_cards(query, user_id)
    elif data == "trade_cards":
        await show_trade_cards(query, user_id)
    elif data == "my_sales":
        await show_my_sales(query, user_id)
    elif data == "profile":
        await show_profile(query, user_id)
    elif data.startswith("card_detail_"):
        card_id = data.split("_")[2]
        await show_card_detail(query, user_id, card_id)
    elif data.startswith("sell_card_"):
        card_id = data.split("_")[2]
        await sell_card(query, user_id, card_id)
    elif data.startswith("buy_card_"):
        card_id = data.split("_")[2]
        await buy_card(query, user_id, card_id)
    elif data == "play_card":
        await play_card(query, user_id)
    elif data == "attack":
        await attack(query, user_id)
    elif data == "end_turn":
        await end_turn(query, user_id)
    elif data == "refresh_game":
        await refresh_game(query, user_id)
    elif data == "waiting":
        await query.answer("Ожидайте хода противника...")
    elif data.startswith("add_to_deck_"):
        card_id = data.split("_")[3]
        await add_to_deck(query, user_id, card_id)
    elif data.startswith("play_specific_card_"):
        card_id = data.split("_")[3]
        await play_specific_card(query, user_id, card_id)
    elif data.startswith("attack_with_"):
        minion_id = data.split("_")[2]
        await attack_with_minion(query, user_id, minion_id)
    elif data.startswith("set_price_"):
        card_id = data.split("_")[2]
        price = int(data.split("_")[3])
        await set_card_price(query, user_id, card_id, price)
    elif data.startswith("buy_card_"):
        card_id = data.split("_")[2]
        await buy_card_from_marketplace(query, user_id, card_id)
    elif data.startswith("confirm_transfer_"):
        transfer_id = data.split("_")[2]
        await confirm_gift_transfer(query, user_id, transfer_id)

async def show_my_cards(query, user_id):
    """Показать карточки пользователя"""
    user_cards = db.get_user_cards(user_id)
    
    if not user_cards:
        await query.edit_message_text("У вас пока нет карточек! Получите подарки в Telegram.")
        return
    
    # Показываем первые 10 карточек
    text = "🎴 **Ваши карточки:**\n\n"
    
    for i, card in enumerate(user_cards[:10]):
        rarity_emoji = {
            'common': '⚪',
            'rare': '🔵', 
            'epic': '🟣',
            'legendary': '🟡'
        }
        
        type_emoji = {
            'minion': '👹',
            'spell': '✨',
            'weapon': '⚔️'
        }
        
        text += f"{i+1}. {rarity_emoji.get(card['rarity'], '⚪')} {type_emoji.get(card['card_type'], '👹')} **{card['card_name']}**\n"
        text += f"   💰{card['mana_cost']} ⚔️{card['attack']} ❤️{card['health']}\n\n"
    
    if len(user_cards) > 10:
        text += f"... и еще {len(user_cards) - 10} карточек"
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_cards")],
        [InlineKeyboardButton("📊 Статистика", callback_data="card_stats")],
        [InlineKeyboardButton("💸 Продать карточки", callback_data="sell_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def refresh_cards(query, user_id):
    """Обновить карточки пользователя"""
    # Сканируем подарки заново
    from game_engine.card import CardGenerator
    gifts = CardGenerator.scan_user_gifts(user_id)
    
    # Создаем новые карточки
    new_cards = 0
    for gift in gifts:
        # Проверяем, есть ли уже такая карточка
        existing_cards = db.get_user_cards(user_id)
        if not any(card['gift_id'] == gift['gift_id'] for card in existing_cards):
            card = CardGenerator.create_card_from_gift(gift)
            card_data = card.to_dict()
            db.add_card(user_id, gift['gift_id'], card_data)
            new_cards += 1
    
    if new_cards > 0:
        await query.answer(f"Найдено {new_cards} новых карточек!")
    else:
        await query.answer("Новых карточек не найдено")
    
    # Показываем обновленный список
    await show_my_cards(query, user_id)

async def show_card_stats(query, user_id):
    """Показать статистику карточек"""
    user_cards = db.get_user_cards(user_id)
    
    if not user_cards:
        await query.edit_message_text("У вас пока нет карточек!")
        return
    
    # Подсчитываем статистику
    rarity_count = {}
    type_count = {}
    total_mana = 0
    total_attack = 0
    total_health = 0
    
    for card in user_cards:
        rarity = card['rarity']
        card_type = card['card_type']
        
        rarity_count[rarity] = rarity_count.get(rarity, 0) + 1
        type_count[card_type] = type_count.get(card_type, 0) + 1
        
        total_mana += card['mana_cost']
        total_attack += card['attack']
        total_health += card['health']
    
    text = f"""
📊 **Статистика ваших карточек**

**По редкости:**
🟡 Легендарные: {rarity_count.get('legendary', 0)}
🟣 Эпические: {rarity_count.get('epic', 0)}
🔵 Редкие: {rarity_count.get('rare', 0)}
⚪ Обычные: {rarity_count.get('common', 0)}

**По типу:**
👹 Существа: {type_count.get('minion', 0)}
✨ Заклинания: {type_count.get('spell', 0)}
⚔️ Оружие: {type_count.get('weapon', 0)}

**Общая статистика:**
📊 Всего карточек: {len(user_cards)}
💰 Средняя стоимость маны: {total_mana / len(user_cards):.1f}
⚔️ Средняя атака: {total_attack / len(user_cards):.1f}
❤️ Среднее здоровье: {total_health / len(user_cards):.1f}
"""
    
    keyboard = [
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")],
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def find_game(query, user_id):
    """Найти игру"""
    user_cards = db.get_user_cards(user_id)
    if len(user_cards) < 5:
        await query.edit_message_text("Для игры нужно минимум 5 карточек!")
        return
    
    # Ищем противника
    opponent_id = game_manager.find_opponent(user_id)
    
    if opponent_id:
        # Создаем игру
        game = game_manager.create_game(user_id, opponent_id)
        
        await query.edit_message_text(
            f"🎮 Игра найдена!\nПротивник: {opponent_id}\nИгра #{game.session_id}\n\nИспользуйте /game для управления игрой"
        )
    else:
        await query.edit_message_text(
            "🔍 Ищем противника...\nВы добавлены в очередь ожидания."
        )

async def show_marketplace(query, user_id):
    """Показать торговую площадку"""
    text = """
💰 **Торговая площадка** 💰

**Доступные действия:**
🛒 Покупать карточки у других игроков
💸 Продавать свои карточки
🔄 Обмениваться карточками

**Популярные карточки:**
(Скоро будет добавлено)
"""
    
    keyboard = [
        [InlineKeyboardButton("🛒 Купить карточки", callback_data="buy_cards")],
        [InlineKeyboardButton("💸 Продать карточки", callback_data="sell_cards")],
        [InlineKeyboardButton("🔄 Обмен", callback_data="trade_cards")],
        [InlineKeyboardButton("📊 Мои продажи", callback_data="my_sales")],
        [InlineKeyboardButton("🔙 Назад", callback_data="my_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_sell_cards(query, user_id):
    """Показать карточки для продажи"""
    user_cards = db.get_user_cards(user_id)
    
    if not user_cards:
        await query.edit_message_text("У вас нет карточек для продажи!")
        return
    
    text = "💸 **Выберите карточку для продажи:**\n\n"
    
    keyboard = []
    for i, card in enumerate(user_cards[:10]):  # Показываем первые 10
        rarity_emoji = {
            'common': '⚪',
            'rare': '🔵', 
            'epic': '🟣',
            'legendary': '🟡'
        }
        
        type_emoji = {
            'minion': '👹',
            'spell': '✨',
            'weapon': '⚔️'
        }
        
        text += f"{i+1}. {rarity_emoji.get(card['rarity'], '⚪')} {type_emoji.get(card['card_type'], '👹')} **{card['card_name']}**\n"
        
        keyboard.append([InlineKeyboardButton(
            f"Продать {card['card_name']}", 
            callback_data=f"sell_card_{card['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="marketplace")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def sell_card(query, user_id, card_id):
    """Продать карточку (подарок)"""
    # Получаем информацию о карточке
    card = db.get_card(int(card_id))
    if not card:
        await query.answer("Карточка не найдена!")
        return
    
    # Проверяем, что карточка принадлежит пользователю
    if card['current_owner_id'] != user_id:
        await query.answer("Эта карточка вам не принадлежит!")
        return
    
    # Показываем форму для установки цены
    text = f"""
💰 **Продажа карточки**

🎴 **{card['card_name']}**
{card['rarity'].upper()} | {card['card_type'].upper()}
💰{card['mana_cost']} ⚔️{card['attack']} ❤️{card['health']}

Введите цену продажи (в золоте):
"""
    
    keyboard = [
        [InlineKeyboardButton("💰 100 золота", callback_data=f"set_price_{card_id}_100")],
        [InlineKeyboardButton("💰 500 золота", callback_data=f"set_price_{card_id}_500")],
        [InlineKeyboardButton("💰 1000 золота", callback_data=f"set_price_{card_id}_1000")],
        [InlineKeyboardButton("🔙 Назад", callback_data="my_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_buy_cards(query, user_id):
    """Показать карточки для покупки"""
    text = """
🛒 **Карточки для покупки**

Пока что на рынке нет карточек для покупки.
Проверьте позже или продайте свои карточки!
"""
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="buy_cards")],
        [InlineKeyboardButton("🔙 Назад", callback_data="marketplace")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_trade_cards(query, user_id):
    """Показать обмен карточками"""
    text = """
🔄 **Обмен карточками**

Функция обмена карточками будет добавлена в следующем обновлении!
"""
    
    keyboard = [
        [InlineKeyboardButton("🔙 Назад", callback_data="marketplace")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_my_sales(query, user_id):
    """Показать мои продажи"""
    text = """
📊 **Мои продажи**

У вас пока нет активных продаж.
"""
    
    keyboard = [
        [InlineKeyboardButton("💸 Продать карточки", callback_data="sell_cards")],
        [InlineKeyboardButton("🔙 Назад", callback_data="marketplace")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def show_profile(query, user_id):
    """Показать профиль"""
    user = db.get_user(user_id)
    user_cards = db.get_user_cards(user_id)
    
    if not user:
        await query.edit_message_text("Профиль не найден!")
        return
    
    # Подсчитываем статистику карточек
    rarity_count = {}
    for card in user_cards:
        rarity = card['rarity']
        rarity_count[rarity] = rarity_count.get(rarity, 0) + 1
    
    text = f"""
👤 **Профиль игрока**

**Основная информация:**
🏷️ Имя: {user['first_name']} {user.get('last_name', '')}
🎮 Уровень: {user['level']}
⭐ Опыт: {user['experience']}/100
💰 Золото: {user['gold']}
🏆 Рейтинг: {user['rating']}

**Коллекция карточек:**
🟡 Легендарные: {rarity_count.get('legendary', 0)}
🟣 Эпические: {rarity_count.get('epic', 0)}
🔵 Редкие: {rarity_count.get('rare', 0)}
⚪ Обычные: {rarity_count.get('common', 0)}
📊 Всего: {len(user_cards)}
"""
    
    keyboard = [
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")],
        [InlineKeyboardButton("⚔️ Играть", callback_data="find_game")],
        [InlineKeyboardButton("💰 Рынок", callback_data="marketplace")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def play_card(query, user_id):
    """Игра карты"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.answer("У вас нет активной игры!")
        return
    
    if active_game.current_player != user_id:
        await query.answer("Не ваш ход!")
        return
    
    # Показываем карты в руке
    if user_id == active_game.player1_id:
        hand = active_game.player1_hand
    else:
        hand = active_game.player2_hand
    
    if not hand:
        await query.answer("У вас нет карт в руке!")
        return
    
    text = "🎴 **Выберите карту для игры:**\n\n"
    keyboard = []
    
    for i, card in enumerate(hand[:5]):  # Показываем первые 5 карт
        rarity_emoji = {
            'common': '⚪',
            'rare': '🔵', 
            'epic': '🟣',
            'legendary': '🟡'
        }
        
        type_emoji = {
            'minion': '👹',
            'spell': '✨',
            'weapon': '⚔️'
        }
        
        text += f"{i+1}. {rarity_emoji.get(card['rarity'], '⚪')} {type_emoji.get(card['card_type'], '👹')} **{card['name']}**\n"
        text += f"   💰{card['mana_cost']} ⚔️{card['attack']} ❤️{card['health']}\n\n"
        
        keyboard.append([InlineKeyboardButton(
            f"Играть {card['name'][:15]}", 
            callback_data=f"play_specific_card_{card['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="my_cards")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def attack(query, user_id):
    """Атака"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.answer("У вас нет активной игры!")
        return
    
    if active_game.current_player != user_id:
        await query.answer("Не ваш ход!")
        return
    
    # Показываем существа на поле
    if user_id == active_game.player1_id:
        field = active_game.player1_field
        target_field = active_game.player2_field
    else:
        field = active_game.player2_field
        target_field = active_game.player1_field
    
    if not field:
        await query.answer("У вас нет существ на поле!")
        return
    
    text = "⚔️ **Выберите существо для атаки:**\n\n"
    keyboard = []
    
    for i, minion in enumerate(field):
        text += f"{i+1}. **{minion['name']}** ⚔️{minion['attack']} ❤️{minion['health']}\n"
        
        keyboard.append([InlineKeyboardButton(
            f"Атаковать {minion['name'][:15]}", 
            callback_data=f"attack_with_{minion['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="my_cards")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def end_turn(query, user_id):
    """Завершение хода"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.answer("У вас нет активной игры!")
        return
    
    if active_game.current_player != user_id:
        await query.answer("Не ваш ход!")
        return
    
    # Завершаем ход
    result = active_game.end_turn(user_id)
    
    if result['success']:
        await query.answer("Ход завершен!")
        
        # Обновляем сообщение с состоянием игры
        await refresh_game(query, user_id)
    else:
        await query.answer(result['message'])

async def refresh_game(query, user_id):
    """Обновление состояния игры"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.edit_message_text("У вас нет активной игры. Используйте /play для поиска противника.")
        return
    
    # Получаем состояние игры
    game_state = active_game.get_game_state()
    
    text = f"""
🎮 **Состояние игры #{active_game.session_id}**

**Игрок 1:**
❤️ Здоровье: {game_state['player1_health']}
💰 Мана: {game_state['player1_mana']}

**Игрок 2:**
❤️ Здоровье: {game_state['player2_health']}
💰 Мана: {game_state['player2_mana']}

**Текущий ход:** {game_state['current_turn']}
**Ходит:** {'Вы' if game_state['current_player'] == user_id else 'Противник'}
"""
    
    keyboard = []
    if game_state['current_player'] == user_id:
        keyboard.extend([
            [InlineKeyboardButton("🎴 Сыграть карту", callback_data="play_card")],
            [InlineKeyboardButton("⚔️ Атаковать", callback_data="attack")],
            [InlineKeyboardButton("⏭️ Завершить ход", callback_data="end_turn")]
        ])
    else:
        keyboard.append([InlineKeyboardButton("⏳ Ожидание хода противника", callback_data="waiting")])
    
    keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data="refresh_game")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def add_to_deck(query, user_id, card_id):
    """Добавление карты в колоду"""
    # Пока что просто показываем сообщение
    await query.answer("Функция добавления в колоду будет добавлена в следующем обновлении!")

async def play_specific_card(query, user_id, card_id):
    """Игра конкретной карты"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.answer("У вас нет активной игры!")
        return
    
    if active_game.current_player != user_id:
        await query.answer("Не ваш ход!")
        return
    
    # Находим карту в руке
    if user_id == active_game.player1_id:
        hand = active_game.player1_hand
    else:
        hand = active_game.player2_hand
    
    card = None
    for c in hand:
        if str(c['id']) == card_id:
            card = c
            break
    
    if not card:
        await query.answer("Карта не найдена в руке!")
        return
    
    # Играем карту
    result = active_game.play_card(user_id, card)
    
    if result['success']:
        await query.answer(f"Карта {card['name']} сыграна!")
        # Обновляем состояние игры
        await refresh_game(query, user_id)
    else:
        await query.answer(result['message'])

async def attack_with_minion(query, user_id, minion_id):
    """Атака конкретным существом"""
    # Находим активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await query.answer("У вас нет активной игры!")
        return
    
    if active_game.current_player != user_id:
        await query.answer("Не ваш ход!")
        return
    
    # Находим существо на поле
    if user_id == active_game.player1_id:
        field = active_game.player1_field
    else:
        field = active_game.player2_field
    
    minion = None
    for m in field:
        if str(m['id']) == minion_id:
            minion = m
            break
    
    if not minion:
        await query.answer("Существо не найдено на поле!")
        return
    
    # Пока что атакуем героя напрямую
    result = active_game.attack_with_minion(minion, active_game.player2_id if user_id == active_game.player1_id else active_game.player1_id)
    
    if result['success']:
        await query.answer(f"Существо {minion['name']} атакует!")
        # Обновляем состояние игры
        await refresh_game(query, user_id)
    else:
        await query.answer(result['message'])

async def set_card_price(query, user_id, card_id, price):
    """Установка цены для карточки"""
    card = db.get_card(int(card_id))
    if not card or card['current_owner_id'] != user_id:
        await query.answer("Карточка не найдена или не принадлежит вам!")
        return
    
    # Добавляем карточку на торговую площадку
    db.add_marketplace_listing(user_id, int(card_id), price)
    
    await query.answer(f"Карточка {card['card_name']} выставлена на продажу за {price} золота!")
    
    # Возвращаемся к списку карточек
    await show_my_cards(query, user_id)

async def buy_card_from_marketplace(query, user_id, card_id):
    """Покупка карточки с торговой площадки"""
    # Получаем информацию о продаже
    listings = db.get_marketplace_listings()
    listing = None
    for l in listings:
        if l['card_id'] == int(card_id):
            listing = l
            break
    
    if not listing:
        await query.answer("Карточка не найдена на торговой площадке!")
        return
    
    if listing['seller_id'] == user_id:
        await query.answer("Нельзя купить свою собственную карточку!")
        return
    
    # Проверяем, есть ли у пользователя достаточно золота
    user = db.get_user(user_id)
    if user['gold'] < listing['price']:
        await query.answer(f"Недостаточно золота! Нужно: {listing['price']}, у вас: {user['gold']}")
        return
    
    # Выполняем покупку
    success = db.transfer_gift_card(
        listing['gift_id'], 
        listing['seller_id'], 
        user_id, 
        'sale', 
        listing['price']
    )
    
    if success:
        # Обновляем золото
        db.update_user(user_id, gold=user['gold'] - listing['price'])
        seller = db.get_user(listing['seller_id'])
        db.update_user(listing['seller_id'], gold=seller['gold'] + listing['price'])
        
        await query.answer(f"Поздравляем! Вы купили {listing['card_name']} за {listing['price']} золота!")
    else:
        await query.answer("Ошибка при покупке карточки!")

async def confirm_gift_transfer(query, user_id, transfer_id):
    """Подтверждение передачи подарка"""
    # Здесь будет логика подтверждения передачи
    await query.answer("Функция подтверждения передачи будет добавлена в следующем обновлении!")
