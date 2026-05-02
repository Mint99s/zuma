# -*- coding: utf-8 -*-
import pygame
import random
import sys
import math

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BACKGROUND_COLOR,
    PATH_COLOR, PATH_BORDER_COLOR, BALL_RADIUS, COLORS
)
from path_generator import get_path_length
from ball import Ball, BallChain
from shooter import Shooter
from match_chain import (
    find_matches, remove_matches, check_chain_reaction,
    apply_special_effect, find_bomb_explosion
)
from powerups import PowerUpManager
from levels import LevelManager
from effects import EffectManager

pygame.init()
pygame.font.init()

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Zuma-Style Match Game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)

class GameState:
    MENU = 0
    PLAYING = 1
    GAME_OVER = 2
    LEVEL_COMPLETE = 3
    VICTORY = 4

def draw_path(screen, path):
    if len(path) < 2:
        return
        
    for i in range(len(path) - 1):
        pygame.draw.line(screen, PATH_COLOR, path[i], path[i + 1], BALL_RADIUS * 2 + 4)
        pygame.draw.line(screen, PATH_BORDER_COLOR, path[i], path[i + 1], 2)

def draw_background(screen):
    screen.fill(BACKGROUND_COLOR)
    
    for x in range(0, SCREEN_WIDTH, 40):
        for y in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.circle(screen, (40, 40, 80), (x, y), 2)

def draw_hud(screen, score, level, target_score, combo=0):
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    level_text = font.render(f"Level: {level}", True, (255, 255, 255))
    screen.blit(level_text, (10, 50))
    
    target_text = small_font.render(f"Target: {target_score}", True, (200, 200, 200))
    screen.blit(target_text, (10, 90))
    
    if combo > 1:
        combo_text = font.render(f"Combo x{combo}!", True, (255, 255, 0))
        screen.blit(combo_text, (SCREEN_WIDTH // 2 - combo_text.get_width() // 2, 10))
    
    progress_width = 200
    progress_height = 20
    progress_x = SCREEN_WIDTH - progress_width - 20
    progress_y = 20
    
    pygame.draw.rect(screen, (100, 100, 100), (progress_x, progress_y, progress_width, progress_height))
    
    progress = min(1.0, score / target_score)
    progress_color = (0, 255, 0) if progress >= 1.0 else (255, 200, 0)
    pygame.draw.rect(screen, progress_color, (progress_x, progress_y, int(progress_width * progress), progress_height))
    
    pygame.draw.rect(screen, (255, 255, 255), (progress_x, progress_y, progress_width, progress_height), 2)

def draw_menu(screen):
    draw_background(screen)
    
    title = font.render("Zuma-Style Match Game", True, (255, 255, 255))
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
    
    instructions = [
        "How to Play:",
        "1. Move mouse to control shooter direction",
        "2. Left click to shoot ball",
        "3. Match 3+ same color balls to eliminate",
        "4. Special Balls:",
        "   S - Slow: Slow down all moving balls",
        "   B - Bomb: Explode to clear nearby balls",
        "   R - Reverse: Make balls move backwards",
        "5. Reach target score to pass level",
        "6. Balls reaching end = Game Over"
    ]
    
    y_offset = 220
    for instruction in instructions:
        text = small_font.render(instruction, True, (200, 200, 200))
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y_offset))
        y_offset += 25
    
    start_text = font.render("Press any key to start", True, (255, 255, 0))
    screen.blit(start_text, (SCREEN_WIDTH // 2 - start_text.get_width() // 2, y_offset + 30))
    
    pygame.display.flip()

def draw_game_over(screen, score):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    
    title = font.render("Game Over!", True, (255, 0, 0))
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
    
    score_text = font.render(f"Final Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 260))
    
    restart_text = small_font.render("Press R to restart", True, (200, 200, 200))
    screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 320))
    
    menu_text = small_font.render("Press ESC for menu", True, (200, 200, 200))
    screen.blit(menu_text, (SCREEN_WIDTH // 2 - menu_text.get_width() // 2, 350))

def draw_level_complete(screen, score, level, is_final=False):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    
    if is_final:
        title = font.render("Congratulations! You Win!", True, (0, 255, 0))
    else:
        title = font.render(f"Level {level} Complete!", True, (0, 255, 0))
    
    screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
    
    score_text = font.render(f"Current Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 260))
    
    if not is_final:
        next_text = small_font.render("Press any key for next level", True, (200, 200, 200))
        screen.blit(next_text, (SCREEN_WIDTH // 2 - next_text.get_width() // 2, 320))
    else:
        restart_text = small_font.render("Press R to restart", True, (200, 200, 200))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 320))
        
        menu_text = small_font.render("Press ESC for menu", True, (200, 200, 200))
        screen.blit(menu_text, (SCREEN_WIDTH // 2 - menu_text.get_width() // 2, 350))

def initialize_level(level_manager):
    level = level_manager.get_current_level()
    path = level.get_path()
    
    ball_chain = BallChain(path)
    ball_chain.base_speed = level.get_ball_speed()
    ball_chain.speed = level.get_ball_speed()
    
    shooter = Shooter()
    powerup_manager = PowerUpManager()
    effect_manager = EffectManager()
    
    return ball_chain, shooter, powerup_manager, effect_manager, path

def spawn_initial_balls(ball_chain, count=10):
    for _ in range(count):
        ball = Ball()
        ball_chain.add_ball(ball)

def main():
    game_state = GameState.MENU
    
    level_manager = LevelManager()
    ball_chain = None
    shooter = None
    powerup_manager = None
    effect_manager = None
    path = None
    
    score = 0
    combo = 0
    last_spawn_time = 0
    flying_ball = None
    
    running = True
    
    while running:
        current_time = pygame.time.get_ticks()
        dt = clock.tick(FPS) / 16.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.KEYDOWN:
                if game_state == GameState.MENU:
                    level_manager.reset()
                    score = 0
                    combo = 0
                    ball_chain, shooter, powerup_manager, effect_manager, path = initialize_level(level_manager)
                    spawn_initial_balls(ball_chain, 8)
                    last_spawn_time = current_time
                    game_state = GameState.PLAYING
                    
                elif game_state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        level_manager.reset()
                        score = 0
                        combo = 0
                        ball_chain, shooter, powerup_manager, effect_manager, path = initialize_level(level_manager)
                        spawn_initial_balls(ball_chain, 8)
                        last_spawn_time = current_time
                        game_state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        game_state = GameState.MENU
                        
                elif game_state == GameState.LEVEL_COMPLETE:
                    if level_manager.next_level():
                        score = 0
                        combo = 0
                        ball_chain, shooter, powerup_manager, effect_manager, path = initialize_level(level_manager)
                        spawn_initial_balls(ball_chain, 8 + level_manager.current_level_number * 2)
                        last_spawn_time = current_time
                        game_state = GameState.PLAYING
                    else:
                        game_state = GameState.VICTORY
                        
                elif game_state == GameState.VICTORY:
                    if event.key == pygame.K_r:
                        level_manager.reset()
                        score = 0
                        combo = 0
                        ball_chain, shooter, powerup_manager, effect_manager, path = initialize_level(level_manager)
                        spawn_initial_balls(ball_chain, 8)
                        last_spawn_time = current_time
                        game_state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        game_state = GameState.MENU
                        
            elif event.type == pygame.MOUSEMOTION and game_state == GameState.PLAYING:
                if shooter:
                    shooter.update_angle(pygame.mouse.get_pos())
                    
            elif event.type == pygame.MOUSEBUTTONDOWN and game_state == GameState.PLAYING:
                if event.button == 1 and shooter and flying_ball is None:
                    flying_ball = shooter.shoot()
        
        if game_state == GameState.MENU:
            draw_menu(screen)
            continue
            
        elif game_state == GameState.PLAYING:
            level = level_manager.get_current_level()
            path_length = get_path_length(path)
            
            if current_time - last_spawn_time > level.get_spawn_interval():
                new_ball = Ball()
                ball_chain.add_ball(new_ball)
                last_spawn_time = current_time
            
            if flying_ball:
                flying_ball.update()
                
                collision_index, collision_ball = ball_chain.check_collision(flying_ball)
                if collision_index is not None:
                    special_type = flying_ball.special_type
                    
                    if special_type == 'bomb':
                        bomb_matches = find_bomb_explosion(ball_chain, collision_index)
                        if bomb_matches:
                            for idx in bomb_matches:
                                if 0 <= idx < len(ball_chain.balls):
                                    ball = ball_chain.balls[idx]
                                    effect_manager.create_explosion(ball.x, ball.y, ball.color_name)
                            
                            effect_manager.create_bomb_explosion(collision_ball.x, collision_ball.y)
                            
                            bomb_points = len(bomb_matches) * 15
                            score += bomb_points
                            effect_manager.create_score_popup(collision_ball.x, collision_ball.y, bomb_points)
                            
                            ball_chain.remove_balls(bomb_matches)
                            combo = 0
                    
                    else:
                        if special_type == 'slow':
                            powerup_manager.activate_effect('slow', current_time)
                            flying_ball_color = flying_ball.color_name
                            new_ball = Ball(flying_ball_color, 'normal')
                            ball_chain.insert_ball(new_ball, collision_index)
                            
                            matches = find_matches(ball_chain, collision_index, flying_ball_color)
                            
                            if matches:
                                points, removed = remove_matches(ball_chain, matches, score)
                                score += points
                                combo += 1
                                
                                for rx, ry, rc in removed:
                                    effect_manager.create_explosion(rx, ry, rc)
                                effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 30, points)
                                
                                while True:
                                    chain_matches = check_chain_reaction(ball_chain)
                                    if chain_matches:
                                        chain_color = ball_chain.balls[chain_matches[0]].color_name if chain_matches else None
                                        chain_points, chain_removed = remove_matches(ball_chain, chain_matches, score)
                                        score += chain_points
                                        combo += 1
                                        
                                        for rx, ry, rc in chain_removed:
                                            effect_manager.create_explosion(rx, ry, rc)
                                        effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 60, chain_points)
                                    else:
                                        break
                            else:
                                combo = 0
                                
                        elif special_type == 'reverse':
                            powerup_manager.activate_effect('reverse', current_time)
                            flying_ball_color = flying_ball.color_name
                            new_ball = Ball(flying_ball_color, 'normal')
                            ball_chain.insert_ball(new_ball, collision_index)
                            
                            matches = find_matches(ball_chain, collision_index, flying_ball_color)
                            
                            if matches:
                                points, removed = remove_matches(ball_chain, matches, score)
                                score += points
                                combo += 1
                                
                                for rx, ry, rc in removed:
                                    effect_manager.create_explosion(rx, ry, rc)
                                effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 30, points)
                                
                                while True:
                                    chain_matches = check_chain_reaction(ball_chain)
                                    if chain_matches:
                                        chain_color = ball_chain.balls[chain_matches[0]].color_name if chain_matches else None
                                        chain_points, chain_removed = remove_matches(ball_chain, chain_matches, score)
                                        score += chain_points
                                        combo += 1
                                        
                                        for rx, ry, rc in chain_removed:
                                            effect_manager.create_explosion(rx, ry, rc)
                                        effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 60, chain_points)
                                    else:
                                        break
                            else:
                                combo = 0
                        else:
                            flying_ball_color = flying_ball.color_name
                            new_ball = Ball(flying_ball_color, 'normal')
                            ball_chain.insert_ball(new_ball, collision_index)
                            
                            matches = find_matches(ball_chain, collision_index, flying_ball_color)
                            
                            if matches:
                                points, removed = remove_matches(ball_chain, matches, score)
                                score += points
                                combo += 1
                                
                                for rx, ry, rc in removed:
                                    effect_manager.create_explosion(rx, ry, rc)
                                effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 30, points)
                                
                                while True:
                                    chain_matches = check_chain_reaction(ball_chain)
                                    if chain_matches:
                                        chain_points, chain_removed = remove_matches(ball_chain, chain_matches, score)
                                        score += chain_points
                                        combo += 1
                                        
                                        for rx, ry, rc in chain_removed:
                                            effect_manager.create_explosion(rx, ry, rc)
                                        effect_manager.create_score_popup(collision_ball.x, collision_ball.y - 60, chain_points)
                                    else:
                                        break
                            else:
                                combo = 0
                    
                    flying_ball = None
                    
                elif not flying_ball.is_active:
                    flying_ball = None
            
            powerup_manager.apply_speed_modifiers(ball_chain)
            powerup_manager.update_effects(current_time, ball_chain)
            ball_chain.update(dt)
            effect_manager.update()
            
            if ball_chain.is_game_over(path_length):
                game_state = GameState.GAME_OVER
                
            if level_manager.is_game_won(score):
                if level_manager.current_level_number >= level_manager.max_levels:
                    game_state = GameState.VICTORY
                else:
                    game_state = GameState.LEVEL_COMPLETE
            
            draw_background(screen)
            draw_path(screen, path)
            
            for ball in ball_chain.balls:
                ball.draw(screen)
                
            shooter.draw(screen)
            
            if flying_ball:
                flying_ball.draw(screen)
                
            effect_manager.draw(screen)
            powerup_manager.draw_effect_indicators(screen, small_font)
            
            draw_hud(screen, score, level_manager.current_level_number, level.get_target_score(), combo)
            
        elif game_state == GameState.GAME_OVER:
            draw_background(screen)
            draw_path(screen, path)
            for ball in ball_chain.balls:
                ball.draw(screen)
            shooter.draw(screen)
            effect_manager.draw(screen)
            draw_hud(screen, score, level_manager.current_level_number, level_manager.get_current_level().get_target_score())
            draw_game_over(screen, score)
            
        elif game_state == GameState.LEVEL_COMPLETE:
            draw_background(screen)
            draw_level_complete(screen, score, level_manager.current_level_number, False)
            
        elif game_state == GameState.VICTORY:
            draw_background(screen)
            draw_level_complete(screen, score, level_manager.current_level_number, True)
        
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
