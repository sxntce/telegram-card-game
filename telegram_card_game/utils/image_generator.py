# Генератор изображений для карточек
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import requests
from io import BytesIO
import os
from typing import Dict, Optional
import random

class CardImageGenerator:
    def __init__(self):
        self.card_width = 300
        self.card_height = 420
        self.corner_radius = 20
        
        # Цвета для разных редкостей
        self.rarity_colors = {
            'common': '#C0C0C0',      # Серебряный
            'rare': '#0070DD',        # Синий
            'epic': '#A335EE',        # Фиолетовый
            'legendary': '#FFD700'    # Золотой
        }
        
        # Цвета для разных типов
        self.type_colors = {
            'minion': '#8B4513',      # Коричневый
            'spell': '#4B0082',       # Индиго
            'weapon': '#B22222'       # Огненно-красный
        }
    
    def generate_card_image(self, card_data: Dict, gift_image_url: Optional[str] = None) -> Image.Image:
        """Генерация изображения карточки"""
        # Создаем базовое изображение
        card_img = Image.new('RGBA', (self.card_width, self.card_height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(card_img)
        
        # Получаем цвета
        rarity_color = self.rarity_colors.get(card_data['rarity'], '#C0C0C0')
        type_color = self.type_colors.get(card_data['card_type'], '#8B4513')
        
        # Рисуем фон карточки
        self._draw_card_background(draw, rarity_color)
        
        # Рисуем рамку
        self._draw_card_border(draw, rarity_color)
        
        # Загружаем и размещаем изображение подарка
        if gift_image_url:
            self._add_gift_image(card_img, gift_image_url)
        else:
            self._draw_placeholder_image(draw, card_data)
        
        # Рисуем название карточки
        self._draw_card_name(draw, card_data['name'], rarity_color)
        
        # Рисуем характеристики
        self._draw_card_stats(draw, card_data)
        
        # Рисуем тип карточки
        self._draw_card_type(draw, card_data['card_type'], type_color)
        
        # Рисуем описание
        self._draw_card_description(draw, card_data['description'])
        
        # Добавляем эффекты редкости
        self._add_rarity_effects(card_img, card_data['rarity'])
        
        return card_img
    
    def _draw_card_background(self, draw: ImageDraw.Draw, rarity_color: str):
        """Рисуем фон карточки"""
        # Градиентный фон
        for y in range(self.card_height):
            alpha = int(255 * (1 - y / self.card_height * 0.3))
            color = (*self._hex_to_rgb(rarity_color), alpha)
            draw.rectangle([0, y, self.card_width, y+1], fill=color)
    
    def _draw_card_border(self, draw: ImageDraw.Draw, rarity_color: str):
        """Рисуем рамку карточки"""
        # Внешняя рамка
        draw.rounded_rectangle(
            [2, 2, self.card_width-2, self.card_height-2],
            radius=self.corner_radius,
            outline=rarity_color,
            width=4
        )
        
        # Внутренняя рамка
        draw.rounded_rectangle(
            [6, 6, self.card_width-6, self.card_height-6],
            radius=self.corner_radius-4,
            outline=(255, 255, 255, 200),
            width=2
        )
    
    def _add_gift_image(self, card_img: Image.Image, image_url: str):
        """Добавляем изображение подарка"""
        try:
            # Загружаем изображение
            response = requests.get(image_url, timeout=10)
            gift_img = Image.open(BytesIO(response.content))
            
            # Изменяем размер и обрезаем
            gift_img = self._resize_and_crop(gift_img, 200, 150)
            
            # Размещаем по центру
            x = (self.card_width - 200) // 2
            y = 50
            card_img.paste(gift_img, (x, y), gift_img if gift_img.mode == 'RGBA' else None)
            
        except Exception as e:
            print(f"Ошибка загрузки изображения: {e}")
            # Рисуем заглушку
            draw = ImageDraw.Draw(card_img)
            self._draw_placeholder_image(draw, {'card_type': 'minion'})
    
    def _draw_placeholder_image(self, draw: ImageDraw.Draw, card_data: Dict):
        """Рисуем заглушку изображения"""
        x = (self.card_width - 200) // 2
        y = 50
        w, h = 200, 150
        
        # Фон для изображения
        draw.rounded_rectangle([x, y, x+w, y+h], radius=10, fill=(50, 50, 50, 180))
        
        # Иконка типа
        type_icons = {
            'minion': '👹',
            'spell': '✨',
            'weapon': '⚔️'
        }
        
        icon = type_icons.get(card_data['card_type'], '❓')
        
        # Рисуем иконку (упрощенно)
        draw.text((x + w//2 - 20, y + h//2 - 20), icon, fill=(255, 255, 255), font_size=40)
    
    def _draw_card_name(self, draw: ImageDraw.Draw, name: str, rarity_color: str):
        """Рисуем название карточки"""
        # Фон для названия
        draw.rectangle([10, 10, self.card_width-10, 40], fill=(0, 0, 0, 150))
        
        # Название
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
        
        # Обрезаем длинное название
        display_name = name[:20] + "..." if len(name) > 20 else name
        
        draw.text((15, 15), display_name, fill=rarity_color, font=font)
    
    def _draw_card_stats(self, draw: ImageDraw.Draw, card_data: Dict):
        """Рисуем характеристики карточки"""
        # Мана (левый верхний угол)
        mana_x, mana_y = 15, 45
        self._draw_stat_circle(draw, mana_x, mana_y, card_data['mana_cost'], '#4A90E2')
        
        # Атака (левый нижний угол)
        attack_x, attack_y = 15, self.card_height - 45
        self._draw_stat_circle(draw, attack_x, attack_y, card_data['attack'], '#E74C3C')
        
        # Здоровье (правый нижний угол)
        health_x, health_y = self.card_width - 35, self.card_height - 45
        self._draw_stat_circle(draw, health_x, health_y, card_data['health'], '#27AE60')
    
    def _draw_stat_circle(self, draw: ImageDraw.Draw, x: int, y: int, value: int, color: str):
        """Рисуем круг с характеристикой"""
        radius = 15
        
        # Фон круга
        draw.ellipse([x-radius, y-radius, x+radius, y+radius], fill=color)
        
        # Белая рамка
        draw.ellipse([x-radius+2, y-radius+2, x+radius-2, y+radius-2], outline=(255, 255, 255), width=2)
        
        # Текст
        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except:
            font = ImageFont.load_default()
        
        text = str(value)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        text_x = x - text_width // 2
        text_y = y - text_height // 2
        
        draw.text((text_x, text_y), text, fill=(255, 255, 255), font=font)
    
    def _draw_card_type(self, draw: ImageDraw.Draw, card_type: str, type_color: str):
        """Рисуем тип карточки"""
        type_names = {
            'minion': 'Существо',
            'spell': 'Заклинание',
            'weapon': 'Оружие'
        }
        
        type_name = type_names.get(card_type, card_type)
        
        # Фон для типа
        draw.rectangle([10, self.card_height-30, self.card_width-10, self.card_height-10], fill=(0, 0, 0, 150))
        
        try:
            font = ImageFont.truetype("arial.ttf", 12)
        except:
            font = ImageFont.load_default()
        
        draw.text((15, self.card_height-25), type_name, fill=type_color, font=font)
    
    def _draw_card_description(self, draw: ImageDraw.Draw, description: str):
        """Рисуем описание карточки"""
        if not description:
            return
        
        # Обрезаем длинное описание
        max_length = 60
        display_desc = description[:max_length] + "..." if len(description) > max_length else description
        
        try:
            font = ImageFont.truetype("arial.ttf", 10)
        except:
            font = ImageFont.load_default()
        
        # Фон для описания
        draw.rectangle([10, 220, self.card_width-10, 280], fill=(0, 0, 0, 100))
        
        # Разбиваем текст на строки
        words = display_desc.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] < self.card_width - 30:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Рисуем строки
        y = 225
        for line in lines[:4]:  # Максимум 4 строки
            draw.text((15, y), line, fill=(255, 255, 255), font=font)
            y += 15
    
    def _add_rarity_effects(self, card_img: Image.Image, rarity: str):
        """Добавляем эффекты редкости"""
        if rarity == 'legendary':
            # Золотое свечение
            self._add_glow_effect(card_img, (255, 215, 0, 100))
        elif rarity == 'epic':
            # Фиолетовое свечение
            self._add_glow_effect(card_img, (163, 53, 238, 80))
        elif rarity == 'rare':
            # Синее свечение
            self._add_glow_effect(card_img, (0, 112, 221, 60))
    
    def _add_glow_effect(self, card_img: Image.Image, glow_color: tuple):
        """Добавляем эффект свечения"""
        # Создаем слой свечения
        glow = Image.new('RGBA', card_img.size, (0, 0, 0, 0))
        glow_draw = ImageDraw.Draw(glow)
        
        # Рисуем свечение
        glow_draw.rounded_rectangle(
            [0, 0, self.card_width, self.card_height],
            radius=self.corner_radius,
            fill=glow_color
        )
        
        # Применяем размытие
        glow = glow.filter(ImageFilter.GaussianBlur(radius=3))
        
        # Накладываем на карточку
        card_img = Image.alpha_composite(card_img, glow)
        return card_img
    
    def _resize_and_crop(self, img: Image.Image, target_width: int, target_height: int) -> Image.Image:
        """Изменяем размер и обрезаем изображение"""
        # Вычисляем соотношение сторон
        img_ratio = img.width / img.height
        target_ratio = target_width / target_height
        
        if img_ratio > target_ratio:
            # Изображение шире, обрезаем по ширине
            new_height = target_height
            new_width = int(target_height * img_ratio)
        else:
            # Изображение выше, обрезаем по высоте
            new_width = target_width
            new_height = int(target_width / img_ratio)
        
        # Изменяем размер
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Обрезаем по центру
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        right = left + target_width
        bottom = top + target_height
        
        return img.crop((left, top, right, bottom))
    
    def _hex_to_rgb(self, hex_color: str) -> tuple:
        """Конвертируем hex в RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def generate_game_field_image(self, game_state: Dict) -> Image.Image:
        """Генерация изображения игрового поля"""
        field_width = 800
        field_height = 600
        
        field_img = Image.new('RGBA', (field_width, field_height), (34, 139, 34, 255))
        draw = ImageDraw.Draw(field_img)
        
        # Рисуем игровое поле
        self._draw_game_background(draw, field_width, field_height)
        
        # Рисуем карты игроков
        self._draw_player_cards(draw, game_state, field_width, field_height)
        
        # Рисуем информацию о здоровье и мане
        self._draw_game_info(draw, game_state, field_width, field_height)
        
        return field_img
    
    def _draw_game_background(self, draw: ImageDraw.Draw, width: int, height: int):
        """Рисуем фон игрового поля"""
        # Градиентный фон
        for y in range(height):
            alpha = int(255 * (0.8 + 0.2 * (y / height)))
            color = (0, int(100 + 50 * (y / height)), 0, alpha)
            draw.rectangle([0, y, width, y+1], fill=color)
        
        # Разделительная линия
        draw.line([0, height//2, width, height//2], fill=(255, 255, 255, 200), width=3)
    
    def _draw_player_cards(self, draw: ImageDraw.Draw, game_state: Dict, width: int, height: int):
        """Рисуем карты игроков на поле"""
        # Карты игрока 1 (нижняя половина)
        player1_field = game_state.get('player1_field', [])
        card_width = 80
        card_height = 120
        start_x = (width - len(player1_field) * (card_width + 10)) // 2
        
        for i, card in enumerate(player1_field):
            x = start_x + i * (card_width + 10)
            y = height - 150
            
            # Рисуем карту
            draw.rounded_rectangle([x, y, x+card_width, y+card_height], radius=10, fill=(200, 200, 200))
            draw.rounded_rectangle([x+2, y+2, x+card_width-2, y+card_height-2], radius=8, outline=(0, 0, 0), width=2)
            
            # Название карты
            draw.text((x+5, y+5), card['name'][:10], fill=(0, 0, 0), font_size=10)
            
            # Характеристики
            draw.text((x+5, y+card_height-20), f"⚔️{card['attack']}", fill=(255, 0, 0), font_size=12)
            draw.text((x+card_width-25, y+card_height-20), f"❤️{card['health']}", fill=(0, 255, 0), font_size=12)
        
        # Карты игрока 2 (верхняя половина)
        player2_field = game_state.get('player2_field', [])
        start_x = (width - len(player2_field) * (card_width + 10)) // 2
        
        for i, card in enumerate(player2_field):
            x = start_x + i * (card_width + 10)
            y = 30
            
            # Рисуем карту
            draw.rounded_rectangle([x, y, x+card_width, y+card_height], radius=10, fill=(200, 200, 200))
            draw.rounded_rectangle([x+2, y+2, x+card_width-2, y+card_height-2], radius=8, outline=(0, 0, 0), width=2)
            
            # Название карты
            draw.text((x+5, y+5), card['name'][:10], fill=(0, 0, 0), font_size=10)
            
            # Характеристики
            draw.text((x+5, y+card_height-20), f"⚔️{card['attack']}", fill=(255, 0, 0), font_size=12)
            draw.text((x+card_width-25, y+card_height-20), f"❤️{card['health']}", fill=(0, 255, 0), font_size=12)
    
    def _draw_game_info(self, draw: ImageDraw.Draw, game_state: Dict, width: int, height: int):
        """Рисуем информацию об игре"""
        # Здоровье игроков
        player1_health = game_state.get('player1_health', 30)
        player2_health = game_state.get('player2_health', 30)
        
        # Мана игроков
        player1_mana = game_state.get('player1_mana', 1)
        player2_mana = game_state.get('player2_mana', 1)
        
        # Игрок 1 (снизу)
        draw.text((20, height-30), f"❤️ {player1_health}", fill=(255, 0, 0), font_size=20)
        draw.text((120, height-30), f"💰 {player1_mana}", fill=(255, 215, 0), font_size=20)
        
        # Игрок 2 (сверху)
        draw.text((20, 10), f"❤️ {player2_health}", fill=(255, 0, 0), font_size=20)
        draw.text((120, 10), f"💰 {player2_mana}", fill=(255, 215, 0), font_size=20)
        
        # Текущий ход
        current_turn = game_state.get('current_turn', 1)
        draw.text((width//2-50, height//2-10), f"Ход {current_turn}", fill=(255, 255, 255), font_size=16)
