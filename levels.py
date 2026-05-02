# -*- coding: utf-8 -*-
import pygame
import random
from path_generator import create_zigzag_path, create_spiral_path, create_snake_path
from config import BALL_SPEED, COLOR_LIST

class Level:
    def __init__(self, level_number):
        self.level_number = level_number
        self.path = []
        self.target_score = 0
        self.ball_speed = BALL_SPEED
        self.spawn_interval = 2000
        self.color_count = 4
        self.name = ""
        self._configure_level()
        
    def _configure_level(self):
        if self.level_number == 1:
            self.name = "Easy Level"
            self.path = create_zigzag_path()
            self.target_score = 500
            self.ball_speed = 0.6
            self.spawn_interval = 3000
            self.color_count = 3
        elif self.level_number == 2:
            self.name = "Medium Level"
            self.path = create_spiral_path()
            self.target_score = 1000
            self.ball_speed = 0.8
            self.spawn_interval = 2500
            self.color_count = 4
        elif self.level_number == 3:
            self.name = "Hard Level"
            self.path = create_snake_path()
            self.target_score = 1500
            self.ball_speed = 1.0
            self.spawn_interval = 2000
            self.color_count = 5
        else:
            self.name = f"Advanced Level {self.level_number}"
            path_type = random.choice([create_zigzag_path, create_spiral_path, create_snake_path])
            self.path = path_type()
            self.target_score = 1500 + (self.level_number - 3) * 500
            self.ball_speed = 1.2 + (self.level_number - 3) * 0.15
            self.spawn_interval = max(1500, 2000 - (self.level_number - 3) * 100)
            self.color_count = min(6, 5 + (self.level_number - 3))
            
    def get_available_colors(self):
        return COLOR_LIST[:self.color_count]
        
    def get_path(self):
        return self.path
        
    def get_spawn_interval(self):
        return self.spawn_interval
        
    def get_ball_speed(self):
        return self.ball_speed
        
    def get_target_score(self):
        return self.target_score
        
    def get_name(self):
        return self.name


class LevelManager:
    def __init__(self):
        self.current_level_number = 1
        self.current_level = Level(1)
        self.max_levels = 3
        
    def get_current_level(self):
        return self.current_level
        
    def next_level(self):
        if self.current_level_number < self.max_levels:
            self.current_level_number += 1
            self.current_level = Level(self.current_level_number)
            return True
        else:
            return False
            
    def reset(self):
        self.current_level_number = 1
        self.current_level = Level(1)
        
    def is_game_won(self, score):
        return score >= self.current_level.get_target_score()
        
    def get_level_progress(self, score):
        target = self.current_level.get_target_score()
        if target <= 0:
            return 1.0
        return min(1.0, score / target)
