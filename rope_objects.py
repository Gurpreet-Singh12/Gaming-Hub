import math
import os
import random
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, TEAM_BLUE, TEAM_BLUE_ACCENT, TEAM_BLUE_DARK,
    TEAM_RED, TEAM_RED_ACCENT, TEAM_RED_DARK,
    WHITE, GRAY, COLOR_PANEL_BG, COLOR_PANEL_BORDER, GOLD, RED
)

ROPE_COLOR = (185, 140, 85)
ROPE_DARK = (130, 95, 50)


class SimpleDust:
    """Lightweight clean dust particle when pulling."""
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(-1.8, -0.6)
        self.radius = random.uniform(3.0, 5.5)
        self.lifetime = 0.35
        self.max_lifetime = 0.35

    def update(self, dt):
        self.x += self.vx * (dt * 60)
        self.y += self.vy * (dt * 60)
        self.lifetime -= dt
        return self.lifetime > 0

    def draw(self, surface):
        if self.lifetime <= 0:
            return
        alpha = int(180 * (self.lifetime / self.max_lifetime))
        r = int(self.radius * (self.lifetime / self.max_lifetime)) + 1
        s = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (180, 160, 130, alpha), (r + 1, r + 1), r)
        surface.blit(s, (int(self.x - r), int(self.y - r)))


class SimplePuller:
    def __init__(self, team_id, is_left):
        self.team_id = team_id
        self.is_left = is_left
        self.pull_timer = 0.0
        self.dust_particles = []

    def trigger_pull(self, x, y):
        self.pull_timer = 0.20
        # Emit simple dust puffs at feet
        dir_mult = 1 if self.is_left else -1
        for _ in range(4):
            self.dust_particles.append(SimpleDust(x - 25 * dir_mult, y + 40))

    def update(self, dt):
        if self.pull_timer > 0:
            self.pull_timer = max(0.0, self.pull_timer - dt)
        self.dust_particles = [p for p in self.dust_particles if p.update(dt)]

    def draw(self, surface, x, y, tension_ratio=0.0, is_winner=False, is_loser=False):
        # Draw dust under feet
        for p in self.dust_particles:
            p.draw(surface)

        direction = 1 if self.is_left else -1
        is_pulling = self.pull_timer > 0

        # Team colors
        if self.team_id == 1:
            main_color = TEAM_BLUE
            accent_color = TEAM_BLUE_ACCENT
            dark_color = TEAM_BLUE_DARK
            jersey_num = "1"
        else:
            main_color = TEAM_RED
            accent_color = TEAM_RED_ACCENT
            dark_color = TEAM_RED_DARK
            jersey_num = "2"

        skin_color = (248, 205, 165)

        # Dynamic lean angle
        lean_angle = 16 if self.is_left else -16
        if is_pulling:
            lean_angle += (10 if self.is_left else -10)
        lean_angle += tension_ratio * (8 if self.is_left else -8)

        if is_loser:
            lean_angle = -22 if self.is_left else 22  # Falling forward

        rad = math.radians(lean_angle)
        cos_l = math.cos(rad)
        sin_l = math.sin(rad)

        hip_x = x
        hip_y = y + 16

        # 1. Clean Legs & Boots
        rear_x = hip_x - 28 * direction
        front_x = hip_x + 12 * direction
        foot_y = y + 42

        # Rear braced leg
        pygame.draw.line(surface, (35, 42, 55), (hip_x, hip_y), (rear_x, foot_y), 8)
        pygame.draw.rect(surface, (20, 24, 30), (rear_x - 8, foot_y - 4, 16, 8), border_radius=3)

        # Front leg
        pygame.draw.line(surface, (35, 42, 55), (hip_x, hip_y), (front_x, foot_y), 8)
        pygame.draw.rect(surface, (20, 24, 30), (front_x - 4, foot_y - 4, 16, 8), border_radius=3)

        # 2. Torso with Jersey
        chest_x = hip_x - sin_l * 36
        chest_y = hip_y - cos_l * 36

        pygame.draw.line(surface, main_color, (hip_x, hip_y), (chest_x, chest_y), 16)
        pygame.draw.line(surface, dark_color, (hip_x, hip_y), (chest_x, chest_y), 5)

        # Number on chest
        font = get_font(13, bold=True)
        num_surf = font.render(jersey_num, True, WHITE)
        surface.blit(num_surf, num_surf.get_rect(center=(int((hip_x + chest_x) / 2), int((hip_y + chest_y) / 2))))

        # 3. Clean Head with Cap/Bandana
        head_x = chest_x - sin_l * 18
        head_y = chest_y - cos_l * 18
        head_radius = 13
        pygame.draw.circle(surface, skin_color, (int(head_x), int(head_y)), head_radius)

        # Cap / Bandana on top
        cap_rect = pygame.Rect(int(head_x - head_radius), int(head_y - head_radius), head_radius * 2, head_radius)
        pygame.draw.arc(surface, accent_color, cap_rect.inflate(2, 2), 0, math.pi, 5)

        # Face (Eyes)
        eye_x = int(head_x + direction * 5)
        eye_y = int(head_y - 1)
        if is_loser:
            # Dizzy cross eyes
            pygame.draw.line(surface, (30, 30, 30), (eye_x - 3, eye_y - 3), (eye_x + 3, eye_y + 3), 2)
            pygame.draw.line(surface, (30, 30, 30), (eye_x - 3, eye_y + 3), (eye_x + 3, eye_y - 3), 2)
        else:
            # Determined eye
            pygame.draw.circle(surface, (30, 30, 30), (eye_x, eye_y), 3)

        # 4. Arms gripping the rope
        reach = 18 * direction if not is_pulling else 10 * direction
        hand_x = chest_x + reach
        hand_y = y

        pygame.draw.line(surface, skin_color, (chest_x, chest_y), (hand_x, hand_y), 7)
        pygame.draw.circle(surface, main_color, (int(hand_x), int(hand_y)), 6)


# Backwards compatibility alias
AnimatedPuller = SimplePuller


def draw_simple_rope(surface, p1_x, p2_x, rope_y, rope_offset, tension_jitter=0.0):
    """Clean, smooth rope with natural catenary sag and dynamic red flag."""
    num_pts = 40
    dx = (p2_x - p1_x) / num_pts
    sag_amount = max(3.0, 12.0 - abs(rope_offset) * 0.04)

    points = []
    for i in range(num_pts + 1):
        x = p1_x + i * dx
        norm_x = (i / num_pts) * 2 - 1
        curve_sag = (1.0 - norm_x * norm_x) * sag_amount
        jitter = (math.sin(i * 3 + tension_jitter) * 1.5) if tension_jitter > 0 else 0
        points.append((int(x), int(rope_y + curve_sag + jitter)))

    # Draw main rope line
    for i in range(len(points) - 1):
        pygame.draw.line(surface, ROPE_COLOR, points[i], points[i + 1], 10)
        pygame.draw.line(surface, ROPE_DARK, (points[i][0], points[i][1] + 2), (points[i + 1][0], points[i + 1][1] + 2), 3)

    # Center Flag with flutter
    center_idx = len(points) // 2
    knot_x = int(points[center_idx][0] + rope_offset)
    knot_y = int(points[center_idx][1])

    # Center tied knot
    pygame.draw.circle(surface, (140, 95, 55), (knot_x, knot_y), 9)

    # Red ribbon flag hanging down
    flutter = math.sin(pygame.time.get_ticks() * 0.016) * 6
    flag_pts = [
        (knot_x - 3, knot_y),
        (knot_x + 3, knot_y),
        (knot_x + 10 + flutter, knot_y + 32),
        (knot_x + flutter, knot_y + 38),
        (knot_x - 10 + flutter, knot_y + 32),
    ]
    pygame.draw.polygon(surface, RED, flag_pts)
    pygame.draw.circle(surface, GOLD, (knot_x, knot_y), 4)


# Backwards compatibility alias
draw_braided_rope = draw_simple_rope


class SimpleKeyPrompt:
    """Clean, simple arcade key prompt displaying [ A ] and [ L ]."""
    def __init__(self, x, y, key_char, label, primary_color, accent_color):
        self.x = x
        self.y = y
        self.key_char = key_char
        self.label = label
        self.primary_color = primary_color
        self.accent_color = accent_color
        self.press_timer = 0.0

    def press(self):
        self.press_timer = 0.16

    def update(self, dt):
        if self.pull_press_timer_check():
            self.press_timer = max(0.0, self.press_timer - dt)

    def pull_press_timer_check(self):
        return self.press_timer > 0

    def draw(self, surface):
        is_pressed = self.press_timer > 0
        w, h = 95, 56
        press_offset = 4 if is_pressed else 0
        rect = pygame.Rect(self.x - w // 2, self.y - h // 2 + press_offset, w, h)

        # Button background
        if not is_pressed:
            pygame.draw.rect(surface, (20, 30, 45), (rect.x, rect.y + 5, w, h), border_radius=10)

        c = self.accent_color if is_pressed else self.primary_color
        pygame.draw.rect(surface, c, rect, border_radius=10)
        pygame.draw.rect(surface, WHITE, rect, width=2, border_radius=10)

        font = get_font(24, bold=True)
        small_font = get_font(12, bold=True)
        key_surf = font.render(self.key_char, True, WHITE)
        surface.blit(key_surf, key_surf.get_rect(center=(rect.centerx, rect.centery - 5)))

        lbl_surf = small_font.render(self.label, True, (240, 245, 255))
        surface.blit(lbl_surf, lbl_surf.get_rect(center=(rect.centerx, rect.centery + 15)))


# Backwards compatibility alias
ArcadeKeyPrompt = SimpleKeyPrompt


def draw_simple_rope_hud(surface, width, time_left, scores, rope_offset, win_distance):
    """Clean, uncluttered Tug of War dashboard."""
    center_x = width // 2
    hud_bg = pygame.Rect(center_x - 260, 15, 520, 62)
    pygame.draw.rect(surface, (25, 32, 45), hud_bg, border_radius=12)
    pygame.draw.rect(surface, (55, 68, 90), hud_bg, width=2, border_radius=12)

    font = get_font(22, bold=True)
    time_color = RED if time_left < 3.0 else GOLD
    timer_txt = font.render(f"{time_left:.1f}s", True, time_color)
    surface.blit(timer_txt, timer_txt.get_rect(center=(center_x, hud_bg.centery - 8)))

    # Team Scores
    p1_score = font.render(f"P1: {scores['p1']}", True, TEAM_BLUE)
    surface.blit(p1_score, (hud_bg.left + 25, hud_bg.centery - 10))

    p2_score = font.render(f"P2: {scores['p2']}", True, TEAM_RED)
    surface.blit(p2_score, p2_score.get_rect(right=hud_bg.right - 25, centery=hud_bg.centery - 10))

    # Tension Meter Bar
    bar_w = 340
    bar_h = 8
    bar_rect = pygame.Rect(center_x - bar_w // 2, hud_bg.bottom - 16, bar_w, bar_h)
    pygame.draw.rect(surface, (15, 20, 28), bar_rect, border_radius=4)

    # Center marker
    pygame.draw.line(surface, GRAY, (center_x, bar_rect.top - 2), (center_x, bar_rect.bottom + 2), 2)

    # Dynamic needle indicator
    ratio = max(-1.0, min(1.0, rope_offset / win_distance))
    needle_x = int(center_x + ratio * (bar_w // 2))
    needle_c = TEAM_BLUE if ratio < 0 else TEAM_RED
    pygame.draw.circle(surface, needle_c, (needle_x, bar_rect.centery), 7)
    pygame.draw.circle(surface, WHITE, (needle_x, bar_rect.centery), 3)


# Backwards compatibility alias
draw_rope_hud = draw_simple_rope_hud

