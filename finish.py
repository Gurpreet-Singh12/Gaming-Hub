import json
import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

from settings import HIGHSCORES_FILE
from aim_finish import aim_finish_screen, calculate_rank
from rope_finish import rope_finish_screen


def load_highscores():
    default_scores = {
        "classic_10": 0, "classic_20": 0, "classic_30": 0,
        "classic_40": 0, "classic_50": 0, "classic_60": 0,
        "survival": 0, "precision": 0
    }
    if not os.path.exists(HIGHSCORES_FILE):
        return default_scores
    try:
        with open(HIGHSCORES_FILE, "r") as f:
            return {**default_scores, **json.load(f)}
    except Exception:
        return default_scores


def save_highscores(scores):
    try:
        with open(HIGHSCORES_FILE, "w") as f:
            json.dump(scores, f, indent=2)
    except Exception as e:
        print(f"Could not persist highscores: {e}")
