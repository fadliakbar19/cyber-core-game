import pygame
from src.config import COLOR_NODE, COLOR_FIREWALL

class Node:
    def __init__(self, x, y, name="Server"):
        self.x = x
        self.y = y
        self.radius = 25
        self.name = name
        self.is_protected = False
        self.health = 100 

    def draw(self, surface):
        color = COLOR_FIREWALL if self.is_protected else COLOR_NODE
        
        pygame.draw.circle(surface, color, (self.x, self.y), self.radius + 4, 2)
        pygame.draw.circle(surface, color, (self.x, self.y), self.radius)
        
        core_color = (0, 255, 100) if self.is_protected else (0, 150, 255)
        pygame.draw.circle(surface, core_color, (self.x, self.y), 8)
        
        font = pygame.font.SysFont("Courier", 12, bold=True)
        txt = font.render(self.name, True, (200, 200, 220))
        surface.blit(txt, (self.x - (txt.get_width() // 2), self.y - self.radius - 18))

    def is_clicked(self, pos):
        mouse_x, mouse_y = pos
        distance = ((self.x - mouse_x) ** 2 + (self.y - mouse_y) ** 2) ** 0.5
        return distance <= self.radius