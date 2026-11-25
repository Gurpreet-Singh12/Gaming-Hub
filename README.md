# My_game - Interconnected Arcade Suite

A modular, interconnected Pygame collection featuring **Aim Master** and **Rope Pull (Tug of War)**.

---

## 🚀 How to Run in PyCharm

1. **Open the Project in PyCharm**:
   - Go to **File** -> **Open...**
   - Select the folder:
     ```
     C:\Users\GURPREET SINGH\.gemini\antigravity\scratch\My_game
     ```
   - Click **OK** (Open as Project).

2. **Execute the End File (`final.py`)**:
   - In PyCharm's project explorer on the left, locate [**`final.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/final.py).
   - **Right-click `final.py`** and select **Run 'final'** (or press <kbd>Shift</kbd> + <kbd>F10</kbd>).

---

## 🔗 Architecture & Connection via Imports

In [**`final.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/final.py), all modules are directly connected using standard Python imports:

```python
import start
import background
import object_rendering
import finish
import aim_master
import rope_pull
import settings
```

The system is organized with **dedicated, separated files for each game**, unified by common dispatcher modules:

```
                          [ final.py ] (Master File you run)
                                |
       ┌────────────────────────┼────────────────────────┐
       │                        │                        │
  [ start.py ]            [ finish.py ]           [ settings.py ]
   ├── aim_start.py        ├── aim_finish.py      (Constants, Fonts)
   └── rope_start.py       └── rope_finish.py
       │                        │
       ├────────────────────────┤
       ▼                        ▼
 [ aim_master.py ]        [ rope_pull.py ]
   ├── aim_background.py    ├── rope_background.py
   └── aim_objects.py       └── rope_objects.py
```

---

## 📁 File Structure & Organization

### 🎮 Aim Master Files (Reflex & Accuracy)
* [**`aim_master.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/aim_master.py): Core reflex training loop.
* [**`aim_background.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/aim_background.py): Cyber tactical grid, ambient digital nodes, and sweeping radar.
* [**`aim_objects.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/aim_objects.py): High-visibility glowing targets (zero overlap/clipping), crosshair, hit effects, combo multipliers, and HUD.
* [**`aim_start.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/aim_start.py): Mode select (Classic, Survival, Precision) and duration picker (10s to 60s).
* [**`aim_finish.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/aim_finish.py): Debriefing card, **S / A / B / C / D** rank badge, and "Play Rope Pull" switch button.

### 🪢 Rope Pull Files (Clean & Simple Tug of War)
* [**`rope_pull.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/rope_pull.py): Core Tug of War gameplay loop.
* [**`rope_background.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/rope_background.py): **Clean, simple, pleasant outdoor field** with soft sky, gentle clouds, green grass, and center mud pit.
* [**`rope_objects.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/rope_objects.py): **Simpler, charming athletes** (Player 1 Blue vs Player 2 Red), smooth rope with fluttering red flag, clean key prompts (`[A]` and `[L]`), and tension bar.
* [**`rope_start.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/rope_start.py): Simple match briefing and rules screen.
* [**`rope_finish.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/rope_finish.py): Clean winner celebration card and series score tally.

### 🔄 Unified Connector Modules
* [**`final.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/final.py): Primary file to execute in PyCharm. Coordinates transitions between Hub, Aim Master, and Rope Pull.
* [**`start.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/start.py): Hub selection menu and universal pause overlay.
* [**`background.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/background.py): Connects `aim_background` and `rope_background`.
* [**`object_rendering.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/object_rendering.py): Connects `aim_objects` and `rope_objects`.
* [**`finish.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/finish.py): Connects `aim_finish` and `rope_finish` with highscores persistence.
* [**`settings.py`**](file:///C:/Users/GURPREET%20SINGH/.gemini/antigravity/scratch/My_game/settings.py): Shared screen dimensions, color palettes, fonts, and button widgets.
