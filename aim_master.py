import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    AIM_WIDTH, AIM_HEIGHT, AIM_FPS, get_font, CYAN, GOLD, GREEN, RED, WHITE, GRAY
)
from aim_background import AimBackground
from aim_objects import (
    spawn_safe_target, AimFXManager, Crosshair, draw_aim_hud
)
from aim_start import start_screen_aim
from start import pause_menu
from aim_finish import aim_finish_screen, calculate_rank
from finish import load_highscores, save_highscores

HUD_HEIGHT = 85
PLAY_BOUNDS = (0, AIM_WIDTH, HUD_HEIGHT, AIM_HEIGHT)


def get_combo_multiplier(streak):
    if streak >= 12:
        return 3.0
    elif streak >= 7:
        return 2.0
    elif streak >= 3:
        return 1.5
    return 1.0


def play_aim_round(screen, clock, mode="classic", duration=10, highscores=None):
    if highscores is None:
        highscores = load_highscores()

    pygame.mouse.set_visible(False)
    fx_mgr = AimFXManager()
    crosshair = Crosshair()
    bg_engine = AimBackground(AIM_WIDTH, AIM_HEIGHT)

    font = get_font(22, bold=True)
    small_font = get_font(15)
    title_font = get_font(44, bold=True)

    score = 0
    hits = 0
    clicks = 0
    streak = 0
    best_streak = 0
    reaction_times = []
    hit_distribution = {"bullseye": 0, "mid": 0, "outer": 0}

    max_lives = 5
    lives = max_lives
    base_radius = 40 if mode != "precision" else 26
    current_radius = base_radius

    targets = [spawn_safe_target(mode, current_radius, PLAY_BOUNDS, [])]
    start_ticks = pygame.time.get_ticks()
    running = True

    while running:
        dt = clock.tick(AIM_FPS) / 1000.0
        current_ticks = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()

        crosshair.update(mouse_pos, dt)
        bg_engine.update(dt)

        if mode == "survival":
            time_left = 0.0
        else:
            time_left = duration - (current_ticks - start_ticks) / 1000.0
            if time_left <= 0:
                running = False

        if mode == "precision":
            current_radius = max(14, int(base_radius - (score // 70) * 2))
        else:
            current_radius = max(20, int(base_radius - (score // 160) * 2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                action = pause_menu(screen, AIM_WIDTH, AIM_HEIGHT, clock, current_game="aim")
                if action == "restart":
                    return play_aim_round(screen, clock, mode, duration, highscores)
                elif action in ("menu", "switch"):
                    return {"exit_action": action}

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                clicks += 1
                hit_target = False

                for tgt in reversed(targets):
                    result = tgt.check_hit(mouse_pos)
                    if result.hit:
                        hit_target = True
                        crosshair.shoot(is_hit=True)
                        hits += 1
                        streak += 1
                        best_streak = max(best_streak, streak)
                        reaction_times.append(result.reaction_ms)
                        hit_distribution[result.ring] += 1

                        combo_mult = get_combo_multiplier(streak)
                        earned = int(result.points * combo_mult)
                        score += earned

                        if result.ring == "bullseye":
                            fx_mgr.add_burst(tgt.x, tgt.y, GREEN, count=22, speed_max=6.2)
                            fx_mgr.add_floating_text(f"+{earned} BULLSEYE!", tgt.x, tgt.y - 14, GREEN, font)
                        elif result.ring == "mid":
                            fx_mgr.add_burst(tgt.x, tgt.y, GOLD, count=16, speed_max=4.8)
                            fx_mgr.add_floating_text(f"+{earned}", tgt.x, tgt.y - 12, GOLD, font)
                        else:
                            fx_mgr.add_burst(tgt.x, tgt.y, (255, 120, 45), count=10, speed_max=3.6)
                            fx_mgr.add_floating_text(f"+{earned}", tgt.x, tgt.y - 10, WHITE, font)

                        if streak in (3, 7, 12):
                            fx_mgr.add_floating_text(f"COMBO x{combo_mult:.1f}!", AIM_WIDTH // 2, 135, CYAN, title_font)
                        break

                if not hit_target:
                    crosshair.shoot(is_hit=False)
                    streak = 0
                    fx_mgr.trigger_shake(4.0, 0.15)
                    if mode == "survival":
                        fx_mgr.add_floating_text("MISSED — RUN TERMINATED", mouse_pos[0], mouse_pos[1] - 15, RED, font)
                        running = False
                    else:
                        lives -= 1
                        fx_mgr.add_floating_text("MISS! -1 LIFE", mouse_pos[0], mouse_pos[1] - 15, RED, font)
                        if lives <= 0:
                            running = False

        expired_targets = []
        for tgt in targets:
            tgt.update(dt, bounds=PLAY_BOUNDS)
            if not tgt.is_alive:
                expired_targets.append(tgt)

        for exp in expired_targets:
            if exp in targets:
                targets.remove(exp)
                streak = 0
                fx_mgr.add_floating_text("TARGET EXPIRED", exp.x, exp.y - 10, GRAY, small_font)

        target_cap = 1
        if score >= 600:
            target_cap = 2
        if score >= 1200:
            target_cap = 3

        while len(targets) < target_cap:
            new_target = spawn_safe_target(mode, current_radius, PLAY_BOUNDS, targets)
            targets.append(new_target)

        fx_mgr.update(dt)
        shake_x, shake_y = fx_mgr.shake.get_offset()

        bg_engine.draw(screen)

        for tgt in targets:
            tgt.draw(screen)

        fx_mgr.draw(screen)

        combo_mult = get_combo_multiplier(streak)
        avg_react = sum(reaction_times) / len(reaction_times) if reaction_times else 0.0
        mode_str = f"{mode} ({duration}s)" if mode != "survival" else "survival"

        draw_aim_hud(
            screen, AIM_WIDTH, score, hits, clicks, lives, max_lives,
            time_left, mode_str, combo_mult, streak, avg_react
        )
        crosshair.draw(screen)

        if shake_x != 0 or shake_y != 0:
            screen_copy = screen.copy()
            screen.fill((12, 15, 22))
            screen.blit(screen_copy, (shake_x, shake_y))

        pygame.display.flip()

    pygame.mouse.set_visible(True)

    accuracy = (hits / clicks * 100) if clicks > 0 else 0.0
    avg_react = sum(reaction_times) / len(reaction_times) if reaction_times else 0.0
    rank_letter, rank_color, rank_title = calculate_rank(accuracy, score, avg_react)

    score_key = f"classic_{duration}" if mode == "classic" else mode
    prev_high = highscores.get(score_key, 0)
    is_new_record = score > prev_high
    if is_new_record:
        highscores[score_key] = score
        save_highscores(highscores)

    return {
        "score": score,
        "hits": hits,
        "clicks": clicks,
        "accuracy": accuracy,
        "avg_reaction": avg_react,
        "best_streak": best_streak,
        "mode": mode,
        "duration": duration,
        "is_new_record": is_new_record,
        "high_score": max(score, prev_high),
        "rank": rank_letter,
        "rank_color": rank_color,
        "rank_title": rank_title,
        "hit_distribution": hit_distribution
    }


def run_aim_master():
    pygame.init()
    screen = pygame.display.set_mode((AIM_WIDTH, AIM_HEIGHT))
    pygame.display.set_caption("Aim Master - Tactical Reflex Challenge")
    clock = pygame.time.Clock()
    highscores = load_highscores()

    while True:
        menu_res = start_screen_aim(screen, AIM_WIDTH, AIM_HEIGHT, clock, highscores)
        if not menu_res:
            break
        mode, duration = menu_res

        while True:
            results = play_aim_round(screen, clock, mode, duration, highscores)
            if not results:
                break
            if "exit_action" in results:
                break
            action = aim_finish_screen(screen, AIM_WIDTH, AIM_HEIGHT, clock, results)
            if action != "again":
                break

    pygame.quit()


if __name__ == "__main__":
    run_aim_master()
