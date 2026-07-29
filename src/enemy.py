import pygame
import math
import random
from src.config import COLOR_VIRUS, COLOR_TROJAN, COLOR_WORM

class Virus:
    def __init__(self, start_x, start_y, target_node, v_type="normal", generation=1):
        self.x = start_x
        self.y = start_y
        self.target = target_node
        self.v_type = v_type
        self.generation = generation # Untuk membatasi pembelahan Worm
        self.active = True

        # Atribut berdasarkan tipe
        if self.v_type == "trojan":
            self.speed = random.uniform(0.8, 1.2) # Sangat lambat
            self.radius = 26
            self.color = COLOR_TROJAN
            self.hp = 3 # Butuh 3 klik
        elif self.v_type == "worm":
            self.speed = random.uniform(2.0, 3.5) # Cepat
            self.radius = 18
            self.color = COLOR_WORM
            self.hp = 1
        else: # Normal
            self.speed = random.uniform(1.5, 2.5)
            self.radius = 22
            self.color = COLOR_VIRUS
            self.hp = 1

    def move(self):
        if not self.active:
            return False
        
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.hypot(dx, dy)

        if distance < self.target.radius:
            self.active = False
            return True 
        
        self.x += (dx / distance) * self.speed
        self.y += (dy / distance) * self.speed
        return False

    def take_damage(self):
        """Dipanggil saat diklik. Mengembalikan True jika mati."""
        self.hp -= 1
        return self.hp <= 0

    def draw(self, surface):
        if self.active:
            # Lingkaran luar
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius, 2)
            # Indikator HP untuk Trojan
            if self.v_type == "trojan" and self.hp > 1:
                pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), self.hp * 4, 1)
            # Inti virus
            pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 6)

    def is_clicked(self, mouse_pos):
        if not self.active:
            return False
        mx, my = mouse_pos
        distance = math.hypot(self.x - mx, self.y - my)
        return distance <= self.radius