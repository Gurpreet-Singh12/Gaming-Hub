import os
import sys
import time

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

import pygame
from settings import (
    ROPE_WIDTH, ROPE_HEIGHT, ROPE_FPS, get_font,
    TEAM_BLUE, TEAM_BLUE_ACCENT, TEAM_RED, TEAM_RED_ACCENT,
    GOLD, WHITE
)
from rope_background import RopeBackground
from rope_objects import (
    SimplePuller, draw_simple_rope, SimpleKeyPrompt, draw_simple_rope_hud
)
from rope_start import start_screen_rope
from start import pause_menu
from rope_finish import rope_finish_screen

PULL_IMPULSE = 16.0
PULL_COOLDOWN_MS = 65
MATCH_DURATION = 12.0
WIN_DISTANCE = 180


def play_rope_match(screen, clock, scores):
    pygame.mouse.set_visible(True)
    bg_engine = RopeBackground(ROPE_WIDTH, ROPE_HEIGHT)

    p1_athlete = SimplePuller(team_id=1, is_left=True)
    p2_athlete = SimplePuller(team_id=2, is_left=False)

    btn_p1_prompt = SimpleKeyPrompt(
        x=130, y=ROPE_HEIGHT - 55,
        key_char="A", label="PULL!",
        primary_color=TEAM_BLUE, accent_color=TEAM_BLUE_ACCENT
    )
    btn_p2_prompt = SimpleKeyPrompt(
        x=ROPE_WIDTH - 130, y=ROPE_HEIGHT - 55,
        key_char="L", label="PULL!",
        primary_color=TEAM_RED, accent_color=TEAM_RED_ACCENT
    )

    rope_offset = 0.0
    rope_vel = 0.0
    p1_last_press = 0
    p2_last_press = 0
    tension_jitter = 0.0

    center_x = ROPE_WIDTH // 2
    rope_y = int(ROPE_HEIGHT * 0.65)
    p1_x = int(ROPE_WIDTH * 0.16)
    p2_x = int(ROPE_WIDTH * 0.84)

    start_time = time.time()
    game_over = False
    winner = 0

    countdown_timer = 2.0
    cd_font = get_font(68, bold=True)

    while True:
        dt = clock.tick(ROPE_FPS) / 1000.0
        current_ticks = pygame.time.get_ticks()
        mouse_pos = pygame.mouse.get_pos()

        bg_engine.update(dt)
        p1_athlete.update(dt)
        p2_athlete.update(dt)
        btn_p1_prompt.update(dt)
        btn_p2_prompt.update(dt)

        if tension_jitter > 0:
            tension_jitter = max(0.0, tension_jitter - dt * 10)

        if countdown_timer > 0:
            countdown_timer -= dt
            time_left = MATCH_DURATION
        else:
            time_left = max(0.0, MATCH_DURATION - (time.time() - (start_time + 2.0)))

        rope_offset += rope_vel * (dt * 60)
        rope_vel *= 0.86

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    action = pause_menu(screen, ROPE_WIDTH, ROPE_HEIGHT, clock, current_game="rope")
                    if action == "restart":
                        return play_rope_match(screen, clock, scores)
                    elif action in ("menu", "switch"):
                        return {"exit_action": action}

                if countdown_timer <= 0 and not game_over:
                    if event.key == pygame.K_a:
                        if current_ticks - p1_last_press >= PULL_COOLDOWN_MS:
                            rope_vel -= PULL_IMPULSE
                            p1_last_press = current_ticks
                            p1_athlete.trigger_pull(p1_x, rope_y)
                            btn_p1_prompt.press()
                            tension_jitter = 10.0

                    elif event.key == pygame.K_l:
                        if current_ticks - p2_last_press >= PULL_COOLDOWN_MS:
                            rope_vel += PULL_IMPULSE
                            p2_last_press = current_ticks
                            p2_athlete.trigger_pull(p2_x, rope_y)
                            btn_p2_prompt.press()
                            tension_jitter = 10.0

        if not game_over and countdown_timer <= 0:
            if rope_offset <= -WIN_DISTANCE:
                game_over = True
                winner = 1
                scores["p1"] += 1
            elif rope_offset >= WIN_DISTANCE:
                game_over = True
                winner = 2
                scores["p2"] += 1
            elif time_left <= 0:
                game_over = True
                if rope_offset < -12:
                    winner = 1
                    scores["p1"] += 1
                elif rope_offset > 12:
                    winner = 2
                    scores["p2"] += 1
                else:
                    winner = 0

        # Render Simple Field
        bg_engine.draw(screen, win_distance=WIN_DISTANCE, rope_offset=rope_offset)

        # Draw Clean Rope
        draw_simple_rope(screen, p1_x + 15, p2_x - 15, rope_y, rope_offset, tension_jitter)

        # Draw Clean Athletes
        tension_ratio = rope_offset / WIN_DISTANCE
        p1_athlete.draw(
            screen, p1_x, rope_y,
            tension_ratio=tension_ratio,
            is_winner=(winner == 1),
            is_loser=(winner == 2)
        )
        p2_athlete.draw(
            screen, p2_x, rope_y,
            tension_ratio=tension_ratio,
            is_winner=(winner == 2),
            is_loser=(winner == 1)
        )

        # Draw Clean Button Prompts
        btn_p1_prompt.draw(screen)
        btn_p2_prompt.draw(screen)

        # Draw Clean HUD
        draw_simple_rope_hud(screen, ROPE_WIDTH, time_left, scores, rope_offset, WIN_DISTANCE)

        # Simple Countdown Banner
        if countdown_timer > 0:
            if countdown_timer > 1.3:
                txt = "3"
                c = WHITE
            elif countdown_timer > 0.6:
                txt = "2"
                c = GOLD
            else:
                txt = "PULL!"
                c = TEAM_RED
            cd_surf = cd_font.render(txt, True, c)
            screen.blit(cd_surf, cd_surf.get_rect(center=(center_x, int(ROPE_HEIGHT * 0.36))))

        pygame.display.flip()

        if game_over:
            pygame.time.delay(400)
            return winner


def run_rope_game(scores=None):
    pygame.init()
    screen = pygame.display.set_mode((ROPE_WIDTH, ROPE_HEIGHT))
    pygame.display.set_caption("Rope Pull - Tug of War")
    clock = pygame.time.Clock()

    if scores is None:
        scores = {"p1": 0, "p2": 0}

    while True:
        ready = start_screen_rope(screen, ROPE_WIDTH, ROPE_HEIGHT, clock)
        if not ready:
            break

        while True:
            winner = play_rope_match(screen, clock, scores)
            if winner is None:
                break
            if isinstance(winner, dict) and "exit_action" in winner:
                break
            action = rope_finish_screen(screen, ROPE_WIDTH, ROPE_HEIGHT, clock, winner, scores)
            if action != "again":
                break

    pygame.quit()


if __name__ == "__main__":
    run_rope_game()
