# Система достижений и наград
from typing import Dict, List, Optional
from database.models import Database
import json

class Achievement:
    def __init__(self, id: str, name: str, description: str, icon: str, condition: str, reward: Dict):
        self.id = id
        self.name = name
        self.description = description
        self.icon = icon
        self.condition = condition  # Условие для получения
        self.reward = reward  # Награда за достижение

class AchievementSystem:
    def __init__(self):
        self.db = Database()
        self.achievements = self._load_achievements()
    
    def _load_achievements(self) -> List[Achievement]:
        """Загружаем все достижения"""
        achievements = [
            # Достижения по карточкам
            Achievement(
                id="first_card",
                name="Первая карта",
                description="Получите свою первую карточку",
                icon="🎴",
                condition="cards_count >= 1",
                reward={"gold": 50, "experience": 10}
            ),
            Achievement(
                id="card_collector",
                name="Коллекционер",
                description="Соберите 10 карточек",
                icon="📚",
                condition="cards_count >= 10",
                reward={"gold": 200, "experience": 50}
            ),
            Achievement(
                id="legendary_collector",
                name="Охотник за легендами",
                description="Получите 3 легендарные карточки",
                icon="🟡",
                condition="legendary_cards >= 3",
                reward={"gold": 500, "experience": 100}
            ),
            
            # Достижения по играм
            Achievement(
                id="first_game",
                name="Первый бой",
                description="Сыграйте первую игру",
                icon="⚔️",
                condition="games_played >= 1",
                reward={"gold": 100, "experience": 20}
            ),
            Achievement(
                id="victory_streak",
                name="Серия побед",
                description="Выиграйте 5 игр подряд",
                icon="🔥",
                condition="win_streak >= 5",
                reward={"gold": 300, "experience": 75}
            ),
            Achievement(
                id="veteran",
                name="Ветеран",
                description="Сыграйте 50 игр",
                icon="🏆",
                condition="games_played >= 50",
                reward={"gold": 1000, "experience": 200}
            ),
            
            # Достижения по торговле
            Achievement(
                id="first_sale",
                name="Первый продавец",
                description="Продайте свою первую карточку",
                icon="💰",
                condition="cards_sold >= 1",
                reward={"gold": 50, "experience": 10}
            ),
            Achievement(
                id="merchant",
                name="Торговец",
                description="Продайте 10 карточек",
                icon="🏪",
                condition="cards_sold >= 10",
                reward={"gold": 300, "experience": 60}
            ),
            
            # Специальные достижения
            Achievement(
                id="lucky",
                name="Удачливый",
                description="Получите 3 карточки за один день",
                icon="🍀",
                condition="cards_today >= 3",
                reward={"gold": 150, "experience": 30}
            ),
            Achievement(
                id="perfectionist",
                name="Перфекционист",
                description="Выиграйте игру, не потеряв ни одного здоровья",
                icon="💎",
                condition="perfect_victory >= 1",
                reward={"gold": 500, "experience": 100}
            )
        ]
        
        return achievements
    
    def check_achievements(self, user_id: int) -> List[Achievement]:
        """Проверяем, какие достижения получил пользователь"""
        user = self.db.get_user(user_id)
        if not user:
            return []
        
        user_cards = self.db.get_user_cards(user_id)
        
        # Подготавливаем данные для проверки условий
        stats = {
            'cards_count': len(user_cards),
            'legendary_cards': len([c for c in user_cards if c['rarity'] == 'legendary']),
            'epic_cards': len([c for c in user_cards if c['rarity'] == 'epic']),
            'rare_cards': len([c for c in user_cards if c['rarity'] == 'rare']),
            'common_cards': len([c for c in user_cards if c['rarity'] == 'common']),
            'games_played': user.get('games_played', 0),
            'games_won': user.get('games_won', 0),
            'cards_sold': user.get('cards_sold', 0),
            'cards_today': self._get_cards_today(user_id),
            'win_streak': user.get('win_streak', 0),
            'perfect_victory': user.get('perfect_victory', 0)
        }
        
        new_achievements = []
        
        for achievement in self.achievements:
            # Проверяем, не получено ли уже это достижение
            if self._is_achievement_earned(user_id, achievement.id):
                continue
            
            # Проверяем условие
            if self._check_condition(achievement.condition, stats):
                new_achievements.append(achievement)
                self._award_achievement(user_id, achievement)
        
        return new_achievements
    
    def _check_condition(self, condition: str, stats: Dict) -> bool:
        """Проверяем условие достижения"""
        try:
            # Безопасная проверка условия
            allowed_vars = list(stats.keys())
            for var in allowed_vars:
                condition = condition.replace(var, str(stats[var]))
            
            # Заменяем операторы на безопасные
            condition = condition.replace('>=', '>=').replace('<=', '<=').replace('==', '==')
            
            return eval(condition)
        except:
            return False
    
    def _is_achievement_earned(self, user_id: int, achievement_id: str) -> bool:
        """Проверяем, получено ли достижение"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 1 FROM user_achievements 
            WHERE user_id = ? AND achievement_id = ?
        ''', (user_id, achievement_id))
        
        result = cursor.fetchone()
        conn.close()
        
        return result is not None
    
    def _award_achievement(self, user_id: int, achievement: Achievement):
        """Награждаем пользователя за достижение"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Записываем достижение
        cursor.execute('''
            INSERT OR IGNORE INTO user_achievements 
            (user_id, achievement_id, earned_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, achievement.id))
        
        # Выдаем награду
        if 'gold' in achievement.reward:
            cursor.execute('''
                UPDATE users SET gold = gold + ? WHERE user_id = ?
            ''', (achievement.reward['gold'], user_id))
        
        if 'experience' in achievement.reward:
            cursor.execute('''
                UPDATE users SET experience = experience + ? WHERE user_id = ?
            ''', (achievement.reward['experience'], user_id))
        
        conn.commit()
        conn.close()
    
    def _get_cards_today(self, user_id: int) -> int:
        """Получаем количество карточек, полученных сегодня"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT COUNT(*) FROM user_cards 
            WHERE user_id = ? AND DATE(created_at) = DATE('now')
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else 0
    
    def get_user_achievements(self, user_id: int) -> List[Dict]:
        """Получаем все достижения пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT a.achievement_id, a.earned_at, ach.name, ach.description, ach.icon
            FROM user_achievements a
            JOIN achievements ach ON a.achievement_id = ach.id
            WHERE a.user_id = ?
            ORDER BY a.earned_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in results]
    
    def update_user_stats(self, user_id: int, stat_name: str, increment: int = 1):
        """Обновляем статистику пользователя"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Проверяем, есть ли колонка в таблице
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if stat_name in columns:
            cursor.execute(f'''
                UPDATE users SET {stat_name} = {stat_name} + ? WHERE user_id = ?
            ''', (increment, user_id))
        
        conn.commit()
        conn.close()
    
    def init_achievements_table(self):
        """Создаем таблицу достижений"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Таблица достижений
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS achievements (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                icon TEXT NOT NULL,
                condition TEXT NOT NULL,
                reward TEXT NOT NULL
            )
        ''')
        
        # Таблица достижений пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                achievement_id TEXT,
                earned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (achievement_id) REFERENCES achievements (id)
            )
        ''')
        
        # Добавляем колонки статистики в таблицу пользователей
        stats_columns = [
            'games_played INTEGER DEFAULT 0',
            'games_won INTEGER DEFAULT 0',
            'cards_sold INTEGER DEFAULT 0',
            'win_streak INTEGER DEFAULT 0',
            'perfect_victory INTEGER DEFAULT 0'
        ]
        
        for column in stats_columns:
            try:
                cursor.execute(f'ALTER TABLE users ADD COLUMN {column}')
            except:
                pass  # Колонка уже существует
        
        # Заполняем таблицу достижений
        for achievement in self.achievements:
            cursor.execute('''
                INSERT OR IGNORE INTO achievements 
                (id, name, description, icon, condition, reward)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                achievement.id, achievement.name, achievement.description,
                achievement.icon, achievement.condition, json.dumps(achievement.reward)
            ))
        
        conn.commit()
        conn.close()
