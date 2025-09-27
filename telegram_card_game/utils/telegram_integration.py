# Интеграция с Telegram API для получения подарков
import asyncio
import logging
from typing import List, Dict, Optional
from telethon import TelegramClient, events
from telethon.tl.types import User, Chat, MessageMediaPhoto, MessageMediaDocument
from telethon.tl.functions.messages import GetHistoryRequest
from telethon.tl.functions.channels import GetFullChannelRequest
import os
from config import TELEGRAM_API_ID, TELEGRAM_API_HASH

logger = logging.getLogger(__name__)

class TelegramGiftScanner:
    """Сканер подарков из Telegram"""
    
    def __init__(self):
        self.api_id = TELEGRAM_API_ID
        self.api_hash = TELEGRAM_API_HASH
        self.client = None
        
    async def initialize(self):
        """Инициализация клиента Telegram"""
        if not self.api_id or not self.api_hash:
            logger.warning("Telegram API credentials not set. Using mock data.")
            return False
            
        try:
            self.client = TelegramClient('gift_scanner', self.api_id, self.api_hash)
            await self.client.start()
            logger.info("Telegram client initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Telegram client: {e}")
            return False
    
    async def scan_user_gifts(self, user_id: int) -> List[Dict]:
        """Сканирование подарков пользователя"""
        if not self.client:
            return self._get_mock_gifts(user_id)
        
        try:
            # Получаем информацию о пользователе
            user = await self.client.get_entity(user_id)
            
            # Сканируем чаты пользователя на предмет подарков
            gifts = []
            
            # Сканируем личные сообщения
            async for dialog in self.client.iter_dialogs():
                if dialog.is_user:
                    try:
                        chat_gifts = await self._scan_chat_for_gifts(dialog.id)
                        gifts.extend(chat_gifts)
                    except Exception as e:
                        logger.warning(f"Error scanning chat {dialog.id}: {e}")
                        continue
            
            # Сканируем каналы и группы
            async for dialog in self.client.iter_dialogs():
                if dialog.is_channel or dialog.is_group:
                    try:
                        chat_gifts = await self._scan_chat_for_gifts(dialog.id)
                        gifts.extend(chat_gifts)
                    except Exception as e:
                        logger.warning(f"Error scanning chat {dialog.id}: {e}")
                        continue
            
            return gifts
            
        except Exception as e:
            logger.error(f"Error scanning gifts for user {user_id}: {e}")
            return self._get_mock_gifts(user_id)
    
    async def _scan_chat_for_gifts(self, chat_id: int) -> List[Dict]:
        """Сканирование чата на предмет подарков"""
        gifts = []
        
        try:
            # Получаем последние сообщения
            messages = await self.client.get_messages(chat_id, limit=100)
            
            for message in messages:
                if message.media:
                    gift = await self._extract_gift_from_message(message)
                    if gift:
                        gifts.append(gift)
                        
        except Exception as e:
            logger.warning(f"Error scanning chat {chat_id}: {e}")
        
        return gifts
    
    async def _extract_gift_from_message(self, message) -> Optional[Dict]:
        """Извлечение информации о подарке из сообщения"""
        try:
            # Проверяем, является ли сообщение подарком
            if not self._is_gift_message(message):
                return None
            
            gift_data = {
                'gift_id': f"gift_{message.id}_{message.chat_id}",
                'name': self._extract_gift_name(message),
                'description': self._extract_gift_description(message),
                'image_url': await self._extract_gift_image(message),
                'sender_id': message.sender_id if message.sender_id else None,
                'chat_id': message.chat_id,
                'message_id': message.id,
                'date': message.date.isoformat() if message.date else None
            }
            
            return gift_data
            
        except Exception as e:
            logger.warning(f"Error extracting gift from message {message.id}: {e}")
            return None
    
    def _is_gift_message(self, message) -> bool:
        """Проверка, является ли сообщение подарком"""
        if not message.text:
            return False
        
        text_lower = message.text.lower()
        
        # Ключевые слова, указывающие на подарок
        gift_keywords = [
            'подарок', 'gift', 'подарил', 'подарила', 'подарили',
            'сюрприз', 'surprise', 'поздравляю', 'congratulations',
            'для тебя', 'for you', 'в подарок', 'as a gift',
            '🎁', '🎉', '🎊', '💝', '🎀', '🎈'
        ]
        
        # Проверяем наличие ключевых слов или эмодзи подарков
        has_gift_keywords = any(keyword in text_lower for keyword in gift_keywords)
        
        # Также проверяем наличие медиа (изображения, стикеры, анимации)
        has_media = message.media is not None
        
        return has_gift_keywords or has_media
    
    def _extract_gift_name(self, message) -> str:
        """Извлечение названия подарка из сообщения"""
        text = message.text or ""
        
        # Пытаемся найти название подарка в тексте
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and not line.startswith(('подарок', 'gift', 'для', 'for')):
                # Убираем эмодзи и лишние символы
                import re
                clean_line = re.sub(r'[^\w\s\-]', '', line)
                if len(clean_line) > 2:
                    return clean_line[:50]  # Ограничиваем длину
        
        # Если не нашли, используем первые слова
        words = text.split()[:3]
        return ' '.join(words) if words else "Неизвестный подарок"
    
    def _extract_gift_description(self, message) -> str:
        """Извлечение описания подарка"""
        text = message.text or ""
        
        # Берем весь текст как описание, но ограничиваем длину
        if len(text) > 200:
            text = text[:200] + "..."
        
        return text
    
    async def _extract_gift_image(self, message) -> Optional[str]:
        """Извлечение изображения подарка"""
        if not message.media:
            return None
        
        try:
            if isinstance(message.media, MessageMediaPhoto):
                # Получаем файл изображения
                photo = await self.client.download_media(message.media, file='temp/')
                if photo:
                    # В реальном проекте здесь бы загружали на сервер
                    return f"temp/{photo}"
            
            elif isinstance(message.media, MessageMediaDocument):
                # Проверяем, является ли документ изображением
                if message.media.document.mime_type.startswith('image/'):
                    # Получаем файл изображения
                    doc = await self.client.download_media(message.media, file='temp/')
                    if doc:
                        return f"temp/{doc}"
        
        except Exception as e:
            logger.warning(f"Error extracting image from message {message.id}: {e}")
        
        return None
    
    def _get_mock_gifts(self, user_id: int) -> List[Dict]:
        """Возвращает тестовые подарки, если API недоступен"""
        return [
            {
                'gift_id': f'mock_gift_{user_id}_1',
                'name': 'Золотой дракон',
                'description': 'Редкий золотой дракон с магическими способностями',
                'image_url': None,
                'sender_id': None,
                'chat_id': None,
                'message_id': None,
                'date': None
            },
            {
                'gift_id': f'mock_gift_{user_id}_2',
                'name': 'Огненный меч',
                'description': 'Пламенный меч воина',
                'image_url': None,
                'sender_id': None,
                'chat_id': None,
                'message_id': None,
                'date': None
            },
            {
                'gift_id': f'mock_gift_{user_id}_3',
                'name': 'Магический кристалл',
                'description': 'Кристалл с зачарованной энергией',
                'image_url': None,
                'sender_id': None,
                'chat_id': None,
                'message_id': None,
                'date': None
            }
        ]
    
    async def close(self):
        """Закрытие клиента"""
        if self.client:
            await self.client.disconnect()

# Глобальный экземпляр сканера
gift_scanner = TelegramGiftScanner()

async def scan_user_gifts(user_id: int) -> List[Dict]:
    """Функция для сканирования подарков пользователя"""
    if not gift_scanner.client:
        await gift_scanner.initialize()
    
    return await gift_scanner.scan_user_gifts(user_id)
