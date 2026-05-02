# -*- coding: utf-8 -*-
import pygame
import math

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

CENTER_X = SCREEN_WIDTH // 2
CENTER_Y = SCREEN_HEIGHT // 2

BALL_RADIUS = 15
BALL_SPEED = 1.5
SHOOT_SPEED = 8

COLORS = {
    'red': (255, 0, 0),
    'blue': (0, 0, 255),
    'green': (0, 255, 0),
    'yellow': (255, 255, 0),
    'purple': (255, 0, 255),
    'orange': (255, 165, 0),
}

COLOR_LIST = list(COLORS.keys())

SPECIAL_BALL_TYPES = {
    'normal': {'color': None, 'effect': None},
    'slow': {'color': (100, 200, 255), 'effect': 'slow', 'symbol': 'S'},
    'bomb': {'color': (0, 0, 0), 'effect': 'bomb', 'symbol': 'B'},
    'reverse': {'color': (200, 100, 255), 'effect': 'reverse', 'symbol': 'R'},
}

SLOW_DURATION = 5000
BOMB_RADIUS = 3
REVERSE_DURATION = 3000

SHOOTER_RADIUS = 30
SHOOTER_COLOR = (100, 100, 100)
SHOOTER_ARM_COLOR = (200, 200, 200)

BACKGROUND_COLOR = (30, 30, 60)
PATH_COLOR = (80, 80, 100)
PATH_BORDER_COLOR = (150, 150, 180)
