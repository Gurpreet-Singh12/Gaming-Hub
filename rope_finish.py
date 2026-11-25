import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, Button, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    WHITE, GRAY, DARK_GRAY, LIGHT_GRAY, TEAM_BLUE, TEAM_RED,
    GOLD, GREEN, CYAN, CYAN_DARK
)


def rope_finish_screen(screen, width, height, clock, winner, scores):
    """Simple & clean finish screen for Tug of War with interconnected actions."""
    btn_rematch = Button((width // 2 - 370, 520, 230, 54), "PLAY AGAIN", "Next Round", color=GREEN, hover_color=(50, 230, 130), text_color=(10, 15, 25))
    btn_switch = Button((width // 2 - 115, 520, 230, 54), "PLAY AIM MASTER", "Switch to Reflex", color=CYAN_DARK, hover_color=CYAN, text_color=WHITE)
    btn_hub = Button((width // 2 + 140, 520, 230, 54), "GAME HUB", "Return to Selection", color=COLOR_PANEL_BG, hover_color=COLOR_PANEL_BORDER, text_color=WHITE)

    title_font = get_font(46, bold=True)
    sub_font = get_font(22, bold=True)
    font = get_font(22, bold=True)
    small_font = get_font(15)

    if winner == 1:
        win_text = "PLAYER 1 WINS!"
        win_sub = "BLUE TEAM TAKES THE ROUND"
        win_color = TEAM_BLUE
    elif winner == 2:
        win_text = "PLAYER 2 WINS!"
        win_sub = "RED TEAM TAKES THE ROUND"
        win_color = TEAM_RED
    else:
        win_text = "IT'S A DRAW!"
        win_sub = "EVEN MATCH AT TIME LIMIT"
        win_color = GOLD

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        btn_rematch.update(mouse_pos, dt)
        btn_switch.update(mouse_pos, dt)
        btn_hub.update(mouse_pos, dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                    return "again"
                elif event.key == pygame.K_TAB:
                    return "switch"
                elif event.key == pygame.K_ESCAPE:
                    return "menu"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_rematch.is_hovered:
                    return "again"
                if btn_switch.is_hovered:
                    return "switch"
                if btn_hub.is_hovered:
                    return "menu"

        # Clean dark background
        screen.fill((16, 22, 34))

        # Card container
        card_rect = pygame.Rect(width // 2 - 350, 100, 700, 380)
        pygame.draw.rect(screen, (24, 32, 48), card_rect, border_radius=16)
        pygame.draw.rect(screen, win_color, card_rect, width=2, border_radius=16)

        # Winner Announcement
        w_surf = title_font.render(win_text, True, win_color)
        screen.blit(w_surf, w_surf.get_rect(center=(width // 2, card_rect.top + 60)))

        s_surf = sub_font.render(win_sub, True, WHITE)
        screen.blit(s_surf, s_surf.get_rect(center=(width // 2, card_rect.top + 115)))

        # Series Score Tally Box
        score_box = pygame.Rect(card_rect.left + 70, card_rect.top + 165, card_rect.width - 140, 110)
        pygame.draw.rect(screen, DARK_GRAY, score_box, border_radius=10)
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, score_box, width=1, border_radius=10)

        screen.blit(small_font.render("SERIES SCORE", True, GRAY), (score_box.centerx - 45, score_box.top + 14))

        p1_tally = title_font.render(f"P1: {scores['p1']}", True, TEAM_BLUE)
        screen.blit(p1_tally, p1_tally.get_rect(center=(score_box.left + 130, score_box.centery + 10)))

        vs_tally = font.render("VS", True, GRAY)
        screen.blit(vs_tally, vs_tally.get_rect(center=(score_box.centerx, score_box.centery + 10)))

        p2_tally = title_font.render(f"P2: {scores['p2']}", True, TEAM_RED)
        screen.blit(p2_tally, p2_tally.get_rect(center=(score_box.right - 130, score_box.centery + 10)))

        tip = small_font.render("Press SPACE for Rematch | TAB to switch game | [ESC] Hub", True, LIGHT_GRAY)
        screen.blit(tip, tip.get_rect(center=(width // 2, card_rect.bottom - 40)))

        btn_rematch.draw(screen)
        btn_switch.draw(screen)
        btn_hub.draw(screen)

        pygame.display.flip()

