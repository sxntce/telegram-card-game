# Обработчики команд бота
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    user = update.effective_user
    user_id = user.id
    
    # Добавляем пользователя в базу данных
    db.add_user(
        user_id=user_id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name
    )
    
    # Сканируем подарки пользователя
    gifts = CardGenerator.scan_user_gifts(user_id)
    
    # Создаем карточки из подарков
    cards_created = 0
    for gift in gifts:
        card = CardGenerator.create_card_from_gift(gift)
        card_data = card.to_dict()
        db.add_card(user_id, gift['gift_id'], card_data)
        cards_created += 1
    
    # Проверяем достижения
    from achievements import AchievementSystem
    achievement_system = AchievementSystem()
    achievement_system.init_achievements_table()
    new_achievements = achievement_system.check_achievements(user_id)
    
    welcome_text = f"""
🎮 **Добро пожаловать в карточную игру!** 🎮

Привет, {user.first_name}! Я сканировал ваши телеграм подарки и создал из них {cards_created} карточек для игры!
"""
    
    # Добавляем уведомления о достижениях
    if new_achievements:
        welcome_text += "\n🎉 **Новые достижения!**\n"
        for achievement in new_achievements:
            welcome_text += f"{achievement.icon} **{achievement.name}**\n"
            if 'gold' in achievement.reward:
                welcome_text += f"💰 +{achievement.reward['gold']} золота\n"
            if 'experience' in achievement.reward:
                welcome_text += f"⭐ +{achievement.reward['experience']} опыта\n"
        welcome_text += "\n"
    
    welcome_text += """
**Что вы можете делать:**
🎴 Коллекционировать карточки из ваших подарков
⚔️ Сражаться с другими игроками в PvP
💰 Торговать карточками на рынке
🏆 Подниматься в рейтинге
🎖️ Получать достижения

**Доступные команды:**
/cards - Посмотреть ваши карточки
/play - Найти противника для игры
/game - Управление игрой
/market - Торговая площадка
/profile - Ваш профиль
/achievements - Достижения
/help - Помощь
"""
    
    keyboard = [
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")],
        [InlineKeyboardButton("⚔️ Играть", callback_data="find_game")],
        [InlineKeyboardButton("💰 Рынок", callback_data="marketplace")],
        [InlineKeyboardButton("👤 Профиль", callback_data="profile")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(welcome_text, reply_markup=reply_markup, parse_mode='Markdown')

async def cards_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /cards"""
    user_id = update.effective_user.id
    user_cards = db.get_user_cards(user_id)
    
    if not user_cards:
        await update.message.reply_text("У вас пока нет карточек! Получите подарки в Telegram, чтобы создать карточки.")
        return
    
    # Группируем карточки по редкости
    cards_by_rarity = {}
    for card in user_cards:
        rarity = card['rarity']
        if rarity not in cards_by_rarity:
            cards_by_rarity[rarity] = []
        cards_by_rarity[rarity].append(card)
    
    text = "🎴 **Ваши карточки:**\n\n"
    
    rarity_order = ['legendary', 'epic', 'rare', 'common']
    rarity_emojis = {
        'legendary': '🟡 Легендарные',
        'epic': '🟣 Эпические', 
        'rare': '🔵 Редкие',
        'common': '⚪ Обычные'
    }
    
    for rarity in rarity_order:
        if rarity in cards_by_rarity:
            text += f"{rarity_emojis[rarity]} ({len(cards_by_rarity[rarity])}):\n"
            for card in cards_by_rarity[rarity][:5]:  # Показываем первые 5
                text += f"• {card['card_name']} (💰{card['mana_cost']} ⚔️{card['attack']} ❤️{card['health']})\n"
            if len(cards_by_rarity[rarity]) > 5:
                remaining = len(cards_by_rarity[rarity]) - 5
                text += f"... и еще {remaining} карточек\n"
            text += "\n"
    
    text += f"**Всего карточек: {len(user_cards)}**"
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh_cards")],
        [InlineKeyboardButton("📊 Статистика", callback_data="card_stats")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def play_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /play"""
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

async def market_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /market"""
    text = """
💰 **Торговая площадка** 💰

Здесь вы можете:
🛒 Покупать карточки у других игроков
💸 Продавать свои карточки
🔄 Обмениваться карточками

**Доступные действия:**
"""
    
    keyboard = [
        [InlineKeyboardButton("🛒 Купить карточки", callback_data="buy_cards")],
        [InlineKeyboardButton("💸 Продать карточки", callback_data="sell_cards")],
        [InlineKeyboardButton("🔄 Обмен", callback_data="trade_cards")],
        [InlineKeyboardButton("📊 Мои продажи", callback_data="my_sales")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /profile"""
    user_id = update.effective_user.id
    user = db.get_user(user_id)
    user_cards = db.get_user_cards(user_id)
    
    if not user:
        await update.message.reply_text("Профиль не найден. Используйте /start для регистрации.")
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

**Статистика игр:**
🎯 Побед: 0 (скоро будет добавлено)
❌ Поражений: 0 (скоро будет добавлено)
"""
    
    keyboard = [
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")],
        [InlineKeyboardButton("⚔️ Играть", callback_data="find_game")],
        [InlineKeyboardButton("💰 Рынок", callback_data="marketplace")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    text = """
❓ **Помощь по игре** ❓

**Как играть:**
1. Получите подарки в Telegram
2. Бот автоматически создаст из них карточки
3. Соберите колоду из 5+ карточек
4. Сражайтесь с другими игроками!

**Игровые механики:**
💰 **Мана** - тратится на карточки (восстанавливается каждый ход)
⚔️ **Атака** - урон, который наносит карточка
❤️ **Здоровье** - сколько урона может выдержать
🎯 **Цель** - снизить здоровье противника до 0

**Типы карточек:**
👹 **Существа** - остаются на поле и атакуют
✨ **Заклинания** - одноразовые эффекты
⚔️ **Оружие** - дает бонусы герою

**Команды:**
/start - Начать игру
/cards - Мои карточки
/play - Найти игру
/game - Управление игрой
/market - Торговая площадка
/profile - Мой профиль
/achievements - Достижения
/help - Эта справка

**Советы:**
• Собирайте карточки разных редкостей
• Изучайте способности карточек
• Планируйте ходы заранее
• Торгуйте с другими игроками
"""
    
    await update.message.reply_text(text, parse_mode='Markdown')

async def achievements_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /achievements"""
    from achievements import AchievementSystem
    
    user_id = update.effective_user.id
    achievement_system = AchievementSystem()
    
    # Инициализируем таблицы достижений
    achievement_system.init_achievements_table()
    
    # Проверяем новые достижения
    new_achievements = achievement_system.check_achievements(user_id)
    
    # Получаем все достижения пользователя
    user_achievements = achievement_system.get_user_achievements(user_id)
    
    text = "🏆 **Ваши достижения**\n\n"
    
    if new_achievements:
        text += "🎉 **Новые достижения!**\n"
        for achievement in new_achievements:
            text += f"{achievement.icon} **{achievement.name}**\n"
            text += f"   {achievement.description}\n"
            if 'gold' in achievement.reward:
                text += f"   💰 +{achievement.reward['gold']} золота\n"
            if 'experience' in achievement.reward:
                text += f"   ⭐ +{achievement.reward['experience']} опыта\n"
            text += "\n"
    
    if user_achievements:
        text += "📜 **Все достижения:**\n"
        for achievement in user_achievements[:10]:  # Показываем первые 10
            text += f"{achievement['icon']} {achievement['name']}\n"
    else:
        text += "У вас пока нет достижений. Играйте, чтобы получить их!"
    
    keyboard = [
        [InlineKeyboardButton("🎴 Мои карточки", callback_data="my_cards")],
        [InlineKeyboardButton("⚔️ Играть", callback_data="find_game")],
        [InlineKeyboardButton("👤 Профиль", callback_data="profile")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode='Markdown')
