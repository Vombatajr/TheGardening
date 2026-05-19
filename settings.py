# settings.py - Quantum Garden configuration

import pygame

# Display
SCREEN_W  = 1000
SCREEN_H  = 760
TICK_RATE = 30

# Garden hex grid
ROWS    = 6
COLS    = 6
HEX_R   = 40
GARDEN_X = 370
GARDEN_Y = 160

# Monochrome palette
BG        = (245, 242, 235)
INK       = (40,  40,  35)
FAINT     = (170, 165, 155)
ACCENT    = (90,  140, 80)
WARN      = (190, 70,  50)
HIGHLIGHT = (60,  120, 180)

# Tile fills
# FIX: SEED was (210,175,100) yellowish — too close to old FLOWER_DOT (yellow).
#      Changed to a clearly neutral warm-brown so coloured dots stand out on it.
SOIL    = (220, 210, 195)   # empty soil — light beige
SEED    = (165, 138, 105)   # seeded / weed — medium earthy brown  ← CHANGED
BLOOM   = (95,  185, 80)    # bloomed / healthy — vivid green
GUARDED = (130, 170, 225)   # protected — light sky-blue

# Plant accent dots (drawn ON TOP of the SEED background)
# FIX: FLOWER_DOT was (200,175,50) yellow — same hue as old SEED background.
#      Now clearly blue; all three dots are red / green / blue — easy to read.
FRUIT_DOT  = (210, 60,  55)   # red    (was 200,80,70 — slightly brighter now)
VEGGIE_DOT = (55,  160, 65)   # green  (was 70,155,70 — slightly brighter)
FLOWER_DOT = (60,  125, 220)  # blue   ← CHANGED from yellow

# Plant types
PLANTS     = ["Fruit", "Vegetable", "Flower"]
PLANT_DOT  = {"Fruit": FRUIT_DOT, "Vegetable": VEGGIE_DOT, "Flower": FLOWER_DOT}
CARE_MAP   = {"Rain": "Fruit", "Compost": "Vegetable", "Sun": "Flower"}
PLANT_CARE = {"Fruit": "Rain", "Vegetable": "Compost", "Flower": "Sun"}
CARE_LIST  = ["Rain", "Compost", "Sun"]

# States
EMPTY  = "empty"
SEEDED = "seeded"
BLOOMED = "bloomed"

# Actions
ACT_SCAN  = "scan"
ACT_TEND  = "tend"
ACT_GUARD = "guard"
ACT_REST  = "rest"

# Balance
MOVES       = 2
STRESS_SCAN = 10
STRESS_REST = -5
STRESS_MAX  = 100
WIN_GOAL    = 0.80
GUARD_DUR   = 2
INIT_SEEDS  = 4
INIT_BLIGHT = 3

# Blight spread — how likely each seeded tile spreads per turn, and how far.
# FIX: original BLIGHT_CHANCE {0:0.4, 1:0.6, 2:0.8} felt too fast.
#      Lowered significantly so spread is 1-2 tiles per turn at most.
BLIGHT_CHANCE = {0: 0.15, 1: 0.30, 2: 0.55}   # ← CHANGED (was 0.4 / 0.6 / 0.8)
BLIGHT_REACH  = {0: 1,    1: 1,    2: 2}        # max tiles per cell per turn