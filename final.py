import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

import settings
import background
import object_rendering
import start
import finish
import aim_master
import rope_pull

try:
    import pygame
except ImportError:
    print("\n" + "=" * 65)
    print("[ERROR] 'pygame' is not installed in your current Python environment.")
    print("To install it easily in PyCharm:")
    print("  Option 1: Open the PyCharm Terminal (Alt + F12) and type:")
    print("            pip install pygame")
    print("  Option 2: Go to File -> Settings -> Project: My_game ->")
    print("            Python Interpreter -> Click '+' and search for 'pygame'")
    print("=" * 65 + "\n")
    sys.exit(1)


def run_aim_loop(clock, highscores):
    aim_screen = pygame.display.set_mode((settings.AIM_WIDTH, settings.AIM_HEIGHT))
    pygame.display.set_caption("Aim Master - Tactical Reflex Challenge")

    while True:
        menu_res = start.start_screen_aim(
            aim_screen, settings.AIM_WIDTH, settings.AIM_HEIGHT, clock, highscores
        )
        if not menu_res:
            return "hub"

        mode, duration = menu_res

        while True:
            results = aim_master.play_aim_round(
                aim_screen, clock, mode, duration, highscores
            )
            if not results:
                break

            if "exit_action" in results:
                action = results["exit_action"]
                if action == "switch":
                    return "switch"
                elif action == "menu":
                    return "hub"
                break

            action = finish.aim_finish_screen(
                aim_screen, settings.AIM_WIDTH, settings.AIM_HEIGHT, clock, results
            )

            if action == "again":
                continue
            elif action == "switch":
                return "switch"
            elif action == "exit":
                return "exit"
            else:
                break  # Return to mode selection


def run_rope_loop(clock, rope_scores):
    rope_screen = pygame.display.set_mode((settings.ROPE_WIDTH, settings.ROPE_HEIGHT))
    pygame.display.set_caption("Rope Pull - Tug of War")

    while True:
        ready = start.start_screen_rope(
            rope_screen, settings.ROPE_WIDTH, settings.ROPE_HEIGHT, clock
        )
        if not ready:
            return "hub"

        while True:
            winner = rope_pull.play_rope_match(rope_screen, clock, rope_scores)
            if winner is None:
                break

            if isinstance(winner, dict) and "exit_action" in winner:
                action = winner["exit_action"]
                if action == "switch":
                    return "switch"
                elif action == "menu":
                    return "hub"
                break

            action = finish.rope_finish_screen(
                rope_screen, settings.ROPE_WIDTH, settings.ROPE_HEIGHT, clock, winner, rope_scores
            )

            if action == "again":
                continue
            elif action == "switch":
                return "switch"
            elif action == "exit":
                return "exit"
            else:
                break


def final_main():

    pygame.init()
    clock = pygame.time.Clock()

    rope_scores = {"p1": 0, "p2": 0}
    highscores = finish.load_highscores()
    current_game = "hub"

    while True:
        if current_game == "hub":
            hub_screen = pygame.display.set_mode(
                (settings.LAUNCHER_WIDTH, settings.LAUNCHER_HEIGHT)
            )
            pygame.display.set_caption("My Game Hub - Select Game")

            choice = start.game_selector(
                hub_screen, settings.LAUNCHER_WIDTH, settings.LAUNCHER_HEIGHT, clock
            )
            if choice is None:
                break
            current_game = choice

        elif current_game == "aim":
            res = run_aim_loop(clock, highscores)
            if res == "switch":
                current_game = "rope"
            elif res == "hub":
                current_game = "hub"
            elif res == "exit":
                break

        elif current_game == "rope":
            res = run_rope_loop(clock, rope_scores)
            if res == "switch":
                current_game = "aim"
            elif res == "hub":
                current_game = "hub"
            elif res == "exit":
                break

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    final_main()
