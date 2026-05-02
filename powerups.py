# -*- coding: utf-8 -*-
import pygame
from config import SLOW_DURATION, REVERSE_DURATION, BALL_SPEED

class PowerUpManager:
    def __init__(self):
        self.active_effects = {
            'slow': {'active': False, 'start_time': 0, 'duration': SLOW_DURATION},
            'reverse': {'active': False, 'start_time': 0, 'duration': REVERSE_DURATION}
        }
        self.original_speed = BALL_SPEED
        
    def activate_effect(self, effect_type, current_time):
        if effect_type in self.active_effects:
            self.active_effects[effect_type]['active'] = True
            self.active_effects[effect_type]['start_time'] = current_time
            
    def update_effects(self, current_time, ball_chain):
        for effect_type, effect_info in self.active_effects.items():
            if effect_info['active']:
                elapsed = current_time - effect_info['start_time']
                if elapsed >= effect_info['duration']:
                    effect_info['active'] = False
                    if effect_type == 'slow':
                        ball_chain.speed = ball_chain.base_speed
                    elif effect_type == 'reverse':
                        ball_chain.speed = abs(ball_chain.speed)
                        
    def apply_speed_modifiers(self, ball_chain):
        speed = ball_chain.base_speed
        
        if self.active_effects['slow']['active']:
            speed *= 0.5
            
        if self.active_effects['reverse']['active']:
            speed *= -1.5
            
        ball_chain.speed = speed
        
    def is_effect_active(self, effect_type):
        if effect_type in self.active_effects:
            return self.active_effects[effect_type]['active']
        return False
        
    def draw_effect_indicators(self, screen, font):
        y_pos = 120
        for effect_type, effect_info in self.active_effects.items():
            if effect_info['active']:
                text = ""
                if effect_type == 'slow':
                    text = "SLOW EFFECT ACTIVE"
                elif effect_type == 'reverse':
                    text = "REVERSE EFFECT ACTIVE"
                    
                if text:
                    text_surface = font.render(text, True, (255, 255, 0))
                    screen.blit(text_surface, (10, y_pos))
                    y_pos += 25
