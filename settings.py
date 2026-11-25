import math
import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame

AIM_WIDTH = 1280
AIM_HEIGHT = 800
AIM_FPS = 60

ROPE_WIDTH = 1200
ROPE_HEIGHT = 700
ROPE_FPS = 60

LAUNCHER_WIDTH = 1200
LAUNCHER_HEIGHT = 720

COLOR_BG = (12, 15, 22)
COLOR_BG_GRID = (24, 30, 44)
COLOR_PANEL_BG = (20, 26, 38)
COLOR_PANEL_BORDER = (46, 58, 82)

CYAN = (0, 228, 255)
CYAN_GLOW = (0, 180, 220)
CYAN_DARK = (0, 110, 150)
GOLD = (255, 205, 45)
GOLD_GLOW = (255, 170, 0)
GREEN = (40, 230, 120)
GREEN_GLOW = (20, 180, 85)
RED = (250, 65, 75)
RED_GLOW = (200, 30, 45)
DARK_RED = (130, 25, 35)
ORANGE = (255, 125, 35)

WHITE = (246, 248, 255)
LIGHT_GRAY = (195, 205, 220)
GRAY = (130, 140, 160)
DARK_GRAY = (35, 42, 58)
BLACK = (5, 7, 12)

STADIUM_SKY_TOP = (16, 24, 52)
STADIUM_SKY_BOTTOM = (55, 45, 80)
STADIUM_LIGHT_BEAM = (255, 255, 220)
STADIUM_FLOODLIGHT = (255, 250, 200)

TURF_GREEN_DARK = (45, 115, 50)
TURF_GREEN_LIGHT = (55, 135, 60)
TURF_LINE = (230, 240, 230)
MUD_BROWN = (90, 60, 35)
MUD_DARK = (60, 40, 25)
MUD_HAZARD = (220, 150, 30)

TEAM_BLUE = (30, 140, 255)
TEAM_BLUE_DARK = (15, 75, 160)
TEAM_BLUE_ACCENT = (120, 210, 255)

TEAM_RED = (245, 60, 50)
TEAM_RED_DARK = (160, 25, 20)
TEAM_RED_ACCENT = (255, 140, 70)

ROPE_FIBER_MAIN = (185, 138, 82)
ROPE_FIBER_DARK = (132, 92, 48)
ROPE_FIBER_LIGHT = (220, 175, 118)

_FONTS = {}

def get_font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        if not pygame.font.get_init():
            pygame.font.init()
        font_families = ["segoeui", "trebuchetms", "arial", "helvetica", "sans-serif"]
        chosen_font = None
        for name in font_families:
            try:
                chosen_font = pygame.font.SysFont(name, size, bold=bold)
                if chosen_font:
                    break
            except Exception:
                continue
        if not chosen_font:
            chosen_font = pygame.font.Font(None, size)
        _FONTS[key] = chosen_font
    return _FONTS[key]

class Button:
    def __init__(self, rect, text, subtext="", color=COLOR_PANEL_BG,
                 hover_color=CYAN_DARK, text_color=WHITE,
                 border_color=COLOR_PANEL_BORDER, border_radius=10):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.subtext = subtext
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.border_radius = border_radius
        self.hover_progress = 0.0
        self.is_hovered = False

    def update(self, mouse_pos, dt):
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        target = 1.0 if self.is_hovered else 0.0
        self.hover_progress += (target - self.hover_progress) * min(1.0, dt * 14)

    def draw(self, surface):
        r = int(self.color[0] + (self.hover_color[0] - self.color[0]) * self.hover_progress)
        g = int(self.color[1] + (self.hover_color[1] - self.color[1]) * self.hover_progress)
        b = int(self.color[2] + (self.hover_color[2] - self.color[2]) * self.hover_progress)
        pygame.draw.rect(surface, (r, g, b), self.rect, border_radius=self.border_radius)

        border_c = CYAN if self.hover_progress > 0.4 else self.border_color
        pygame.draw.rect(surface, border_c, self.rect, width=2, border_radius=self.border_radius)

        font = get_font(20, bold=True)
        small_font = get_font(14)

        if self.subtext:
            text_surf = font.render(self.text, True, self.text_color)
            sub_surf = small_font.render(self.subtext, True, GRAY)
            surface.blit(text_surf, text_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 10)))
            surface.blit(sub_surf, sub_surf.get_rect(center=(self.rect.centerx, self.rect.centery + 12)))
        else:
            text_surf = font.render(self.text, True, self.text_color)
            surface.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.is_hovered

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HIGHSCORES_FILE = os.path.join(BASE_DIR, "highscores.json")
