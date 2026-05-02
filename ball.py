# -*- coding: utf-8 -*-
import pygame
import math
from config import (
    BALL_RADIUS, COLORS, COLOR_LIST, SPECIAL_BALL_TYPES,
    CENTER_X, CENTER_Y
)
from path_generator import get_path_position

class Ball:
    def __init__(self, color_name=None, special_type='normal', position=0):
        if color_name is None:
            import random
            color_name = random.choice(COLOR_LIST)
        self.color_name = color_name
        self.color = COLORS[color_name]
        self.special_type = special_type
        self.special_info = SPECIAL_BALL_TYPES[special_type]
        self.position = position
        self.x = 0
        self.y = 0
        self.is_moving = True
        self.marked_for_removal = False
        
    def update_position(self, path):
        if self.is_moving:
            x, y = get_path_position(path, self.position)
            self.x = x
            self.y = y
            
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (self.x, self.y), BALL_RADIUS)
        pygame.draw.circle(screen, (50, 50, 50), (self.x, self.y), BALL_RADIUS, 2)
        
        if self.special_type != 'normal':
            font = pygame.font.Font(None, 20)
            symbol = self.special_info['symbol']
            text = font.render(symbol, True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.x, self.y))
            screen.blit(text, text_rect)
            
    def get_distance_to(self, other_ball):
        dx = self.x - other_ball.x
        dy = self.y - other_ball.y
        return math.sqrt(dx * dx + dy * dy)


class FlyingBall:
    def __init__(self, color_name, angle, special_type='normal'):
        self.color_name = color_name
        self.color = COLORS[color_name]
        self.special_type = special_type
        self.special_info = SPECIAL_BALL_TYPES[special_type]
        self.x = CENTER_X
        self.y = CENTER_Y
        self.angle = angle
        self.speed = 8
        self.is_active = True
        
    def update(self):
        self.x += self.speed * math.cos(self.angle)
        self.y += self.speed * math.sin(self.angle)
        
        screen_width = 800
        screen_height = 600
        if (self.x < -50 or self.x > screen_width + 50 or 
            self.y < -50 or self.y > screen_height + 50):
            self.is_active = False
            
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), BALL_RADIUS)
        pygame.draw.circle(screen, (50, 50, 50), (int(self.x), int(self.y)), BALL_RADIUS, 2)
        
        if self.special_type != 'normal':
            font = pygame.font.Font(None, 20)
            symbol = self.special_info['symbol']
            text = font.render(symbol, True, (255, 255, 255))
            text_rect = text.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(text, text_rect)


class BallChain:
    def __init__(self, path):
        self.path = path
        self.balls = []
        self.ball_spacing = BALL_RADIUS * 2.2
        self.speed = 1.5
        self.base_speed = 1.5
        
    def add_ball(self, ball):
        if not self.balls:
            ball.position = 0
        else:
            last_ball = self.balls[-1]
            ball.position = last_ball.position - self.ball_spacing
        self.balls.append(ball)
        
    def insert_ball(self, new_ball, index):
        self.balls.insert(index, new_ball)
        self._recalculate_positions()
        
    def _recalculate_positions(self):
        if not self.balls:
            return
        
        if len(self.balls) > 0:
            first_ball_pos = self.balls[0].position
            for i in range(1, len(self.balls)):
                self.balls[i].position = first_ball_pos - i * self.ball_spacing
            
    def update(self, dt):
        if not self.balls:
            return
        
        speed_factor = self.speed * dt
        self.balls[0].position += speed_factor
        
        for i in range(1, len(self.balls)):
            expected_pos = self.balls[i - 1].position - self.ball_spacing
            self.balls[i].position = expected_pos
        
        for ball in self.balls:
            ball.update_position(self.path)
            
    def get_ball_at_screen_pos(self, screen_x, screen_y):
        for i, ball in enumerate(self.balls):
            dx = screen_x - ball.x
            dy = screen_y - ball.y
            distance = math.sqrt(dx * dx + dy * dy)
            if distance <= BALL_RADIUS * 2:
                return i, ball
        return None, None
        
    def check_collision(self, flying_ball):
        for i, ball in enumerate(self.balls):
            dx = flying_ball.x - ball.x
            dy = flying_ball.y - ball.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance <= BALL_RADIUS * 2:
                return i, ball
        return None, None
        
    def remove_balls(self, indices):
        indices.sort(reverse=True)
        for idx in indices:
            if 0 <= idx < len(self.balls):
                del self.balls[idx]
        self._recalculate_positions()
        
    def get_length(self):
        if not self.balls:
            return 0
        return self.balls[0].position
        
    def is_game_over(self, path_length):
        if not self.balls:
            return False
        return self.balls[0].position >= path_length - 10
