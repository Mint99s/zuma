# -*- coding: utf-8 -*-
import pygame
from config import BALL_RADIUS, BOMB_RADIUS

def find_matches(ball_chain, start_index, color):
    if not ball_chain.balls:
        return []
    
    matches = []
    left_index = start_index
    right_index = start_index
    
    while left_index > 0 and ball_chain.balls[left_index - 1].color_name == color:
        left_index -= 1
        
    while right_index < len(ball_chain.balls) - 1 and ball_chain.balls[right_index + 1].color_name == color:
        right_index += 1
        
    match_count = right_index - left_index + 1
    
    if match_count >= 3:
        matches = list(range(left_index, right_index + 1))
        
    return matches

def find_bomb_explosion(ball_chain, center_index):
    if not ball_chain.balls:
        return []
    
    matches = []
    start_idx = max(0, center_index - BOMB_RADIUS)
    end_idx = min(len(ball_chain.balls), center_index + BOMB_RADIUS + 1)
    
    for i in range(start_idx, end_idx):
        matches.append(i)
        
    return matches

def check_chain_reaction(ball_chain):
    if len(ball_chain.balls) < 3:
        return None
        
    for i in range(len(ball_chain.balls) - 2):
        color = ball_chain.balls[i].color_name
        if (ball_chain.balls[i + 1].color_name == color and 
            ball_chain.balls[i + 2].color_name == color):
            matches = find_matches(ball_chain, i, color)
            if len(matches) >= 3:
                return matches
                
    return None

def remove_matches(ball_chain, matches, score):
    if not matches:
        return 0, []
        
    removed_balls = []
    for idx in matches:
        if 0 <= idx < len(ball_chain.balls):
            ball = ball_chain.balls[idx]
            removed_balls.append((ball.x, ball.y, ball.color_name))
            
    ball_chain.remove_balls(matches)
    
    points = len(matches) * 10
    score += points
    
    return points, removed_balls

def apply_special_effect(ball_chain, special_type, collision_index):
    effects = []
    
    if special_type == 'bomb':
        matches = find_bomb_explosion(ball_chain, collision_index)
        if matches:
            effects.append({'type': 'explosion', 'indices': matches})
            
    elif special_type == 'slow':
        effects.append({'type': 'slow'})
        
    elif special_type == 'reverse':
        effects.append({'type': 'reverse'})
        
    return effects
