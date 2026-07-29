import pygame
from src.config import NEON_CYAN, NEON_GREEN, NEON_RED, NEON_YELLOW

class GameOverScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.bg_color = (10, 10, 15)
        self.accent_red = NEON_RED
        self.text_white = (240, 240, 240)
        self.text_gray = (150, 150, 160)
        
        try:
            self.font_title = pygame.font.Font("assets/fonts/arcade.ttf", 54)
            self.font_subtitle = pygame.font.Font("assets/fonts/arcade.ttf", 24)
        except:
            self.font_title = pygame.font.SysFont("Courier", 40, bold=True)
            self.font_subtitle = pygame.font.SysFont("Courier", 20)

    def draw(self, surface, final_score):
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(200)
        overlay.fill(self.bg_color)
        surface.blit(overlay, (0, 0))

        title_surf = self.font_title.render("CRITICAL ERROR: BREACHED", True, self.accent_red)
        title_rect = title_surf.get_rect(center=(self.width // 2, self.height // 2 - 60))
        
        score_surf = self.font_subtitle.render(f"Final Score: {final_score}", True, self.text_white)
        score_rect = score_surf.get_rect(center=(self.width // 2, self.height // 2 + 10))

        restart_surf = self.font_subtitle.render("Press [R] Reboot | [S] Shop | [ESC] Exit", True, self.text_gray)
        restart_rect = restart_surf.get_rect(center=(self.width // 2, self.height // 2 + 70))

        surface.blit(title_surf, title_rect)
        surface.blit(score_surf, score_rect)
        surface.blit(restart_surf, restart_rect)


class ShopScreen:
    def __init__(self, screen_width, screen_height):
        self.width = screen_width
        self.height = screen_height
        self.font_title = pygame.font.SysFont("Courier", 40, bold=True)
        self.font_item = pygame.font.SysFont("Courier", 20, bold=True)
        self.font_info = pygame.font.SysFont("Courier", 16)

    def draw(self, surface, score):
        surface.fill((10, 15, 25))
        
        title = self.font_title.render("TERMINAL SHOP", True, NEON_CYAN)
        surface.blit(title, (self.width//2 - title.get_width()//2, 50))
        
        score_txt = self.font_item.render(f"AVAILABLE DATA (SCORE): {score}", True, NEON_YELLOW)
        surface.blit(score_txt, (self.width//2 - score_txt.get_width()//2, 100))

        # List Upgrades
        items = [
            "[1] Repair Core HP (+25) : 300 Score",
            "[2] Upgrade Node Radius (+5) : 500 Score",
            "[3] Reduce Pulse Cooldown (-10s) : 800 Score",
            "",
            "Press [ESC] to Return to Menu"
        ]

        start_y = 180
        for item in items:
            color = (200, 200, 200) if "Press" not in item else NEON_RED
            item_surf = self.font_item.render(item, True, color)
            surface.blit(item_surf, (self.width//2 - item_surf.get_width()//2, start_y))
            start_y += 40