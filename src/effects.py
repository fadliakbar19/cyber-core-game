import pygame
import random
import math
from src.config import NEON_GREEN

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(3, 6)
        
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        
        self.life = random.randint(20, 40)
        self.max_life = self.life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.vx *= 0.92
        self.vy *= 0.92

    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / self.max_life) * 255)
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, alpha), (self.size, self.size), self.size)
            surface.blit(surf, (int(self.x - self.size), int(self.y - self.size)))

class FloatingText:
    def __init__(self, x, y, text, color):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.life = 45 
        self.max_life = self.life
        try:
            self.font = pygame.font.Font("assets/fonts/arcade.ttf", 20)
        except:
            self.font = pygame.font.SysFont("Courier", 18, bold=True)

    def update(self):
        self.y -= 1.5 
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / self.max_life) * 255)
            text_surf = self.font.render(self.text, True, self.color)
            text_surf.set_alpha(alpha)
            surface.blit(text_surf, (int(self.x), int(self.y)))

class MatrixRain:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.drops = [random.randint(-height, 0) for _ in range(width // 20)]
        self.speeds = [random.randint(3, 8) for _ in range(len(self.drops))]
        try:
            self.font = pygame.font.Font("assets/fonts/arcade.ttf", 16)
        except:
            self.font = pygame.font.SysFont("Courier", 16, bold=True)
        self.chars = [chr(i) for i in range(33, 126)]

    def draw(self, surface):
        for i in range(len(self.drops)):
            char = random.choice(self.chars)
            # Ujung teks lebih terang
            char_surf = self.font.render(char, True, (150, 255, 150))
            surface.blit(char_surf, (i * 20, self.drops[i]))
            
            # Update posisi
            self.drops[i] += self.speeds[i]
            if self.drops[i] > self.height:
                self.drops[i] = random.randint(-50, 0)
                self.speeds[i] = random.randint(3, 8)