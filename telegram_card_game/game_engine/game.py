# Игровая механика
import random
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from config import MAX_MANA, STARTING_HEALTH, STARTING_MANA

class GameSession:
    def __init__(self, player1_id: int, player2_id: int, session_id: int = None):
        self.session_id = session_id or random.randint(1000, 9999)
        self.player1_id = player1_id
        self.player2_id = player2_id
        
        # Игровые характеристики
        self.player1_health = STARTING_HEALTH
        self.player2_health = STARTING_HEALTH
        self.player1_mana = STARTING_MANA
        self.player2_mana = STARTING_MANA
        self.current_turn = 1
        self.current_player = player1_id
        
        # Игровые поля
        self.player1_field = []  # Существа на поле
        self.player2_field = []
        self.player1_hand = []   # Карты в руке
        self.player2_hand = []
        
        # Статус игры
        self.status = 'waiting'  # waiting, active, finished
        self.winner = None
        
        # История ходов
        self.turn_history = []
    
    def start_game(self, player1_deck: List[Dict], player2_deck: List[Dict]):
        """Начало игры"""
        self.status = 'active'
        
        # Сохраняем колоды
        self.player1_deck = player1_deck.copy()
        self.player2_deck = player2_deck.copy()
        
        # Раздаем начальные карты
        self.player1_hand = self._draw_initial_cards(player1_deck)
        self.player2_hand = self._draw_initial_cards(player2_deck)
        
        # Первый игрок ходит первым
        self.current_player = self.player1_id
        self._add_turn_to_history("Игра началась!")
    
    def _draw_initial_cards(self, deck: List[Dict]) -> List[Dict]:
        """Раздача начальных карт"""
        # Берем 3-4 случайные карты из колоды
        return random.sample(deck, min(4, len(deck)))
    
    def play_card(self, player_id: int, card: Dict, target: Optional[Dict] = None) -> Dict:
        """Игра карты"""
        if not self._can_play_card(player_id, card):
            return {'success': False, 'message': 'Нельзя сыграть эту карту'}
        
        # Проверяем, чей ход
        if player_id != self.current_player:
            return {'success': False, 'message': 'Не ваш ход'}
        
        # Тратим ману
        if player_id == self.player1_id:
            self.player1_mana -= card['mana_cost']
            hand = self.player1_hand
            field = self.player1_field
        else:
            self.player2_mana -= card['mana_cost']
            hand = self.player2_hand
            field = self.player2_field
        
        # Убираем карту из руки
        hand.remove(card)
        
        # Применяем эффект карты
        result = self._apply_card_effect(card, player_id, target)
        
        # Добавляем в историю
        self._add_turn_to_history(f"Игрок {player_id} сыграл {card['name']}")
        
        return result
    
    def _can_play_card(self, player_id: int, card: Dict) -> bool:
        """Проверка возможности сыграть карту"""
        # Проверяем ману
        if player_id == self.player1_id:
            if self.player1_mana < card['mana_cost']:
                return False
        else:
            if self.player2_mana < card['mana_cost']:
                return False
        
        # Проверяем, есть ли карта в руке
        if player_id == self.player1_id:
            if card not in self.player1_hand:
                return False
        else:
            if card not in self.player2_hand:
                return False
        
        # Проверяем, что это ход игрока
        if player_id != self.current_player:
            return False
        
        return True
    
    def _apply_card_effect(self, card: Dict, player_id: int, target: Optional[Dict]) -> Dict:
        """Применение эффекта карты"""
        if card['card_type'] == 'minion':
            # Размещаем существо на поле
            if player_id == self.player1_id:
                self.player1_field.append(card)
            else:
                self.player2_field.append(card)
            
            return {'success': True, 'message': f'Существо {card["name"]} введено в бой!'}
        
        elif card['card_type'] == 'spell':
            # Применяем заклинание
            return self._apply_spell_effect(card, player_id, target)
        
        elif card['card_type'] == 'weapon':
            # Экипируем оружие
            return {'success': True, 'message': f'Оружие {card["name"]} экипировано!'}
        
        return {'success': True, 'message': 'Карта сыграна'}
    
    def _apply_spell_effect(self, card: Dict, player_id: int, target: Optional[Dict]) -> Dict:
        """Применение эффекта заклинания"""
        # Простая реализация - наносим урон
        damage = card.get('attack', 1)
        
        if player_id == self.player1_id:
            self.player2_health -= damage
            target_player = self.player2_id
        else:
            self.player1_health -= damage
            target_player = self.player1_id
        
        # Проверяем победу
        if self.player1_health <= 0:
            self.winner = self.player2_id
            self.status = 'finished'
        elif self.player2_health <= 0:
            self.winner = self.player1_id
            self.status = 'finished'
        
        return {
            'success': True, 
            'message': f'Заклинание нанесло {damage} урона игроку {target_player}',
            'damage': damage
        }
    
    def attack_with_minion(self, attacker: Dict, target_player_id: int, target_minion: Optional[Dict] = None) -> Dict:
        """Атака существом"""
        # Определяем, чье это существо
        attacker_player_id = None
        if attacker in self.player1_field:
            attacker_player_id = self.player1_id
        elif attacker in self.player2_field:
            attacker_player_id = self.player2_id
        else:
            return {'success': False, 'message': 'Существо не найдено на поле'}
        
        # Проверяем, что это ход владельца существа
        if attacker_player_id != self.current_player:
            return {'success': False, 'message': 'Не ваш ход'}
        
        if target_minion:
            # Атака по существу
            return self._minion_vs_minion(attacker, target_minion, target_player_id)
        else:
            # Атака по герою
            return self._minion_vs_hero(attacker, target_player_id)
    
    def _minion_vs_minion(self, attacker: Dict, target: Dict, target_player_id: int) -> Dict:
        """Бой существо против существа"""
        attacker_damage = attacker['attack']
        target_damage = target['attack']
        
        # Наносим урон
        attacker['health'] -= target_damage
        target['health'] -= attacker_damage
        
        # Убираем мертвых существ
        if attacker['health'] <= 0:
            if attacker in self.player1_field:
                self.player1_field.remove(attacker)
            else:
                self.player2_field.remove(attacker)
        
        if target['health'] <= 0:
            if target in self.player1_field:
                self.player1_field.remove(target)
            else:
                self.player2_field.remove(target)
        
        return {
            'success': True,
            'message': f'Существа сражаются! {attacker["name"]} наносит {attacker_damage} урона, {target["name"]} наносит {target_damage} урона'
        }
    
    def _minion_vs_hero(self, attacker: Dict, target_player_id: int) -> Dict:
        """Атака существа по герою"""
        damage = attacker['attack']
        
        if target_player_id == self.player1_id:
            self.player1_health -= damage
        else:
            self.player2_health -= damage
        
        # Проверяем победу
        if self.player1_health <= 0:
            self.winner = self.player2_id
            self.status = 'finished'
        elif self.player2_health <= 0:
            self.winner = self.player1_id
            self.status = 'finished'
        
        return {
            'success': True,
            'message': f'Существо {attacker["name"]} наносит {damage} урона герою!'
        }
    
    def end_turn(self, player_id: int) -> Dict:
        """Завершение хода"""
        if player_id != self.current_player:
            return {'success': False, 'message': 'Не ваш ход'}
        
        # Передаем ход другому игроку
        if self.current_player == self.player1_id:
            self.current_player = self.player2_id
            self.current_turn += 1
            # Восстанавливаем ману для игрока 2
            self.player2_mana = min(MAX_MANA, self.current_turn)
            # Добавляем карту в руку игрока 2
            if hasattr(self, 'player2_deck') and self.player2_deck:
                if len(self.player2_hand) < 10:  # Максимум 10 карт в руке
                    self.player2_hand.append(self.player2_deck.pop(0))
        else:
            self.current_player = self.player1_id
            # Восстанавливаем ману для игрока 1
            self.player1_mana = min(MAX_MANA, self.current_turn + 1)
            # Добавляем карту в руку игрока 1
            if hasattr(self, 'player1_deck') and self.player1_deck:
                if len(self.player1_hand) < 10:  # Максимум 10 карт в руке
                    self.player1_hand.append(self.player1_deck.pop(0))
        
        self._add_turn_to_history(f"Игрок {player_id} завершил ход")
        
        return {'success': True, 'message': 'Ход завершен'}
    
    def _add_turn_to_history(self, action: str):
        """Добавление действия в историю"""
        self.turn_history.append({
            'turn': self.current_turn,
            'player': self.current_player,
            'action': action,
            'timestamp': datetime.now().isoformat()
        })
    
    def get_game_state(self) -> Dict:
        """Получение текущего состояния игры"""
        return {
            'session_id': self.session_id,
            'player1_id': self.player1_id,
            'player2_id': self.player2_id,
            'player1_health': self.player1_health,
            'player2_health': self.player2_health,
            'player1_mana': self.player1_mana,
            'player2_mana': self.player2_mana,
            'current_turn': self.current_turn,
            'current_player': self.current_player,
            'player1_field': self.player1_field,
            'player2_field': self.player2_field,
            'player1_hand': self.player1_hand,
            'player2_hand': self.player2_hand,
            'status': self.status,
            'winner': self.winner,
            'turn_history': self.turn_history[-5:]  # Последние 5 ходов
        }

class GameManager:
    """Менеджер игровых сессий"""
    
    def __init__(self):
        self.active_games = {}  # session_id -> GameSession
        self.waiting_players = []  # Список игроков, ожидающих матч
    
    def create_game(self, player1_id: int, player2_id: int) -> GameSession:
        """Создание новой игры"""
        session = GameSession(player1_id, player2_id)
        self.active_games[session.session_id] = session
        return session
    
    def find_opponent(self, player_id: int) -> Optional[int]:
        """Поиск противника для игры"""
        if player_id in self.waiting_players:
            return None  # Уже в очереди
        
        if self.waiting_players:
            opponent_id = self.waiting_players.pop(0)
            return opponent_id
        else:
            self.waiting_players.append(player_id)
            return None
    
    def get_game(self, session_id: int) -> Optional[GameSession]:
        """Получение игры по ID"""
        return self.active_games.get(session_id)
    
    def end_game(self, session_id: int):
        """Завершение игры"""
        if session_id in self.active_games:
            del self.active_games[session_id]
