import pygame
import sys
import random
import math
from src.config import *
from src.node import Node
from src.enemy import Virus
from src.ui import GameOverScreen, ShopScreen
from src.effects import Particle, FloatingText, MatrixRain 

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        
        self.width = SCREEN_WIDTH
        self.height = SCREEN_HEIGHT
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Cyber Core: Advanced Protocol")
        self.clock = pygame.time.Clock()
        self.fps = FPS
        
        self.game_state = "MENU" # "MENU", "PLAYING", "SHOP", "GAME_OVER"
        self.game_over_ui = GameOverScreen(self.width, self.height)
        self.shop_ui = ShopScreen(self.width, self.height)
        
        self.particles = []
        self.floating_texts = []
        self.matrix_rain = MatrixRain(self.width, self.height)
        
        # Load logo image (Versi Menu dan Versi HUD Gameplay)
        try:
            raw_logo = pygame.image.load("assets/images/logo.png").convert_alpha()
            # Logo besar untuk Menu (Proporsi disesuaikan dengan logo baru)
            self.logo_menu = pygame.transform.smoothscale(raw_logo, (450, 262))
            # Logo kecil untuk Gameplay (Kiri bawah)
            self.logo_hud = pygame.transform.smoothscale(raw_logo, (200, 116))
        except:
            self.logo_menu = None
            self.logo_hud = None

        # Audio Volume (0.0 to 1.0)
        self.master_volume = 0.5
        self.load_sounds()
        
        # Init Game Objects
        self.target_x = self.width // 2
        self.target_y = self.height // 2
        self.nodes = [
            Node(self.target_x - 150, self.target_y, "Node Alpha"),
            Node(self.target_x + 150, self.target_y, "Node Beta")
        ]
        
        # Stats & Upgrades
        self.score = 0
        self.max_health = 100
        self.health = self.max_health
        self.pulse_cooldown = 0
        self.pulse_max_cooldown = 180 
        
        self.enemies = []
        self.wave = 1
        self.spawn_timer = 0
        self.spawn_interval = 40 

        self.screen_shake_timer = 0
        self.screen_shake_intensity = 0
        self.grid_offset = 0

        self.fade_alpha = 255
        self.fade_surface = pygame.Surface((self.width, self.height))
        self.fade_surface.fill((0, 0, 0))
        self.is_fading = True

    def load_sounds(self):
        try:
            self.sound_click = pygame.mixer.Sound("assets/sounds/laserSmall_000.ogg")
            self.sound_damage = pygame.mixer.Sound("assets/sounds/explosionCrunch_000.ogg")
            self.sound_gameover = pygame.mixer.Sound("assets/sounds/lowFrequency_explosion_000.ogg")
            self.sound_firewall = pygame.mixer.Sound("assets/sounds/forceField_000.ogg")
            self.update_audio_volume()
        except Exception as e:
            self.sound_click, self.sound_damage, self.sound_gameover, self.sound_firewall = None, None, None, None

    def update_audio_volume(self):
        if self.sound_click: self.sound_click.set_volume(self.master_volume * 0.8)
        if self.sound_damage: self.sound_damage.set_volume(self.master_volume)
        if self.sound_gameover: self.sound_gameover.set_volume(self.master_volume * 1.2)
        if self.sound_firewall: self.sound_firewall.set_volume(self.master_volume)

    def trigger_shake(self, intensity=5, duration=15):
        self.screen_shake_intensity = intensity
        self.screen_shake_timer = duration

    def reset_game(self):
        self.health = self.max_health
        self.score = 0
        self.wave = 1
        self.spawn_interval = 40
        self.pulse_cooldown = 0
        for node in self.nodes:
            node.is_protected = False
        self.enemies.clear()
        self.particles.clear()
        self.floating_texts.clear()
        self.spawn_timer = 0
        self.game_state = "PLAYING"
        self.is_fading = True
        self.fade_alpha = 255

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            # --- MENU STATE ---
            if self.game_state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN: 
                        self.reset_game()
                    elif event.key == pygame.K_s:
                        self.game_state = "SHOP"
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    # Audio Control: UP to increase, DOWN to decrease
                    elif event.key == pygame.K_UP:
                        self.master_volume = min(1.0, self.master_volume + 0.1)
                        self.update_audio_volume()
                    elif event.key == pygame.K_DOWN:
                        self.master_volume = max(0.0, self.master_volume - 0.1)
                        self.update_audio_volume()

            # --- SHOP STATE ---
            elif self.game_state == "SHOP":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.game_state = "MENU"
                    # Logika Pembelian
                    elif event.key == pygame.K_1 and self.score >= 300: # HP
                        self.score -= 300
                        self.max_health += 25
                        self.health = self.max_health
                    elif event.key == pygame.K_2 and self.score >= 500: # Radius Node
                        self.score -= 500
                        for node in self.nodes: node.radius += 5
                    elif event.key == pygame.K_3 and self.score >= 800: # Cooldown Pulse
                        self.score -= 800
                        self.pulse_max_cooldown = max(60, self.pulse_max_cooldown - 30)

            # --- GAME OVER STATE ---
            elif self.game_state == "GAME_OVER":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_s:
                        self.game_state = "SHOP"
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = "MENU"

            # --- PLAYING STATE ---
            elif self.game_state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.pulse_cooldown <= 0:
                        self.activate_firewall_pulse()
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = "MENU"

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    pos = pygame.mouse.get_pos()
                    virus_clicked = False
                    
                    # Cek hit virus
                    for enemy in self.enemies[:]:
                        if enemy.is_clicked(pos):
                            virus_clicked = True
                            if enemy.take_damage(): # True jika HP habis
                                self.enemies.remove(enemy)
                                pts = 100 if enemy.v_type == "normal" else 250
                                self.score += pts
                                
                                # Worm Split Logic
                                if enemy.v_type == "worm" and enemy.generation < 2:
                                    w1 = Virus(enemy.x + 15, enemy.y + 15, enemy.target, "worm", enemy.generation + 1)
                                    w2 = Virus(enemy.x - 15, enemy.y - 15, enemy.target, "worm", enemy.generation + 1)
                                    self.enemies.extend([w1, w2])

                                for _ in range(12):
                                    self.particles.append(Particle(enemy.x, enemy.y, enemy.color))
                                self.floating_texts.append(FloatingText(enemy.x, enemy.y - 10, f"+{pts}", NEON_GREEN))
                            else:
                                # Feedback damage Trojan
                                self.particles.append(Particle(enemy.x, enemy.y, (255,255,255)))

                            if self.sound_click: self.sound_click.play()
                            break
                    
                    # Cek hit Node
                    if not virus_clicked:
                        for node in self.nodes:
                            if node.is_clicked(pos):
                                node.is_protected = not node.is_protected
                                self.score += 50
                                self.floating_texts.append(FloatingText(node.x, node.y - 20, "+50", (0, 150, 255)))
                                if self.sound_firewall: self.sound_firewall.play()
                                break

    def activate_firewall_pulse(self):
        self.pulse_cooldown = self.pulse_max_cooldown
        if self.sound_firewall: self.sound_firewall.play()
        self.trigger_shake(intensity=10, duration=25)
        
        cleared_count = len(self.enemies)
        if cleared_count > 0:
            for enemy in self.enemies:
                for _ in range(8):
                    self.particles.append(Particle(enemy.x, enemy.y, (255, 255, 0)))
            self.score += cleared_count * 50
            self.enemies.clear()
            self.floating_texts.append(FloatingText(self.target_x, self.target_y - 50, "PULSE ACTIVATED!", (255, 255, 0)))

    def update(self):
        if self.is_fading:
            self.fade_alpha = max(0, self.fade_alpha - 10)
            if self.fade_alpha == 0: self.is_fading = False

        if self.game_state == "PLAYING":
            if self.pulse_cooldown > 0: self.pulse_cooldown -= 1

            # Progression
            self.wave = (self.score // 500) + 1
            self.spawn_interval = max(15, 40 - (self.wave * 3))

            self.grid_offset = (self.grid_offset + (0.5 + self.wave * 0.1)) % 40
            if self.screen_shake_timer > 0: self.screen_shake_timer -= 1

            # Spawning System (Dynamic Types based on wave)
            self.spawn_timer += 1
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0
                start_y = random.randint(50, self.height - 50)
                target = random.choice(self.nodes)
                
                # Peluang spawn
                rand = random.random()
                if self.wave >= 3 and rand < 0.2:
                    v_type = "trojan"
                elif self.wave >= 2 and rand > 0.8:
                    v_type = "worm"
                else:
                    v_type = "normal"
                    
                self.enemies.append(Virus(0, start_y, target, v_type))

            # Virus Movement
            for enemy in self.enemies[:]:
                hit_node = enemy.move()
                if hit_node:
                    self.enemies.remove(enemy)
                    if not enemy.target.is_protected:
                        dmg = 20 if enemy.v_type == "trojan" else 10
                        self.health -= dmg
                        self.trigger_shake(intensity=8, duration=20)
                        self.floating_texts.append(FloatingText(enemy.target.x, enemy.target.y - 30, f"-{dmg} HP", NEON_RED))
                        if self.sound_damage: self.sound_damage.play()

            for p in self.particles[:]:
                p.update()
                if p.life <= 0: self.particles.remove(p)

            for ft in self.floating_texts[:]:
                ft.update()
                if ft.life <= 0: self.floating_texts.remove(ft)

            if self.health <= 0:
                self.health = 0
                self.game_state = "GAME_OVER"
                if self.sound_gameover: self.sound_gameover.play()

    def draw_grid(self, surface):
        grid_col = GRID_COLOR
        for x in range(0, self.width, 40):
            pygame.draw.line(surface, grid_col, (x, 0), (x, self.height))
        for y in range(int(self.grid_offset) - 40, self.height + 40, 40):
            pygame.draw.line(surface, grid_col, (0, y), (self.width, y))

    def draw_main_menu(self, surface):
        surface.fill((10, 15, 25))
        self.matrix_rain.draw(surface) # Efek Matrix Rain
        self.draw_grid(surface)

        sub_font = pygame.font.SysFont("Courier", 18, bold=True)

        # Menampilkan Gambar Logo di Menu
        if hasattr(self, 'logo_menu') and self.logo_menu:
            logo_rect = self.logo_menu.get_rect(center=(self.width // 2, self.height // 2 - 50))
            surface.blit(self.logo_menu, logo_rect)
        else:
            title_font = pygame.font.SysFont("Courier", 42, bold=True)
            title_surf = title_font.render("CYBER CORE", True, NEON_CYAN)
            sub_title_surf = sub_font.render("ADVANCED PROTOCOL V1.0", True, (0, 150, 255))
            
            surface.blit(title_surf, title_surf.get_rect(center=(self.width // 2, self.height // 2 - 80)))
            surface.blit(sub_title_surf, sub_title_surf.get_rect(center=(self.width // 2, self.height // 2 - 40)))

        # Teks Instruksi
        if pygame.time.get_ticks() % 1000 < 500:
            start_surf = sub_font.render("> PRESS [ENTER] TO INITIALIZE <", True, NEON_YELLOW)
            surface.blit(start_surf, start_surf.get_rect(center=(self.width // 2, self.height // 2 + 110)))
            
        shop_surf = sub_font.render("Press [S] for TERMINAL SHOP", True, (200, 200, 200))
        surface.blit(shop_surf, shop_surf.get_rect(center=(self.width // 2, self.height // 2 + 150)))

        vol_text = f"VOLUME: {int(self.master_volume * 100)}% (Use UP/DOWN arrows)"
        vol_surf = sub_font.render(vol_text, True, NEON_GREEN)
        surface.blit(vol_surf, vol_surf.get_rect(center=(self.width // 2, self.height - 30)))

    def render(self):
        render_surface = pygame.Surface((self.width, self.height))
        
        if self.game_state == "MENU":
            self.draw_main_menu(render_surface)
        elif self.game_state == "SHOP":
            self.shop_ui.draw(render_surface, self.score)
        else:
            render_surface.fill(BG_COLOR)
            self.draw_grid(render_surface)

            pygame.draw.circle(render_surface, NEON_CYAN, (self.target_x, self.target_y), 30, 2)
            pygame.draw.circle(render_surface, (0, 200, 255), (self.target_x, self.target_y), 8)
            for node in self.nodes: node.draw(render_surface)
            for enemy in self.enemies: enemy.draw(render_surface)
            for p in self.particles: p.draw(render_surface)
            for ft in self.floating_texts: ft.draw(render_surface)

            # --- RENDER TEKS HUD (KIRI ATAS) ---
            font = pygame.font.SysFont("Courier", 18, bold=True)
            render_surface.blit(font.render(f"SCORE: {self.score}", True, TEXT_WHITE), (20, 20))
            render_surface.blit(font.render(f"CORE INTEGRITY: {self.health}/{self.max_health}", True, NEON_GREEN if self.health > 30 else NEON_RED), (20, 45))
            render_surface.blit(font.render(f"SECURITY WAVE: {self.wave}", True, NEON_CYAN), (20, 70))

            pulse_text = "FIREWALL PULSE [READY - PRESS SPACE]" if self.pulse_cooldown <= 0 else f"PULSE COOLDOWN: {math.ceil(self.pulse_cooldown / 60)}s"
            pulse_color = NEON_GREEN if self.pulse_cooldown <= 0 else (100, 100, 100)
            render_surface.blit(font.render(pulse_text, True, pulse_color), (20, 95))

            # --- RENDER LOGO HUD (KIRI BAWAH) ---
            if hasattr(self, 'logo_hud') and self.logo_hud:
                # Diletakkan di pojok kiri bawah agar tidak tabrakan dengan teks Score & HP
                logo_rect = self.logo_hud.get_rect(bottomleft=(20, self.height - 20))
                # Menggunakan alpha agar sedikit transparan saat in-game (opsional)
                self.logo_hud.set_alpha(150) 
                render_surface.blit(self.logo_hud, logo_rect)

            if self.game_state == "GAME_OVER":
                self.game_over_ui.draw(render_surface, self.score)

        if self.fade_alpha > 0:
            self.fade_surface.set_alpha(self.fade_alpha)
            render_surface.blit(self.fade_surface, (0, 0))

        shake_x = random.randint(-self.screen_shake_intensity, self.screen_shake_intensity) if self.screen_shake_timer > 0 else 0
        shake_y = random.randint(-self.screen_shake_intensity, self.screen_shake_intensity) if self.screen_shake_timer > 0 else 0

        self.screen.fill((0, 0, 0))
        self.screen.blit(render_surface, (shake_x, shake_y))
        pygame.display.flip()

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(self.fps)