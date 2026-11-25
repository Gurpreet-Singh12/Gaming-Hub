import math
import os
import random
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import TEAM_BLUE, TEAM_RED

# Clean, simple outdoor palette
SKY_TOP = (180, 220, 255)
SKY_BOTTOM = (225, 240, 255)
GRASS_TOP = (90, 190, 95)
GRASS_BOTTOM = (65, 160, 75)
LINE_WHITE = (255, 255, 255)
MUD_COLOR = (140, 100, 65)


class RopeBackground:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.ground_y = int(height * 0.58)

        # Gentle floating clouds
        self.clouds = [
            {"x": 120, "y": 60, "w": 110, "h": 36, "speed": 12},
            {"x": 480, "y": 95, "w": 140, "h": 42, "speed": 8},
            {"x": 860, "y": 50, "w": 100, "h": 32, "speed": 15},
        ]

    def update(self, dt):
        for c in self.clouds:
            c["x"] += c["speed"] * dt
            if c["x"] > self.width + 60:
                c["x"] = -c["w"] - 40

    def draw(self, surface, win_distance=180, rope_offset=0):
        w, h = self.width, self.height
        center_x = w // 2
        ground_y = self.ground_y

        # 1. Clean Sky Gradient
        for y in range(0, ground_y):
            ratio = y / ground_y
            r = int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * ratio)
            g = int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * ratio)
            b = int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (w, y))

        # 2. Simple Soft Clouds
        for c in self.clouds:
            cx, cy, cw, ch = int(c["x"]), int(c["y"]), c["w"], c["h"]
            pygame.draw.ellipse(surface, (255, 255, 255, 210), (cx, cy, cw, ch))
            pygame.draw.circle(surface, (255, 255, 255, 210), (cx + int(cw * 0.35), cy + 4), int(ch * 0.65))
            pygame.draw.circle(surface, (255, 255, 255, 210), (cx + int(cw * 0.65), cy + 2), int(ch * 0.75))

        # 3. Clean Grass Field (solid, clean green with subtle gradient)
        for y in range(ground_y, h):
            ratio = (y - ground_y) / (h - ground_y)
            r = int(GRASS_TOP[0] + (GRASS_BOTTOM[0] - GRASS_TOP[0]) * ratio)
            g = int(GRASS_TOP[1] + (GRASS_BOTTOM[1] - GRASS_TOP[1]) * ratio)
            b = int(GRASS_TOP[2] + (GRASS_BOTTOM[2] - GRASS_TOP[2]) * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (w, y))

        # Field divider line
        pygame.draw.line(surface, (80, 160, 85), (0, ground_y), (w, ground_y), 3)

        # 4. Simple Center Mud Marker (Clean circle/oval in the middle)
        mud_rect = pygame.Rect(center_x - 55, ground_y + 20, 110, h - ground_y - 40)
        pygame.draw.ellipse(surface, MUD_COLOR, mud_rect)
        pygame.draw.ellipse(surface, (115, 80, 50), mud_rect, width=3)

        # 5. Clean Field Lines
        line_top = ground_y + 10
        line_bottom = h - 20

        # Center Neutral Line
        pygame.draw.line(surface, LINE_WHITE, (center_x, line_top), (center_x, line_bottom), 3)

        # Player 1 (Blue) Win Line
        p1_win_x = center_x - win_distance
        pygame.draw.line(surface, TEAM_BLUE, (p1_win_x, line_top), (p1_win_x, line_bottom), 4)

        # Player 2 (Red) Win Line
        p2_win_x = center_x + win_distance
        pygame.draw.line(surface, TEAM_RED, (p2_win_x, line_top), (p2_win_x, line_bottom), 4)

