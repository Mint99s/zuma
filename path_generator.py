# -*- coding: utf-8 -*-
import math
from config import CENTER_X, CENTER_Y, SCREEN_WIDTH, SCREEN_HEIGHT

def create_zigzag_path():
    points = []
    start_x = 0
    start_y = 100
    
    points.append((start_x, start_y))
    
    for i in range(1, 5):
        x = SCREEN_WIDTH // 5 * i
        y = start_y if i % 2 == 1 else SCREEN_HEIGHT - 100
        points.append((x, y))
    
    points.append((SCREEN_WIDTH - 50, SCREEN_HEIGHT // 2))
    
    return smooth_path(points)

def create_spiral_path():
    points = []
    start_x = 0
    start_y = SCREEN_HEIGHT // 2
    
    points.append((start_x, start_y))
    
    for angle in range(0, 360 * 2, 10):
        rad = math.radians(angle)
        radius = 150 - (angle / (360 * 2)) * 100
        x = CENTER_X + radius * math.cos(rad)
        y = CENTER_Y + radius * math.sin(rad)
        points.append((int(x), int(y)))
    
    points.append((CENTER_X, CENTER_Y + 50))
    
    return smooth_path(points)

def create_snake_path():
    points = []
    start_x = 50
    start_y = 50
    
    points.append((start_x, start_y))
    
    for i in range(4):
        if i % 2 == 0:
            points.append((SCREEN_WIDTH - 50, 100 + i * 100))
            points.append((SCREEN_WIDTH - 50, 150 + i * 100))
        else:
            points.append((50, 100 + i * 100))
            points.append((50, 150 + i * 100))
    
    points.append((SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
    
    return smooth_path(points)

def smooth_path(points, segments=10):
    smoothed = []
    for i in range(len(points) - 1):
        p1 = points[i]
        p2 = points[i + 1]
        for j in range(segments):
            t = j / segments
            x = int(p1[0] + (p2[0] - p1[0]) * t)
            y = int(p1[1] + (p2[1] - p1[1]) * t)
            smoothed.append((x, y))
    smoothed.append(points[-1])
    return smoothed

def get_path_position(path, progress):
    if not path:
        return (0, 0)
    
    if progress <= 0:
        return path[0]
    
    if progress >= len(path) - 1:
        return path[-1]
    
    index = int(progress)
    t = progress - index
    
    if index < 0:
        return path[0]
    
    if index >= len(path) - 1:
        return path[-1]
    
    p1 = path[index]
    p2 = path[index + 1]
    x = p1[0] + (p2[0] - p1[0]) * t
    y = p1[1] + (p2[1] - p1[1]) * t
    return (int(x), int(y))

def get_path_length(path):
    return len(path) - 1
