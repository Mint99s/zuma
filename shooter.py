# -*- coding: utf-8 -*-
import pygame
import math
import random
from config import (
    CENTER_X, CENTER_Y, SHOOTER_RADIUS, SHOOTER_COLOR, 
    SHOOTER_ARM_COLOR, COLOR_LIST, BALL_RADIUS, COLORS,
    SPECIAL_BALL_TYPES
)
from ball import FlyingBall

class Shooter:
    def __init__(self):
        self.x = CENTER_X
        self.y = CENTER_Y
        self.angle = -math.pi / 2
        self.current_ball_color = random.choice(COLOR_LIST)
        self.next_ball_color = random.choice(COLOR_LIST)
        self.current_special = 'normal'
        self.next_special = 'normal'
        
    def update_angle(self, mouse_pos):
        mouse_x, mouse_y = mouse_pos
        dx = mouse_x - self.x
        dy = mouse_y - self.y
        self.angle = math.atan2(dy, dx)
        
    def shoot(self):
        flying_ball = FlyingBall(
            self.current_ball_color, 
            self.angle,
            self.current_special
        )
        
        self.current_ball_color = self.next_ball_color
        self.current_special = self.next_special
        
        self.next_ball_color = random.choice(COLOR_LIST)
        special_roll = random.random()
        if special_roll < 0.1:
            self.next_special = 'slow'
        elif special_roll < 0.15:
            self.next_special = 'bomb'
        elif special_roll < 0.2:
            self.next_special = 'reverse'
        else:
            self.next_special = 'normal'
            
        return flying_ball
        
    def draw(self, screen):
        pygame.draw.circle(screen, SHOOTER_COLOR, (self.x, self.y), SHOOTER_RADIUS)
        pygame.draw.circle(screen, (150, 150, 150), (self.x, self.y), SHOOTER_RADIUS, 3)
        
        arm_length = SHOOTER_RADIUS + 20
        end_x = self.x + arm_length * math.cos(self.angle)
        end_y = self.y + arm_length * math.sin(self.angle)
        pygame.draw.line(screen, SHOOTER_ARM_COLOR, (self.x, self.y), (int(end_x), int(end_y)), 8)
        
        current_color = COLORS[self.current_ball_color]
        pygame.draw.circle(screen, current_color, (self.x, self.y), BALL_RADIUS)
        
        if self.current_special != 'normal':
            font = pygame.font.Font(None, 18)
            symbol = SPECIAL_BALL_TYPES[self.current_special]['symbol']
            text = font.render(symbol, True, (255, 255, 255))
            text_rect = text.get_rect(center=(self.x, self.y))
            screen.blit(text, text_rect)
            
        next_pos_x = self.x - 40
        next_pos_y = self.y + 40
        next_color = COLORS[self.next_ball_color]
        pygame.draw.circle(screen, next_color, (next_pos_x, next_pos_y), BALL_RADIUS - 3)
        pygame.draw.circle(screen, (100, 100, 100), (next_pos_x, next_pos_y), BALL_RADIUS - 3, 1)
        
        if self.next_special != 'normal':
            font = pygame.font.Font(None, 16)
            symbol = SPECIAL_BALL_TYPES[self.next_special]['symbol']
            text = font.render(symbol, True, (255, 255, 255))
            text_rect = text.get_rect(center=(next_pos_x, next_pos_y))
            screen.blit(text, text_rect)
