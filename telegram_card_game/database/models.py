# Модели базы данных
import sqlite3
import json
from typing import List, Dict, Optional, Any
from datetime import datetime
import os

class Database:
    """Класс для работы с базой данных"""
    
    def __init__(self, db_path: str = "game.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Инициализация базы данных"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Таблица пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                level INTEGER DEFAULT 1,
                experience INTEGER DEFAULT 0,
                gold INTEGER DEFAULT 100,
                rating INTEGER DEFAULT 1000,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_active TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица карточек (привязанных к Telegram подаркам)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                gift_id TEXT UNIQUE,
                card_name TEXT,
                card_type TEXT,
                rarity TEXT,
                mana_cost INTEGER,
                attack INTEGER,
                health INTEGER,
                description TEXT,
                image_url TEXT,
                original_owner_id INTEGER,
                current_owner_id INTEGER,
                is_available BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id),
                FOREIGN KEY (original_owner_id) REFERENCES users (user_id),
                FOREIGN KEY (current_owner_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица игровых сессий
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_sessions (
                session_id INTEGER PRIMARY KEY,
                player1_id INTEGER,
                player2_id INTEGER,
                status TEXT DEFAULT 'waiting',
                winner_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ended_at TIMESTAMP,
                FOREIGN KEY (player1_id) REFERENCES users (user_id),
                FOREIGN KEY (player2_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица достижений
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                achievement_name TEXT,
                unlocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица статистики пользователей
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                user_id INTEGER PRIMARY KEY,
                games_played INTEGER DEFAULT 0,
                games_won INTEGER DEFAULT 0,
                cards_collected INTEGER DEFAULT 0,
                legendary_cards INTEGER DEFAULT 0,
                total_damage_dealt INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица торговой площадки
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS marketplace (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER,
                card_id INTEGER,
                price INTEGER,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                sold_at TIMESTAMP,
                buyer_id INTEGER,
                FOREIGN KEY (seller_id) REFERENCES users (user_id),
                FOREIGN KEY (card_id) REFERENCES cards (id),
                FOREIGN KEY (buyer_id) REFERENCES users (user_id)
            )
        ''')
        
        # Таблица передачи подарков между пользователями
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gift_transfers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gift_id TEXT,
                from_user_id INTEGER,
                to_user_id INTEGER,
                transfer_type TEXT, -- 'sale', 'trade', 'gift'
                price INTEGER,
                status TEXT DEFAULT 'pending', -- 'pending', 'completed', 'cancelled'
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                completed_at TIMESTAMP,
                FOREIGN KEY (from_user_id) REFERENCES users (user_id),
                FOREIGN KEY (to_user_id) REFERENCES users (user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_id: int, username: str, first_name: str, last_name: str = ""):
        """Добавление пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
            VALUES (?, ?, ?, ?)
        ''', (user_id, username, first_name, last_name))
        
        # Добавляем начальную статистику
        cursor.execute('''
            INSERT OR IGNORE INTO user_stats (user_id) VALUES (?)
        ''', (user_id,))
        
        conn.commit()
        conn.close()
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """Получение пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result:
            return {
                'user_id': result[0],
                'username': result[1],
                'first_name': result[2],
                'last_name': result[3],
                'level': result[4],
                'experience': result[5],
                'gold': result[6],
                'rating': result[7],
                'created_at': result[8],
                'last_active': result[9]
            }
        return None
    
    def update_user(self, user_id: int, **kwargs):
        """Обновление данных пользователя"""
        if not kwargs:
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        set_clause = ', '.join([f"{key} = ?" for key in kwargs.keys()])
        values = list(kwargs.values()) + [user_id]
        
        cursor.execute(f'UPDATE users SET {set_clause} WHERE user_id = ?', values)
        
        conn.commit()
        conn.close()
    
    def add_card(self, user_id: int, gift_id: str, card_data: Dict):
        """Добавление карточки, привязанной к Telegram подарку"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO cards 
            (user_id, gift_id, card_name, card_type, rarity, mana_cost, attack, health, description, image_url, original_owner_id, current_owner_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            user_id, gift_id, card_data['name'], card_data['card_type'],
            card_data['rarity'], card_data['mana_cost'], card_data['attack'],
            card_data['health'], card_data['description'], card_data.get('image_url', ''),
            user_id, user_id  # Изначальный и текущий владелец - один и тот же
        ))
        
        conn.commit()
        conn.close()
    
    def get_user_cards(self, user_id: int) -> List[Dict]:
        """Получение карточек пользователя (только те, которыми он владеет)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM cards 
            WHERE current_owner_id = ? AND is_available = TRUE
            ORDER BY created_at DESC
        ''', (user_id,))
        results = cursor.fetchall()
        
        conn.close()
        
        cards = []
        for result in results:
            cards.append({
                'id': result[0],
                'user_id': result[1],
                'gift_id': result[2],
                'card_name': result[3],
                'card_type': result[4],
                'rarity': result[5],
                'mana_cost': result[6],
                'attack': result[7],
                'health': result[8],
                'description': result[9],
                'image_url': result[10],
                'original_owner_id': result[11],
                'current_owner_id': result[12],
                'is_available': result[13],
                'created_at': result[14]
            })
        
        return cards
    
    def get_card(self, card_id: int) -> Optional[Dict]:
        """Получение карточки по ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM cards WHERE id = ?', (card_id,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result:
            return {
                'id': result[0],
                'user_id': result[1],
                'gift_id': result[2],
                'card_name': result[3],
                'card_type': result[4],
                'rarity': result[5],
                'mana_cost': result[6],
                'attack': result[7],
                'health': result[8],
                'description': result[9],
                'image_url': result[10],
                'nft_token_id': result[11],
                'created_at': result[12]
            }
        return None
    
    def add_achievement(self, user_id: int, achievement_name: str):
        """Добавление достижения"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR IGNORE INTO achievements (user_id, achievement_name)
            VALUES (?, ?)
        ''', (user_id, achievement_name))
        
        conn.commit()
        conn.close()
    
    def get_user_achievements(self, user_id: int) -> List[Dict]:
        """Получение достижений пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT achievement_name, unlocked_at 
            FROM achievements 
            WHERE user_id = ? 
            ORDER BY unlocked_at DESC
        ''', (user_id,))
        results = cursor.fetchall()
        
        conn.close()
        
        achievements = []
        for result in results:
            achievements.append({
                'name': result[0],
                'unlocked_at': result[1]
            })
        
        return achievements
    
    def update_user_stats(self, user_id: int, stat_name: str, value: int):
        """Обновление статистики пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Проверяем, существует ли запись
        cursor.execute('SELECT user_id FROM user_stats WHERE user_id = ?', (user_id,))
        if not cursor.fetchone():
            cursor.execute('INSERT INTO user_stats (user_id) VALUES (?)', (user_id,))
        
        cursor.execute(f'UPDATE user_stats SET {stat_name} = {stat_name} + ? WHERE user_id = ?', (value, user_id))
        
        conn.commit()
        conn.close()
    
    def get_user_stats(self, user_id: int) -> Dict:
        """Получение статистики пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM user_stats WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result:
            return {
                'user_id': result[0],
                'games_played': result[1],
                'games_won': result[2],
                'cards_collected': result[3],
                'legendary_cards': result[4],
                'total_damage_dealt': result[5]
            }
        return {
            'user_id': user_id,
            'games_played': 0,
            'games_won': 0,
            'cards_collected': 0,
            'legendary_cards': 0,
            'total_damage_dealt': 0
        }
    
    def add_marketplace_listing(self, seller_id: int, card_id: int, price: int):
        """Добавление карточки на торговую площадку"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO marketplace (seller_id, card_id, price)
            VALUES (?, ?, ?)
        ''', (seller_id, card_id, price))
        
        conn.commit()
        conn.close()
    
    def get_marketplace_listings(self, limit: int = 20) -> List[Dict]:
        """Получение списка карточек на торговой площадке"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT m.*, c.card_name, c.card_type, c.rarity, c.mana_cost, c.attack, c.health
            FROM marketplace m
            JOIN cards c ON m.card_id = c.id
            WHERE m.status = 'active'
            ORDER BY m.created_at DESC
            LIMIT ?
        ''', (limit,))
        results = cursor.fetchall()
        
        conn.close()
        
        listings = []
        for result in results:
            listings.append({
                'id': result[0],
                'seller_id': result[1],
                'card_id': result[2],
                'price': result[3],
                'status': result[4],
                'created_at': result[5],
                'sold_at': result[6],
                'buyer_id': result[7],
                'card_name': result[8],
                'card_type': result[9],
                'rarity': result[10],
                'mana_cost': result[11],
                'attack': result[12],
                'health': result[13]
            })
        
        return listings
    
    def transfer_gift_card(self, gift_id: str, from_user_id: int, to_user_id: int, transfer_type: str = 'sale', price: int = 0) -> bool:
        """Передача карточки (подарка) другому пользователю"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Проверяем, что карточка принадлежит отправителю
            cursor.execute('''
                SELECT id, current_owner_id FROM cards 
                WHERE gift_id = ? AND current_owner_id = ?
            ''', (gift_id, from_user_id))
            
            result = cursor.fetchone()
            if not result:
                return False
            
            card_id = result[0]
            
            # Обновляем владельца карточки
            cursor.execute('''
                UPDATE cards 
                SET current_owner_id = ?, user_id = ?
                WHERE gift_id = ?
            ''', (to_user_id, to_user_id, gift_id))
            
            # Записываем передачу
            cursor.execute('''
                INSERT INTO gift_transfers 
                (gift_id, from_user_id, to_user_id, transfer_type, price, status)
                VALUES (?, ?, ?, ?, ?, 'completed')
            ''', (gift_id, from_user_id, to_user_id, transfer_type, price))
            
            conn.commit()
            return True
            
        except Exception as e:
            conn.rollback()
            return False
        finally:
            conn.close()
    
    def get_gift_transfer_history(self, user_id: int) -> List[Dict]:
        """Получение истории передачи подарков пользователя"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT gt.*, c.card_name, c.rarity, c.card_type
            FROM gift_transfers gt
            JOIN cards c ON gt.gift_id = c.gift_id
            WHERE gt.from_user_id = ? OR gt.to_user_id = ?
            ORDER BY gt.created_at DESC
        ''', (user_id, user_id))
        
        results = cursor.fetchall()
        conn.close()
        
        transfers = []
        for result in results:
            transfers.append({
                'id': result[0],
                'gift_id': result[1],
                'from_user_id': result[2],
                'to_user_id': result[3],
                'transfer_type': result[4],
                'price': result[5],
                'status': result[6],
                'created_at': result[7],
                'completed_at': result[8],
                'card_name': result[9],
                'rarity': result[10],
                'card_type': result[11]
            })
        
        return transfers
    
    def get_available_gifts_for_sale(self, user_id: int) -> List[Dict]:
        """Получение подарков пользователя, доступных для продажи"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM cards 
            WHERE current_owner_id = ? AND is_available = TRUE
            AND gift_id NOT IN (
                SELECT gift_id FROM marketplace 
                WHERE status = 'active'
            )
            ORDER BY created_at DESC
        ''', (user_id,))
        
        results = cursor.fetchall()
        conn.close()
        
        cards = []
        for result in results:
            cards.append({
                'id': result[0],
                'user_id': result[1],
                'gift_id': result[2],
                'card_name': result[3],
                'card_type': result[4],
                'rarity': result[5],
                'mana_cost': result[6],
                'attack': result[7],
                'health': result[8],
                'description': result[9],
                'image_url': result[10],
                'original_owner_id': result[11],
                'current_owner_id': result[12],
                'is_available': result[13],
                'created_at': result[14]
            })
        
        return cards
