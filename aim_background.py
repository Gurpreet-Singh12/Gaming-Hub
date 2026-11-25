import math
import os
import random
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import COLOR_BG, COLOR_BG_GRID, CYAN


class AimBackground:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.radar_angle = 0.0
        self.ambient_nodes = [
            {
                "x": random.uniform(0, width),
                "y": random.uniform(90, height),
                "speed": random.uniform(0.15, 0.45),
                "radius": random.uniform(1.2, 2.8),
                "alpha": random.randint(40, 110)
            }
            for _ in range(35)
        ]

    def update(self, dt):
        self.radar_angle = (self.radar_angle + dt * 0.45) % (math.pi * 2)
        for node in self.ambient_nodes:
            node["y"] -= node["speed"] * (dt * 60)
            if node["y"] < 90:
                node["y"] = self.height + random.uniform(5, 20)
                node["x"] = random.uniform(0, self.width)

    def draw(self, surface):
        surface.fill(COLOR_BG)
        grid_size = 54

        # Background grid lines
        for x in range(0, self.width, grid_size):
            pygame.draw.line(surface, COLOR_BG_GRID, (x, 0), (x, self.height), 1)
        for y in range(0, self.height, grid_size):
            pygame.draw.line(surface, COLOR_BG_GRID, (0, y), (self.width, y), 1)

        # Ambient floating digital nodes
        for node in self.ambient_nodes:
            s = int(node["radius"] * 2) + 2
            p_surf = pygame.Surface((s, s), pygame.SRCALPHA)
            pygame.draw.circle(p_surf, (0, 220, 255, node["alpha"]), (s // 2, s // 2), int(node["radius"]))
            surface.blit(p_surf, (int(node["x"]), int(node["y"])))

        # Tactical radar circle in lower play zone
        center_x = self.width // 2
        center_y = (self.height + 85) // 2
        radar_radius = 260
        r_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.circle(r_surf, (0, 225, 255, 12), (center_x, center_y), radar_radius, 1)
        pygame.draw.circle(r_surf, (0, 225, 255, 7), (center_x, center_y), radar_radius // 2, 1)

        # Sweeping radar spoke
        end_x = center_x + math.cos(self.radar_angle) * radar_radius
        end_y = center_y + math.sin(self.radar_angle) * radar_radius
        pygame.draw.line(r_surf, (0, 228, 255, 28), (center_x, center_y), (int(end_x), int(end_y)), 2)

        surface.blit(r_surf, (0, 0))

