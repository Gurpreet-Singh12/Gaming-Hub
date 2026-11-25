import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    get_font, Button, COLOR_BG, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    CYAN, GOLD, GREEN, RED, WHITE, GRAY, DARK_GRAY, LIGHT_GRAY
)


def calculate_rank(accuracy, score, avg_reaction_ms):
    if accuracy >= 94.0 and avg_reaction_ms <= 420 and score >= 250:
        return "S", GOLD, "CYBER SNIPER"
    elif accuracy >= 85.0 and avg_reaction_ms <= 500:
        return "A", CYAN, "MARKSMAN"
    elif accuracy >= 75.0:
        return "B", GREEN, "SHARPSHOOTER"
    elif accuracy >= 60.0:
        return "C", (255, 175, 40), "OPERATIVE"
    else:
        return "D", RED, "RECRUIT"


def aim_finish_screen(screen, width, height, clock, results):
    """Debriefing screen for Aim Master with interconnected navigation."""
    if not results:
        return "menu"

    btn_play_again = Button((width // 2 - 390, 560, 240, 56), "PLAY AGAIN", "Replay Mission", color=GREEN, hover_color=(60, 240, 140), text_color=(10, 15, 25))
    btn_switch = Button((width // 2 - 120, 560, 240, 56), "PLAY ROPE PULL", "Switch to Tug of War", color=(150, 45, 30), hover_color=RED, text_color=WHITE)
    btn_menu = Button((width // 2 + 150, 560, 240, 56), "MAIN HUB", "Return to Selection", color=COLOR_PANEL_BG, hover_color=COLOR_PANEL_BORDER, text_color=WHITE)

    title_font = get_font(48, bold=True)
    huge_font = get_font(76, bold=True)
    font = get_font(20, bold=True)
    small_font = get_font(15)

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        btn_play_again.update(mouse_pos, dt)
        btn_switch.update(mouse_pos, dt)
        btn_menu.update(mouse_pos, dt)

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
                if btn_play_again.is_hovered:
                    return "again"
                elif btn_switch.is_hovered:
                    return "switch"
                elif btn_menu.is_hovered:
                    return "menu"

        screen.fill(COLOR_BG)
        for x in range(0, width, 50):
            pygame.draw.line(screen, (24, 30, 44), (x, 0), (x, height), 1)
        for y in range(0, height, 50):
            pygame.draw.line(screen, (24, 30, 44), (0, y), (width, y), 1)

        t_surf = title_font.render("MISSION DEBRIEFING", True, WHITE)
        screen.blit(t_surf, t_surf.get_rect(center=(width // 2, 65)))

        if results.get("is_new_record", False):
            rec_surf = font.render("★ NEW ALL-TIME RECORD ACHIEVED! ★", True, GOLD)
            screen.blit(rec_surf, rec_surf.get_rect(center=(width // 2, 110)))

        card_rect = pygame.Rect(width // 2 - 420, 135, 840, 400)
        pygame.draw.rect(screen, COLOR_PANEL_BG, card_rect, border_radius=16)
        pygame.draw.rect(screen, COLOR_PANEL_BORDER, card_rect, width=2, border_radius=16)

        rank_letter = results["rank"]
        rank_color = results["rank_color"]
        badge_box = pygame.Rect(card_rect.left + 50, card_rect.top + 45, 175, 175)
        pygame.draw.rect(screen, DARK_GRAY, badge_box, border_radius=14)
        pygame.draw.rect(screen, rank_color, badge_box, width=3, border_radius=14)

        r_surf = huge_font.render(rank_letter, True, rank_color)
        screen.blit(r_surf, r_surf.get_rect(center=badge_box.center))

        title_surf = small_font.render(results["rank_title"], True, rank_color)
        screen.blit(title_surf, title_surf.get_rect(center=(badge_box.centerx, badge_box.bottom + 22)))

        c1_x = card_rect.left + 280
        c2_x = card_rect.left + 560
        y_start = card_rect.top + 38
        y_gap = 68

        metrics = [
            ("FINAL SCORE", str(results["score"]), GOLD, c1_x, y_start),
            ("RECORD HIGH", str(results["high_score"]), WHITE, c2_x, y_start),
            ("ACCURACY", f"{results['accuracy']:.1f}%", GREEN if results["accuracy"] >= 80 else WHITE, c1_x, y_start + y_gap),
            ("AVG REACTION", f"{int(results['avg_reaction'])} ms" if results['avg_reaction'] > 0 else "--", CYAN, c2_x, y_start + y_gap),
            ("TARGETS HIT", f"{results['hits']} / {results['clicks']}", WHITE, c1_x, y_start + y_gap * 2),
            ("MAX STREAK", f"{results['best_streak']} Hits", GOLD, c2_x, y_start + y_gap * 2),
        ]

        for lbl, val, color, x, y in metrics:
            screen.blit(small_font.render(lbl, True, GRAY), (x, y))
            screen.blit(font.render(val, True, color), (x, y + 20))

        dist = results.get("hit_distribution", {"bullseye": 0, "mid": 0, "outer": 0})
        dist_str = f"Target Breakdown:  Bullseyes: {dist['bullseye']}  |  Mid Rings: {dist['mid']}  |  Outer Rings: {dist['outer']}"
        dist_surf = small_font.render(dist_str, True, LIGHT_GRAY)
        screen.blit(dist_surf, dist_surf.get_rect(center=(card_rect.centerx, card_rect.bottom - 28)))

        btn_play_again.draw(screen)
        btn_switch.draw(screen)
        btn_menu.draw(screen)

        pygame.display.flip()

