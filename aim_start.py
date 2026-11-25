import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, Button, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    CYAN, CYAN_DARK, GOLD, WHITE, GRAY
)
from aim_background import AimBackground


def start_screen_aim(screen, width, height, clock, highscores):
    """Start screen for Aim Master."""
    pygame.mouse.set_visible(True)
    pygame.display.set_caption("Aim Master - Tactical Reflex Challenge")

    selected_mode = "classic"
    time_options = [10, 20, 30, 40, 50, 60]
    selected_duration = 10

    btn_classic = Button((width // 2 - 310, 230, 190, 56), "CLASSIC", "Speed Attack")
    btn_survival = Button((width // 2 - 95, 230, 190, 56), "SURVIVAL", "One-Life Reflex")
    btn_precision = Button((width // 2 + 120, 230, 190, 56), "PRECISION", "Micro Targets")
    btn_start = Button((width // 2 - 130, 520, 260, 60), "START MISSION", "", color=CYAN_DARK, hover_color=CYAN, text_color=WHITE)

    bg_engine = AimBackground(width, height)
    title_font = get_font(52, bold=True)
    sub_font = get_font(18)
    small_font = get_font(15)

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        bg_engine.update(dt)

        btn_classic.update(mouse_pos, dt)
        btn_survival.update(mouse_pos, dt)
        btn_precision.update(mouse_pos, dt)
        btn_start.update(mouse_pos, dt)

        btn_classic.border_color = CYAN if selected_mode == "classic" else COLOR_PANEL_BORDER
        btn_survival.border_color = CYAN if selected_mode == "survival" else COLOR_PANEL_BORDER
        btn_precision.border_color = CYAN if selected_mode == "precision" else COLOR_PANEL_BORDER

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    idx = time_options.index(selected_duration)
                    selected_duration = time_options[(idx - 1) % len(time_options)]
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    idx = time_options.index(selected_duration)
                    selected_duration = time_options[(idx + 1) % len(time_options)]
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return selected_mode, selected_duration
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_classic.is_hovered:
                    selected_mode = "classic"
                elif btn_survival.is_hovered:
                    selected_mode = "survival"
                elif btn_precision.is_hovered:
                    selected_mode = "precision"
                elif btn_start.is_hovered:
                    return selected_mode, selected_duration
                else:
                    for i, seconds in enumerate(time_options):
                        rect = pygame.Rect(width // 2 - 270 + i * 92, 440, 82, 42)
                        if rect.collidepoint(mouse_pos):
                            selected_duration = seconds

        bg_engine.draw(screen)

        t_surf = title_font.render("AIM MASTER", True, WHITE)
        screen.blit(t_surf, t_surf.get_rect(center=(width // 2, 85)))
        s_surf = sub_font.render("TACTICAL REFLEX & HIGH-VISIBILITY TARGET TRAINER", True, CYAN)
        screen.blit(s_surf, s_surf.get_rect(center=(width // 2, 130)))

        label = small_font.render("SELECT PROTOCOL", True, GRAY)
        screen.blit(label, label.get_rect(center=(width // 2, 195)))

        btn_classic.draw(screen)
        btn_survival.draw(screen)
        btn_precision.draw(screen)

        if selected_mode == "survival":
            info = small_font.render("Endless mode: Targets expire safely, but a single miss ends your run.", True, GOLD)
        elif selected_mode == "classic":
            info = small_font.render(f"{selected_duration}-second speed attack. Hit green bullseyes for 10 pts & x3 combos.", True, GOLD)
        else:
            info = small_font.render(f"{selected_duration}-second micro-target round. Targets shrink dynamically as score climbs.", True, CYAN)
        screen.blit(info, info.get_rect(center=(width // 2, 350)))

        time_lbl = small_font.render("ROUND TIME", True, GRAY)
        screen.blit(time_lbl, time_lbl.get_rect(center=(width // 2, 405)))
        for i, seconds in enumerate(time_options):
            rect = pygame.Rect(width // 2 - 270 + i * 92, 440, 82, 42)
            sel = (seconds == selected_duration)
            pygame.draw.rect(screen, CYAN_DARK if sel else COLOR_PANEL_BG, rect, border_radius=8)
            pygame.draw.rect(screen, CYAN if sel else COLOR_PANEL_BORDER, rect, 2, border_radius=8)
            txt = small_font.render(f"{seconds}s", True, WHITE)
            screen.blit(txt, txt.get_rect(center=rect.center))

        score_key = f"classic_{selected_duration}" if selected_mode == "classic" else selected_mode
        best = highscores.get(score_key, 0)
        hs_surf = small_font.render(f"RECORD HIGH SCORE ({score_key.upper()}): {best}", True, GOLD)
        screen.blit(hs_surf, hs_surf.get_rect(center=(width // 2, 605)))

        btn_start.draw(screen)

        tip_surf = small_font.render("CONTROLS: Mouse Aim & Click | Left/Right: Time | [P / ESC] Pause", True, GRAY)
        screen.blit(tip_surf, tip_surf.get_rect(center=(width // 2, 675)))
        pygame.display.flip()

