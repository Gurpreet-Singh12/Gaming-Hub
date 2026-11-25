import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, Button, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    CYAN, CYAN_DARK, GOLD, RED, DARK_RED, WHITE, GRAY,
    LIGHT_GRAY, TEAM_RED
)
from aim_background import AimBackground

# Connect dedicated start modules for each game
from aim_start import start_screen_aim
from rope_start import start_screen_rope


def game_selector(screen, width, height, clock):
    """
    Main hub launcher allowing the player to choose between Aim Master and Rope Pull.
    Returns: "aim", "rope", or None to exit.
    """
    pygame.mouse.set_visible(True)
    pygame.display.set_caption("My Game Hub - Select Game")

    title_font = get_font(52, bold=True)
    sub_font = get_font(20)
    btn_font = get_font(26, bold=True)
    small_font = get_font(15)

    card_aim = pygame.Rect(width // 2 - 420, 230, 380, 220)
    card_rope = pygame.Rect(width // 2 + 40, 230, 380, 220)
    btn_exit = Button((width // 2 - 120, 520, 240, 56), "EXIT HUB", "", color=COLOR_PANEL_BG, hover_color=DARK_RED)

    bg_engine = AimBackground(width, height)

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        bg_engine.update(dt)

        btn_exit.update(mouse_pos, dt)

        aim_hovered = card_aim.collidepoint(mouse_pos)
        rope_hovered = card_rope.collidepoint(mouse_pos)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key in (pygame.K_1, pygame.K_KP1):
                    return "aim"
                if event.key in (pygame.K_2, pygame.K_KP2):
                    return "rope"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if aim_hovered:
                    return "aim"
                if rope_hovered:
                    return "rope"
                if btn_exit.is_clicked(event):
                    return None

        bg_engine.draw(screen)

        t_surf = title_font.render("ARCADE GAME HUB", True, WHITE)
        screen.blit(t_surf, t_surf.get_rect(center=(width // 2, 90)))
        s_surf = sub_font.render("SELECT YOUR GAME PROTOCOL", True, CYAN)
        screen.blit(s_surf, s_surf.get_rect(center=(width // 2, 145)))

        # 1. Aim Master Card
        bg_aim = CYAN_DARK if aim_hovered else COLOR_PANEL_BG
        border_aim = CYAN if aim_hovered else COLOR_PANEL_BORDER
        pygame.draw.rect(screen, bg_aim, card_aim, border_radius=16)
        pygame.draw.rect(screen, border_aim, card_aim, width=3, border_radius=16)

        c1_title = btn_font.render("[ 1 ] AIM MASTER", True, WHITE)
        screen.blit(c1_title, c1_title.get_rect(center=(card_aim.centerx, card_aim.top + 45)))
        c1_desc1 = small_font.render("Tactical reflex & micro-target precision trainer", True, LIGHT_GRAY)
        c1_desc2 = small_font.render("Classic Attack, Endless Survival & Micro Modes", True, CYAN if aim_hovered else GRAY)
        c1_desc3 = small_font.render("Multipliers, Combo Streaks & S-Rank Mastery", True, GOLD)
        screen.blit(c1_desc1, c1_desc1.get_rect(center=(card_aim.centerx, card_aim.top + 95)))
        screen.blit(c1_desc2, c1_desc2.get_rect(center=(card_aim.centerx, card_aim.top + 130)))
        screen.blit(c1_desc3, c1_desc3.get_rect(center=(card_aim.centerx, card_aim.top + 165)))

        # 2. Rope Pull Card
        bg_rope = (130, 45, 30) if rope_hovered else COLOR_PANEL_BG
        border_rope = RED if rope_hovered else COLOR_PANEL_BORDER
        pygame.draw.rect(screen, bg_rope, card_rope, border_radius=16)
        pygame.draw.rect(screen, border_rope, card_rope, width=3, border_radius=16)

        c2_title = btn_font.render("[ 2 ] ROPE PULL", True, WHITE)
        screen.blit(c2_title, c2_title.get_rect(center=(card_rope.centerx, card_rope.top + 45)))
        c2_desc1 = small_font.render("Clean, simple 2-Player athletic tug-of-war", True, LIGHT_GRAY)
        c2_desc2 = small_font.render("Player 1 [A] vs Player 2 [L] Battle", True, TEAM_RED if rope_hovered else GRAY)
        c2_desc3 = small_font.render("Clean field, smooth rope & animated pullers", True, GOLD)
        screen.blit(c2_desc1, c2_desc1.get_rect(center=(card_rope.centerx, card_rope.top + 95)))
        screen.blit(c2_desc2, c2_desc2.get_rect(center=(card_rope.centerx, card_rope.top + 130)))
        screen.blit(c2_desc3, c2_desc3.get_rect(center=(card_rope.centerx, card_rope.top + 165)))

        btn_exit.draw(screen)

        tip = small_font.render("Click card or press 1 / 2 | ESC to quit", True, GRAY)
        screen.blit(tip, tip.get_rect(center=(width // 2, 630)))

        pygame.display.flip()


def pause_menu(screen, width, height, clock, current_game="aim"):
    """
    Universal pause menu with interconnected game switching.
    Returns: "resume", "restart", "switch", or "menu".
    """
    pygame.mouse.set_visible(True)
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((10, 14, 22, 215))
    screen.blit(overlay, (0, 0))

    switch_text = "SWITCH TO ROPE PULL" if current_game == "aim" else "SWITCH TO AIM MASTER"
    switch_sub = "Play Tug of War" if current_game == "aim" else "Play Reflex Trainer"

    btn_resume = Button((width // 2 - 130, 240, 260, 50), "RESUME", "", color=CYAN_DARK, hover_color=CYAN)
    btn_restart = Button((width // 2 - 130, 305, 260, 50), "RESTART ROUND", "", color=COLOR_PANEL_BG, hover_color=COLOR_PANEL_BORDER)
    btn_switch = Button((width // 2 - 130, 370, 260, 50), switch_text, switch_sub, color=(140, 40, 30), hover_color=RED)
    btn_menu = Button((width // 2 - 130, 435, 260, 50), "MAIN HUB", "Return to Selection", color=COLOR_PANEL_BG, hover_color=DARK_RED)

    title_font = get_font(46, bold=True)

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        btn_resume.update(mouse_pos, dt)
        btn_restart.update(mouse_pos, dt)
        btn_switch.update(mouse_pos, dt)
        btn_menu.update(mouse_pos, dt)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                pygame.mouse.set_visible(False)
                return "resume"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_resume.is_hovered:
                    pygame.mouse.set_visible(False)
                    return "resume"
                elif btn_restart.is_hovered:
                    return "restart"
                elif btn_switch.is_hovered:
                    return "switch"
                elif btn_menu.is_hovered:
                    return "menu"

        title = title_font.render("GAME PAUSED", True, WHITE)
        screen.blit(title, title.get_rect(center=(width // 2, 175)))

        btn_resume.draw(screen)
        btn_restart.draw(screen)
        btn_switch.draw(screen)
        btn_menu.draw(screen)
        pygame.display.flip()
