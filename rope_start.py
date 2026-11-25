import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, Button, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    WHITE, GRAY, TEAM_BLUE, TEAM_RED, GOLD, RED
)
from rope_background import RopeBackground


def start_screen_rope(screen, width, height, clock):
    """Simple & clean start screen for Tug of War."""
    pygame.mouse.set_visible(True)
    pygame.display.set_caption("Rope Pull - Tug of War")

    bg_engine = RopeBackground(width, height)
    title_font = get_font(48, bold=True)
    sub_font = get_font(18)
    font = get_font(20, bold=True)
    small_font = get_font(15)

    btn_start = Button((width // 2 - 130, 520, 260, 58), "START MATCH", "Ready to Pull!", color=(160, 45, 30), hover_color=RED, text_color=WHITE)
    btn_back = Button((width // 2 - 80, 595, 160, 40), "BACK", "", color=COLOR_PANEL_BG, hover_color=COLOR_PANEL_BORDER)

    card_p1 = pygame.Rect(width // 2 - 380, 220, 340, 210)
    card_p2 = pygame.Rect(width // 2 + 40, 220, 340, 210)

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        bg_engine.update(dt)

        btn_start.update(mouse_pos, dt)
        btn_back.update(mouse_pos, dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    return True
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_start.is_hovered:
                    return True
                if btn_back.is_hovered:
                    return False

        bg_engine.draw(screen, win_distance=180, rope_offset=0)

        # Soft overlay
        tint = pygame.Surface((width, height), pygame.SRCALPHA)
        tint.fill((20, 26, 38, 140))
        screen.blit(tint, (0, 0))

        t_surf = title_font.render("ROPE PULL: TUG OF WAR", True, WHITE)
        screen.blit(t_surf, t_surf.get_rect(center=(width // 2, 90)))
        s_surf = sub_font.render("2-PLAYER ARCADE DUEL", True, GOLD)
        screen.blit(s_surf, s_surf.get_rect(center=(width // 2, 138)))

        # Player 1 Card (Blue)
        pygame.draw.rect(screen, (28, 36, 52), card_p1, border_radius=12)
        pygame.draw.rect(screen, TEAM_BLUE, card_p1, width=2, border_radius=12)
        screen.blit(font.render("PLAYER 1 (BLUE)", True, TEAM_BLUE), (card_p1.left + 22, card_p1.top + 22))
        screen.blit(small_font.render("Pull Key: Tap 'A' rapidly", True, WHITE), (card_p1.left + 22, card_p1.top + 65))
        screen.blit(small_font.render("Goal: Pull red flag to Blue line", True, (210, 220, 235)), (card_p1.left + 22, card_p1.top + 105))
        screen.blit(small_font.render("Tip: Fast rhythmic tapping wins!", True, GOLD), (card_p1.left + 22, card_p1.top + 145))

        # Player 2 Card (Red)
        pygame.draw.rect(screen, (28, 36, 52), card_p2, border_radius=12)
        pygame.draw.rect(screen, TEAM_RED, card_p2, width=2, border_radius=12)
        screen.blit(font.render("PLAYER 2 (RED)", True, TEAM_RED), (card_p2.left + 22, card_p2.top + 22))
        screen.blit(small_font.render("Pull Key: Tap 'L' rapidly", True, WHITE), (card_p2.left + 22, card_p2.top + 65))
        screen.blit(small_font.render("Goal: Pull red flag to Red line", True, (210, 220, 235)), (card_p2.left + 22, card_p2.top + 105))
        screen.blit(small_font.render("Tip: Counter-pull when rival tires!", True, GOLD), (card_p2.left + 22, card_p2.top + 145))

        btn_start.draw(screen)
        btn_back.draw(screen)

        tip = small_font.render("Press SPACE or click START MATCH | [ESC] Back", True, GRAY)
        screen.blit(tip, tip.get_rect(center=(width // 2, 655)))
        pygame.display.flip()

