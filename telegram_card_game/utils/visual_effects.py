# Визуальные эффекты и анимации
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import math
import random
from typing import List, Tuple, Dict

class VisualEffects:
    def __init__(self):
        self.effects = []
    
    def add_damage_effect(self, x: int, y: int, damage: int, color: str = "#FF0000"):
        """Добавляем эффект урона"""
        self.effects.append({
            'type': 'damage',
            'x': x,
            'y': y,
            'damage': damage,
            'color': color,
            'duration': 60,  # 60 кадров
            'frame': 0
        })
    
    def add_heal_effect(self, x: int, y: int, heal: int):
        """Добавляем эффект лечения"""
        self.effects.append({
            'type': 'heal',
            'x': x,
            'y': y,
            'heal': heal,
            'color': "#00FF00",
            'duration': 60,
            'frame': 0
        })
    
    def add_card_play_effect(self, x: int, y: int, card_name: str):
        """Добавляем эффект игры карты"""
        self.effects.append({
            'type': 'card_play',
            'x': x,
            'y': y,
            'card_name': card_name,
            'duration': 90,
            'frame': 0
        })
    
    def add_explosion_effect(self, x: int, y: int, radius: int = 50):
        """Добавляем эффект взрыва"""
        self.effects.append({
            'type': 'explosion',
            'x': x,
            'y': y,
            'radius': radius,
            'duration': 30,
            'frame': 0
        })
    
    def add_lightning_effect(self, start_x: int, start_y: int, end_x: int, end_y: int):
        """Добавляем эффект молнии"""
        self.effects.append({
            'type': 'lightning',
            'start_x': start_x,
            'start_y': start_y,
            'end_x': end_x,
            'end_y': end_y,
            'duration': 20,
            'frame': 0
        })
    
    def update_effects(self):
        """Обновляем все эффекты"""
        effects_to_remove = []
        
        for i, effect in enumerate(self.effects):
            effect['frame'] += 1
            
            if effect['frame'] >= effect['duration']:
                effects_to_remove.append(i)
        
        # Удаляем завершенные эффекты
        for i in reversed(effects_to_remove):
            self.effects.pop(i)
    
    def render_effects(self, base_image: Image.Image) -> Image.Image:
        """Отрисовываем все эффекты на изображении"""
        if not self.effects:
            return base_image
        
        result_image = base_image.copy()
        draw = ImageDraw.Draw(result_image)
        
        for effect in self.effects:
            if effect['type'] == 'damage':
                self._render_damage_effect(draw, effect)
            elif effect['type'] == 'heal':
                self._render_heal_effect(draw, effect)
            elif effect['type'] == 'card_play':
                self._render_card_play_effect(draw, effect)
            elif effect['type'] == 'explosion':
                self._render_explosion_effect(draw, effect)
            elif effect['type'] == 'lightning':
                self._render_lightning_effect(draw, effect)
        
        return result_image
    
    def _render_damage_effect(self, draw: ImageDraw.Draw, effect: Dict):
        """Отрисовываем эффект урона"""
        x, y = effect['x'], effect['y']
        damage = effect['damage']
        frame = effect['frame']
        duration = effect['duration']
        
        # Анимация подъема вверх
        offset_y = int(-frame * 2)
        alpha = int(255 * (1 - frame / duration))
        
        # Цвет урона
        color = self._hex_to_rgb(effect['color']) + (alpha,)
        
        # Рисуем число урона
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        text = f"-{damage}"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        
        draw.text((x - text_width//2, y + offset_y), text, fill=color, font=font)
        
        # Добавляем частицы
        for _ in range(3):
            particle_x = x + random.randint(-20, 20)
            particle_y = y + offset_y + random.randint(-10, 10)
            draw.ellipse([particle_x-2, particle_y-2, particle_x+2, particle_y+2], fill=color)
    
    def _render_heal_effect(self, draw: ImageDraw.Draw, effect: Dict):
        """Отрисовываем эффект лечения"""
        x, y = effect['x'], effect['y']
        heal = effect['heal']
        frame = effect['frame']
        duration = effect['duration']
        
        # Анимация подъема вверх
        offset_y = int(-frame * 2)
        alpha = int(255 * (1 - frame / duration))
        
        color = (0, 255, 0, alpha)
        
        # Рисуем число лечения
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
        
        text = f"+{heal}"
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        
        draw.text((x - text_width//2, y + offset_y), text, fill=color, font=font)
        
        # Добавляем частицы лечения
        for _ in range(5):
            particle_x = x + random.randint(-15, 15)
            particle_y = y + offset_y + random.randint(-5, 5)
            draw.ellipse([particle_x-1, particle_y-1, particle_x+1, particle_y+1], fill=color)
    
    def _render_card_play_effect(self, draw: ImageDraw.Draw, effect: Dict):
        """Отрисовываем эффект игры карты"""
        x, y = effect['x'], effect['y']
        card_name = effect['card_name']
        frame = effect['frame']
        duration = effect['duration']
        
        # Эффект появления карты
        scale = min(1.0, frame / 30)
        alpha = int(255 * min(1.0, (duration - frame) / 30))
        
        # Рисуем рамку карты
        card_width = int(200 * scale)
        card_height = int(280 * scale)
        
        draw.rounded_rectangle(
            [x - card_width//2, y - card_height//2, x + card_width//2, y + card_height//2],
            radius=int(10 * scale),
            outline=(255, 255, 255, alpha),
            width=int(3 * scale)
        )
        
        # Название карты
        try:
            font = ImageFont.truetype("arial.ttf", int(16 * scale))
        except:
            font = ImageFont.load_default()
        
        text = card_name[:15]
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        
        draw.text((x - text_width//2, y - int(20 * scale)), text, fill=(255, 255, 255, alpha), font=font)
    
    def _render_explosion_effect(self, draw: ImageDraw.Draw, effect: Dict):
        """Отрисовываем эффект взрыва"""
        x, y = effect['x'], effect['y']
        radius = effect['radius']
        frame = effect['frame']
        duration = effect['duration']
        
        # Анимация расширения взрыва
        current_radius = int(radius * frame / duration)
        alpha = int(255 * (1 - frame / duration))
        
        # Внешний круг взрыва
        draw.ellipse(
            [x - current_radius, y - current_radius, x + current_radius, y + current_radius],
            outline=(255, 100, 0, alpha),
            width=3
        )
        
        # Внутренний круг
        inner_radius = current_radius // 2
        draw.ellipse(
            [x - inner_radius, y - inner_radius, x + inner_radius, y + inner_radius],
            fill=(255, 200, 0, alpha // 2)
        )
        
        # Частицы взрыва
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(0, current_radius)
            particle_x = int(x + distance * math.cos(angle))
            particle_y = int(y + distance * math.sin(angle))
            
            draw.ellipse([particle_x-2, particle_y-2, particle_x+2, particle_y+2], fill=(255, 150, 0, alpha))
    
    def _render_lightning_effect(self, draw: ImageDraw.Draw, effect: Dict):
        """Отрисовываем эффект молнии"""
        start_x, start_y = effect['start_x'], effect['start_y']
        end_x, end_y = effect['end_x'], effect['end_y']
        frame = effect['frame']
        duration = effect['duration']
        
        alpha = int(255 * (1 - frame / duration))
        color = (255, 255, 0, alpha)  # Желтая молния
        
        # Создаем зигзагообразную линию молнии
        points = self._generate_lightning_path(start_x, start_y, end_x, end_y)
        
        # Рисуем основную линию
        for i in range(len(points) - 1):
            draw.line([points[i], points[i+1]], fill=color, width=3)
        
        # Добавляем ветки
        for i in range(0, len(points)-1, 3):
            if i + 2 < len(points):
                branch_x = points[i][0] + random.randint(-20, 20)
                branch_y = points[i][1] + random.randint(-20, 20)
                draw.line([points[i], (branch_x, branch_y)], fill=color, width=2)
    
    def _generate_lightning_path(self, start_x: int, start_y: int, end_x: int, end_y: int) -> List[Tuple[int, int]]:
        """Генерируем путь молнии"""
        points = [(start_x, start_y)]
        
        # Количество сегментов
        segments = 8
        
        for i in range(1, segments):
            t = i / segments
            
            # Базовый путь
            x = int(start_x + (end_x - start_x) * t)
            y = int(start_y + (end_y - start_y) * t)
            
            # Добавляем случайность
            x += random.randint(-30, 30)
            y += random.randint(-30, 30)
            
            points.append((x, y))
        
        points.append((end_x, end_y))
        return points
    
    def _hex_to_rgb(self, hex_color: str) -> Tuple[int, int, int]:
        """Конвертируем hex в RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def create_card_animation(self, card_image: Image.Image, animation_type: str = "play") -> List[Image.Image]:
        """Создаем анимацию карты"""
        frames = []
        
        if animation_type == "play":
            # Анимация игры карты
            for frame in range(30):
                scale = 0.5 + 0.5 * (frame / 30)
                alpha = int(255 * (frame / 30))
                
                # Изменяем размер
                new_width = int(card_image.width * scale)
                new_height = int(card_image.height * scale)
                resized = card_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                
                # Создаем прозрачный фон
                frame_img = Image.new('RGBA', (card_image.width, card_image.height), (0, 0, 0, 0))
                
                # Размещаем карту по центру
                x = (card_image.width - new_width) // 2
                y = (card_image.height - new_height) // 2
                frame_img.paste(resized, (x, y), resized)
                
                # Добавляем свечение
                if frame > 10:
                    glow = Image.new('RGBA', frame_img.size, (0, 0, 0, 0))
                    glow_draw = ImageDraw.Draw(glow)
                    glow_draw.rounded_rectangle(
                        [x-5, y-5, x+new_width+5, y+new_height+5],
                        radius=15,
                        fill=(255, 255, 0, alpha // 3)
                    )
                    glow = glow.filter(ImageFilter.GaussianBlur(radius=5))
                    frame_img = Image.alpha_composite(frame_img, glow)
                
                frames.append(frame_img)
        
        elif animation_type == "attack":
            # Анимация атаки
            for frame in range(20):
                # Смещение карты
                offset_x = int(20 * math.sin(frame * math.pi / 10))
                offset_y = int(10 * math.cos(frame * math.pi / 10))
                
                frame_img = Image.new('RGBA', (card_image.width + 40, card_image.height + 20), (0, 0, 0, 0))
                frame_img.paste(card_image, (20 + offset_x, 10 + offset_y), card_image)
                
                # Добавляем эффект атаки
                if frame > 5:
                    attack_effect = Image.new('RGBA', frame_img.size, (0, 0, 0, 0))
                    attack_draw = ImageDraw.Draw(attack_effect)
                    
                    # Линии атаки
                    for _ in range(5):
                        x1 = random.randint(0, frame_img.width)
                        y1 = random.randint(0, frame_img.height)
                        x2 = x1 + random.randint(-50, 50)
                        y2 = y1 + random.randint(-50, 50)
                        attack_draw.line([(x1, y1), (x2, y2)], fill=(255, 0, 0, 100), width=2)
                    
                    frame_img = Image.alpha_composite(frame_img, attack_effect)
                
                frames.append(frame_img)
        
        return frames
    
    def create_game_animation(self, game_states: List[Dict]) -> List[Image.Image]:
        """Создаем анимацию игрового процесса"""
        frames = []
        
        for i, state in enumerate(game_states):
            # Генерируем изображение игрового поля
            from utils.image_generator import CardImageGenerator
            generator = CardImageGenerator()
            field_img = generator.generate_game_field_image(state)
            
            # Добавляем эффекты
            field_img = self.render_effects(field_img)
            
            frames.append(field_img)
            
            # Обновляем эффекты
            self.update_effects()
        
        return frames
