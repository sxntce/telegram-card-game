# Система карточек
import random
from typing import Dict, List, Optional
from config import CARD_TYPES, RARITIES

class Card:
    def __init__(self, gift_data: Dict):
        """
        Создание карточки на основе телеграм подарка
        
        gift_data должен содержать:
        - gift_id: ID подарка
        - name: название подарка
        - image_url: ссылка на изображение
        - description: описание подарка
        """
        self.gift_id = gift_data.get('gift_id')
        self.name = gift_data.get('name', 'Неизвестная карта')
        self.image_url = gift_data.get('image_url')
        self.description = gift_data.get('description', '')
        
        # Генерируем игровые характеристики на основе подарка
        self._generate_card_stats()
    
    def _generate_card_stats(self):
        """Генерация игровых характеристик карточки"""
        # Определяем редкость на основе названия и описания
        self.rarity = self._determine_rarity()
        
        # Определяем тип карточки
        self.card_type = self._determine_card_type()
        
        # Генерируем характеристики на основе редкости
        if self.rarity == 'legendary':
            self.mana_cost = random.randint(6, 10)
            self.attack = random.randint(6, 12)
            self.health = random.randint(6, 12)
        elif self.rarity == 'epic':
            self.mana_cost = random.randint(4, 8)
            self.attack = random.randint(4, 8)
            self.health = random.randint(4, 8)
        elif self.rarity == 'rare':
            self.mana_cost = random.randint(2, 6)
            self.attack = random.randint(2, 6)
            self.health = random.randint(2, 6)
        else:  # common
            self.mana_cost = random.randint(1, 4)
            self.attack = random.randint(1, 4)
            self.health = random.randint(1, 4)
        
        # Добавляем уникальные способности
        self.abilities = self._generate_abilities()
    
    def _determine_rarity(self) -> str:
        """Определение редкости на основе названия и описания"""
        name_lower = self.name.lower()
        desc_lower = self.description.lower()
        
        # Ключевые слова для определения редкости
        legendary_words = ['золотой', 'золото', 'драгоценный', 'редкий', 'уникальный', 'особый']
        epic_words = ['серебряный', 'серебро', 'красивый', 'стильный', 'модный']
        rare_words = ['цветной', 'яркий', 'красочный', 'интересный']
        
        if any(word in name_lower or word in desc_lower for word in legendary_words):
            return 'legendary'
        elif any(word in name_lower or word in desc_lower for word in epic_words):
            return 'epic'
        elif any(word in name_lower or word in desc_lower for word in rare_words):
            return 'rare'
        else:
            return 'common'
    
    def _determine_card_type(self) -> str:
        """Определение типа карточки"""
        name_lower = self.name.lower()
        desc_lower = self.description.lower()
        
        # Ключевые слова для определения типа
        weapon_words = ['меч', 'нож', 'оружие', 'щит', 'копье', 'лук', 'стрела']
        spell_words = ['магия', 'заклинание', 'энергия', 'сила', 'огонь', 'лед', 'молния']
        
        if any(word in name_lower or word in desc_lower for word in weapon_words):
            return 'weapon'
        elif any(word in name_lower or word in desc_lower for word in spell_words):
            return 'spell'
        else:
            return 'minion'
    
    def _generate_abilities(self) -> List[str]:
        """Генерация способностей карточки"""
        abilities = []
        
        # Базовые способности в зависимости от редкости
        if self.rarity == 'legendary':
            abilities.extend(random.sample([
                'Боевой клич: наносит 2 урона всем врагам',
                'Смертельный удар: восстанавливает 3 здоровья',
                'Броня: получает +2 к здоровью',
                'Скорость: атакует дважды за ход',
                'Магия: наносит урон по области'
            ], 2))
        elif self.rarity == 'epic':
            abilities.append(random.choice([
                'Боевой клич: наносит 1 урон врагу',
                'Смертельный удар: восстанавливает 2 здоровья',
                'Броня: получает +1 к здоровью',
                'Скорость: атакует первым'
            ]))
        
        return abilities
    
    def to_dict(self) -> Dict:
        """Преобразование карточки в словарь для базы данных"""
        return {
            'gift_id': self.gift_id,
            'name': self.name,
            'card_type': self.card_type,
            'rarity': self.rarity,
            'mana_cost': self.mana_cost,
            'attack': self.attack,
            'health': self.health,
            'description': self.description,
            'image_url': self.image_url,
            'abilities': self.abilities
        }
    
    def get_display_text(self) -> str:
        """Получение текста для отображения карточки"""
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
        
        text = f"{rarity_emoji.get(self.rarity, '⚪')} {type_emoji.get(self.card_type, '👹')} **{self.name}**\n"
        text += f"💰 {self.mana_cost} | ⚔️ {self.attack} | ❤️ {self.health}\n"
        text += f"*{self.description}*\n"
        
        if self.abilities:
            text += "\n**Способности:**\n"
            for ability in self.abilities:
                text += f"• {ability}\n"
        
        return text

class CardGenerator:
    """Генератор карточек на основе телеграм подарков"""
    
    @staticmethod
    def create_card_from_gift(gift_data: Dict) -> Card:
        """Создание карточки из данных подарка"""
        return Card(gift_data)
    
    @staticmethod
    async def scan_user_gifts(user_id: int) -> List[Dict]:
        """
        Сканирование подарков пользователя
        Использует реальную интеграцию с Telegram API
        """
        try:
            from utils.telegram_integration import scan_user_gifts as telegram_scan
            return await telegram_scan(user_id)
        except ImportError:
            # Fallback к заглушке, если интеграция недоступна
            return [
                {
                    'gift_id': f'gift_{user_id}_1',
                    'name': 'Золотой дракон',
                    'description': 'Редкий золотой дракон с магическими способностями',
                    'image_url': 'https://example.com/dragon.jpg'
                },
                {
                    'gift_id': f'gift_{user_id}_2', 
                    'name': 'Огненный меч',
                    'description': 'Пламенный меч воина',
                    'image_url': 'https://example.com/sword.jpg'
                },
                {
                    'gift_id': f'gift_{user_id}_3',
                    'name': 'Магический кристалл',
                    'description': 'Кристалл с зачарованной энергией',
                    'image_url': 'https://example.com/crystal.jpg'
                }
            ]
