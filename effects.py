# -*- coding: utf-8 -*-
import pygame
import random
import math
from config import COLORS

class Particle:
    def __init__(self, x, y, color, lifetime=60):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = random.randint(2, 6)
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, screen):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(surface, self.color + (alpha,), (self.size, self.size), self.size)
        screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))


class Explosion:
    def __init__(self, x, y, color, particle_count=20):
        self.particles = []
        for _ in range(particle_count):
            self.particles.append(Particle(x, y, color))
            
    def update(self):
        self.particles = [p for p in self.particles if p.update()]
        return len(self.particles) > 0
        
    def draw(self, screen):
        for particle in self.particles:
            particle.draw(screen)


class ScorePopup:
    def __init__(self, x, y, score, color=(255, 255, 0)):
        self.x = x
        self.y = y
        self.score = score
        self.color = color
        self.lifetime = 60
        self.max_lifetime = 60
        self.font = pygame.font.Font(None, 24)
        
    def update(self):
        self.y -= 1
        self.lifetime -= 1
        return self.lifetime > 0
        
    def draw(self, screen):
        alpha = int(255 * (self.lifetime / self.max_lifetime))
        text = self.font.render(f"+{self.score}", True, self.color)
        text.set_alpha(alpha)
        screen.blit(text, (int(self.x - text.get_width() / 2), int(self.y - text.get_height() / 2)))


class EffectManager:
    def __init__(self):
        self.explosions = []
        self.score_popups = []
        
    def create_explosion(self, x, y, color_name, particle_count=20):
        color = COLORS[color_name]
        self.explosions.append(Explosion(x, y, color, particle_count))
        
    def create_score_popup(self, x, y, score):
        self.score_popups.append(ScorePopup(x, y, score))
        
    def create_bomb_explosion(self, x, y):
        colors = [(255, 100, 0), (255, 200, 0), (255, 0, 0)]
        for _ in range(3):
            color = random.choice(colors)
            self.explosions.append(Explosion(x, y, color, 30))
            
    def update(self):
        self.explosions = [e for e in self.explosions if e.update()]
        self.score_popups = [s for s in self.score_popups if s.update()]
        
    def draw(self, screen):
        for explosion in self.explosions:
            explosion.draw(screen)
        for score_popup in self.score_popups:
            score_popup.draw(screen)
