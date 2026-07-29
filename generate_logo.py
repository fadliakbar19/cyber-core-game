import pygame
import os
import math

def draw_regular_polygon(surface, color, center, radius, num_sides, angle_offset=0, width=0):
    """Fungsi bantuan untuk menggambar bentuk geometris (segi-N)"""
    points = []
    for i in range(num_sides):
        angle = math.radians(360 / num_sides * i + angle_offset)
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        points.append((x, y))
    pygame.draw.polygon(surface, color, points, width)

def create_logo():
    pygame.init()
    
    # Ukuran logo diperbesar sedikit agar detailnya tajam
    width, height = 600, 350
    logo_surface = pygame.Surface((width, height), pygame.SRCALPHA)
    
    # --- COLOR PALETTE (Modern Cyberpunk) ---
    NEON_CYAN = (0, 255, 200)
    NEON_PINK = (255, 0, 150)
    NEON_BLUE = (0, 150, 255)
    WHITE = (255, 255, 255)
    
    center_x, center_y = width // 2, height // 2 - 40

    # ==========================================
    # 1. MENGGAMBAR MODERN CYBER CORE EMBLEM
    # ==========================================
    
    # A. Outer Tech HUD Ring (Lingkaran Putus-putus ala Radar Sci-Fi)
    for i in range(0, 360, 15):
        if i % 90 != 0: # Melewati beberapa titik agar terbentuk pola HUD
            start_angle = math.radians(i)
            end_angle = math.radians(i + 8)
            rect = pygame.Rect(center_x - 85, center_y - 85, 170, 170)
            pygame.draw.arc(logo_surface, NEON_BLUE, rect, start_angle, end_angle, 2)

    # B. Efek Glow Hexagon Lapis demi Lapis
    for r in range(65, 45, -3):
        # Menghitung transparansi agar semakin ke luar semakin pudar
        alpha = int((1 - (r - 45) / 20) * 40)
        glow_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        draw_regular_polygon(glow_surf, (*NEON_CYAN, alpha), (center_x, center_y), r, 6, 30, 0)
        logo_surface.blit(glow_surf, (0, 0))

    # C. Bingkai Hexagon Utama
    draw_regular_polygon(logo_surface, NEON_PINK, (center_x, center_y), 55, 6, 30, 3)
    draw_regular_polygon(logo_surface, NEON_CYAN, (center_x, center_y), 46, 6, 30, 2)

    # D. Core Inti (Solid Hexagon di tengah)
    draw_regular_polygon(logo_surface, WHITE, (center_x, center_y), 18, 6, 30, 0)
    
    # E. Aksen Garis Crosshair / Circuit
    pygame.draw.line(logo_surface, NEON_CYAN, (center_x - 100, center_y), (center_x - 65, center_y), 2)
    pygame.draw.line(logo_surface, NEON_CYAN, (center_x + 65, center_y), (center_x + 100, center_y), 2)
    pygame.draw.line(logo_surface, NEON_PINK, (center_x, center_y - 100), (center_x, center_y - 65), 2)
    pygame.draw.line(logo_surface, NEON_PINK, (center_x, center_y + 65), (center_x, center_y + 100), 2)

    # ==========================================
    # 2. TYPOGRAPHY & GLITCH EFFECT
    # ==========================================
    try:
        title_font = pygame.font.Font("assets/fonts/arcade.ttf", 72)
        sub_font = pygame.font.Font("assets/fonts/arcade.ttf", 22)
    except:
        title_font = pygame.font.SysFont("Courier", 66, bold=True)
        sub_font = pygame.font.SysFont("Courier", 22, bold=True)

    title_str = "CYBER CORE"
    
    # Efek Teks Glitch / RGB Split (Merah ke Kiri, Biru ke Kanan)
    title_red = title_font.render(title_str, True, (255, 0, 80))
    title_blue = title_font.render(title_str, True, (0, 200, 255))
    title_main = title_font.render(title_str, True, WHITE)

    # Offset koordinat untuk efek glitch
    t_rect_red = title_red.get_rect(center=(center_x - 4, center_y + 90))
    t_rect_blue = title_blue.get_rect(center=(center_x + 4, center_y + 90))
    t_rect_main = title_main.get_rect(center=(center_x, center_y + 90))

    # Tumpuk layer teks
    logo_surface.blit(title_red, t_rect_red)
    logo_surface.blit(title_blue, t_rect_blue)
    logo_surface.blit(title_main, t_rect_main)

    # Subtitle dengan aksen Tech Brackets
    sub_str = "[ ADVANCED PROTOCOL V1.0 ]"
    sub_text = sub_font.render(sub_str, True, NEON_CYAN)
    
    # Tambahkan efek Drop Shadow pada Subtitle agar teks menonjol
    sub_shadow = sub_font.render(sub_str, True, (0, 50, 100))
    
    s_rect = sub_text.get_rect(center=(center_x, center_y + 140))
    s_rect_shadow = sub_shadow.get_rect(center=(center_x + 2, center_y + 142))
    
    logo_surface.blit(sub_shadow, s_rect_shadow)
    logo_surface.blit(sub_text, s_rect)

    # ==========================================
    # 3. SIMPAN GAMBAR
    # ==========================================
    os.makedirs("assets/images", exist_ok=True)
    save_path = "assets/images/logo.png"
    pygame.image.save(logo_surface, save_path)
    
    print(f"✅ Logo PRO berhasil dibuat dan disimpan di: {save_path}")
    print("Sekarang cek main menu game-mu, pasti jauh lebih gokil!")
    
    pygame.quit()

if __name__ == "__main__":
    create_logo()