# Визуальные команды бота
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, InputMediaPhoto
from telegram.ext import ContextTypes
from database.models import Database
from game_engine.card import CardGenerator
from game_engine.game import GameManager
from utils.image_generator import CardImageGenerator
from utils.visual_effects import VisualEffects
import asyncio
import io

# Глобальные объекты
db = Database()
game_manager = GameManager()
image_generator = CardImageGenerator()
visual_effects = VisualEffects()

async def visual_cards_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Визуальная команда /cards с изображениями"""
    user_id = update.effective_user.id
    user_cards = db.get_user_cards(user_id)
    
    if not user_cards:
        await update.message.reply_text("У вас пока нет карточек! Получите подарки в Telegram, чтобы создать карточки.")
        return
    
    # Создаем визуальную галерею карточек
    await send_cards_gallery(update, user_cards)

async def send_cards_gallery(update: Update, user_cards: list):
    """Отправляем галерею карточек с изображениями"""
    # Берем первые 6 карточек для галереи
    cards_to_show = user_cards[:6]
    
    # Создаем изображения карточек
    card_images = []
    for card in cards_to_show:
        try:
            # Генерируем изображение карточки
            card_img = image_generator.generate_card_image(card, card.get('image_url'))
            
            # Конвертируем в байты
            img_byte_arr = io.BytesIO()
            card_img.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            
            card_images.append(img_byte_arr)
        except Exception as e:
            print(f"Ошибка создания изображения карточки: {e}")
            continue
    
    if card_images:
        # Отправляем галерею изображений
        media_group = []
        for i, img_bytes in enumerate(card_images):
            if i < 6:  # Telegram позволяет максимум 10 изображений в группе
                media_group.append(InputMediaPhoto(media=img_bytes))
        
        await update.message.reply_media_group(media=media_group)
    
    # Отправляем текстовую информацию
    text = f"🎴 **Ваши карточки ({len(user_cards)}):**\n\n"
    
    # Группируем по редкости
    rarity_count = {}
    for card in user_cards:
        rarity = card['rarity']
        rarity_count[rarity] = rarity_count.get(rarity, 0) + 1
    
    rarity_emojis = {
        'legendary': '🟡',
        'epic': '🟣', 
        'rare': '🔵',
        'common': '⚪'
    }
    
    for rarity, count in rarity_count.items():
        text += f"{rarity_emojis.get(rarity, '⚪')} {rarity.title()}: {count}\n"
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_cards")],
        [InlineKeyboardButton("📊 Статистика", callback_data="card_stats")],
        [InlineKeyboardButton("🎮 Играть", callback_data="find_game")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def visual_game_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Визуальная команда /game для управления игрой"""
    user_id = update.effective_user.id
    
    # Ищем активную игру пользователя
    active_game = None
    for session_id, game in game_manager.active_games.items():
        if game.player1_id == user_id or game.player2_id == user_id:
            active_game = game
            break
    
    if not active_game:
        await update.message.reply_text("У вас нет активной игры. Используйте /play для поиска противника.")
        return
    
    # Генерируем изображение игрового поля
    game_state = active_game.get_game_state()
    field_img = image_generator.generate_game_field_image(game_state)
    
    # Добавляем эффекты
    field_img = visual_effects.render_effects(field_img)
    
    # Конвертируем в байты
    img_byte_arr = io.BytesIO()
    field_img.save(img_byte_arr, format='PNG')
    img_byte_arr.seek(0)
    
    # Отправляем изображение игрового поля
    await update.message.reply_photo(photo=img_byte_arr, caption="🎮 **Игровое поле**")
    
    # Отправляем информацию об игре
    player1_health = game_state['player1_health']
    player2_health = game_state['player2_health']
    player1_mana = game_state['player1_mana']
    player2_mana = game_state['player2_mana']
    current_turn = game_state['current_turn']
    current_player = game_state['current_player']
    
    text = f"""
🎮 **Состояние игры**

**Игрок 1:**
❤️ Здоровье: {player1_health}
💰 Мана: {player1_mana}

**Игрок 2:**
❤️ Здоровье: {player2_health}
💰 Мана: {player2_mana}

**Текущий ход:** {current_turn}
**Ходит:** {'Вы' if current_player == user_id else 'Противник'}
"""
    
    keyboard = []
    if current_player == user_id:
        keyboard.extend([
            [InlineKeyboardButton("🎴 Сыграть карту", callback_data="play_card")],
            [InlineKeyboardButton("⚔️ Атаковать", callback_data="attack")],
            [InlineKeyboardButton("⏭️ Завершить ход", callback_data="end_turn")]
        ])
    else:
        keyboard.append([InlineKeyboardButton("⏳ Ожидание хода противника", callback_data="waiting")])
    
    keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data="refresh_game")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def visual_play_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Визуальная команда /play с анимацией"""
    user_id = update.effective_user.id
    
    # Проверяем, есть ли у игрока карточки
    user_cards = db.get_user_cards(user_id)
    if len(user_cards) < 5:
        await update.message.reply_text(
            "Для игры нужно минимум 5 карточек! Получите больше подарков в Telegram."
        )
        return
    
    # Ищем противника
    opponent_id = game_manager.find_opponent(user_id)
    
    if opponent_id:
        # Создаем игру
        game = game_manager.create_game(user_id, opponent_id)
        
        # Получаем колоды игроков
        player1_cards = db.get_user_cards(user_id)
        player2_cards = db.get_user_cards(opponent_id)
        
        # Начинаем игру
        game.start_game(player1_cards, player2_cards)
        
        # Создаем анимацию начала игры
        await send_game_start_animation(update, game)
        
        # Уведомляем игроков
        await context.bot.send_message(
            user_id, 
            f"🎮 Игра найдена! Противник: {opponent_id}\nИгра #{game.session_id}\n\nИспользуйте /game для управления игрой"
        )
        await context.bot.send_message(
            opponent_id,
            f"🎮 Игра найдена! Противник: {user_id}\nИгра #{game.session_id}\n\nИспользуйте /game для управления игрой"
        )
    else:
        await update.message.reply_text(
            "🔍 Ищем противника...\nВы добавлены в очередь ожидания. Ожидайте уведомления о начале игры!"
        )

async def send_game_start_animation(update: Update, game):
    """Отправляем анимацию начала игры"""
    # Создаем анимацию появления карт
    frames = []
    
    for i in range(10):
        # Создаем кадр анимации
        frame_img = image_generator.generate_game_field_image(game.get_game_state())
        
        # Добавляем эффект появления
        if i < 5:
            # Эффект появления карт
            visual_effects.add_card_play_effect(400, 300, "Игра началась!")
        
        # Рендерим эффекты
        frame_img = visual_effects.render_effects(frame_img)
        frames.append(frame_img)
        
        # Обновляем эффекты
        visual_effects.update_effects()
    
    # Отправляем первый кадр
    if frames:
        img_byte_arr = io.BytesIO()
        frames[0].save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        await update.message.reply_photo(photo=img_byte_arr, caption="🎮 **Игра началась!**")

async def visual_card_detail_command(update: Update, context: ContextTypes.DEFAULT_TYPE, card_id: int):
    """Показать детальную информацию о карточке с изображением"""
    user_id = update.effective_user.id
    user_cards = db.get_user_cards(user_id)
    
    # Находим карточку
    card = None
    for c in user_cards:
        if c['id'] == card_id:
            card = c
            break
    
    if not card:
        await update.message.reply_text("Карточка не найдена!")
        return
    
    # Генерируем изображение карточки
    try:
        card_img = image_generator.generate_card_image(card, card.get('image_url'))
        
        # Конвертируем в байты
        img_byte_arr = io.BytesIO()
        card_img.save(img_byte_arr, format='PNG')
        img_byte_arr.seek(0)
        
        # Отправляем изображение
        await update.message.reply_photo(photo=img_byte_arr, caption=f"🎴 **{card['card_name']}**")
        
    except Exception as e:
        print(f"Ошибка создания изображения: {e}")
        await update.message.reply_text("Ошибка создания изображения карточки")
    
    # Отправляем детальную информацию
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
    
    text = f"""
{rarity_emoji.get(card['rarity'], '⚪')} {type_emoji.get(card['card_type'], '👹')} **{card['card_name']}**

**Характеристики:**
💰 Стоимость маны: {card['mana_cost']}
⚔️ Атака: {card['attack']}
❤️ Здоровье: {card['health']}

**Описание:**
{card['description']}

**Способности:**
{chr(10).join([f"• {ability}" for ability in card.get('abilities', [])]) if card.get('abilities') else "Нет особых способностей"}
"""
    
    keyboard = [
        [InlineKeyboardButton("🎮 Добавить в колоду", callback_data=f"add_to_deck_{card_id}")],
        [InlineKeyboardButton("💸 Продать", callback_data=f"sell_card_{card_id}")],
        [InlineKeyboardButton("🔙 Назад", callback_data="my_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def visual_market_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Визуальная команда /market с изображениями карточек"""
    text = """
💰 **Торговая площадка** 💰

Здесь вы можете:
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
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
