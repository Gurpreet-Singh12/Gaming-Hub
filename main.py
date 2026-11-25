"""
main.py - Central Arcade Launcher & Game Coordinator
Alias for final.py to support both standard conventions.
"""

import os
import sys

_DIR = os.path.dirname(os.path.abspath(__file__))
if _DIR not in sys.path:
    sys.path.insert(0, _DIR)

from final import final_main

if __name__ == "__main__":
    final_main()
