import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

from aim_background import AimBackground
from rope_background import RopeBackground

# Alias for backwards compatibility
RopeStadiumBackground = RopeBackground

def create_aim_background(width, height):
    return AimBackground(width, height)

def create_rope_background(width, height):
    return RopeBackground(width, height)
