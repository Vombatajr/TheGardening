# settings.py - Quantum Garden configuration

import pygame

# Display
SCREEN_W = 1000
SCREEN_H = 760
TICK_RATE = 30

# Garden hex grid
ROWS = 6
COLS = 6
HEX_R = 40           # hex radius
GARDEN_X = 370
GARDEN_Y = 160

# Monochrome palette
BG = (245, 242, 235)
INK = (40, 40, 35)
FAINT = (170, 165, 155)
ACCENT = (90, 140, 80)
WARN = (190, 70, 50)
HIGHLIGHT = (60, 120, 180)

# Tile fills - subtle
SOIL = (215, 208, 195)
SEED = (185, 180, 170)
BLOOM = (180, 215, 170)
WILT = (165, 155, 145)
GUARDED = (200, 215, 230)

# Plant accent dots
FRUIT_DOT = (200, 80, 70)
VEGGIE_DOT = (70, 155, 70)
FLOWER_DOT = (200, 175, 50)

# Plant types
PLANTS = ["Fruit", "Vegetable", "Flower"]
PLANT_DOT = {"Fruit": FRUIT_DOT, "Vegetable": VEGGIE_DOT, "Flower": FLOWER_DOT}
CARE_MAP = {"Rain": "Fruit", "Compost": "Vegetable", "Sun": "Flower"}
PLANT_CARE = {"Fruit": "Rain", "Vegetable": "Compost", "Flower": "Sun"}
CARE_LIST = ["Rain", "Compost", "Sun"]

# States
EMPTY = "empty"
SEEDED = "seeded"
BLOOMED = "bloomed"
WITHERED = "withered"

# Actions
ACT_SCAN = "scan"
ACT_TEND = "tend"
ACT_GUARD = "guard"
ACT_REST = "rest"

# Balance
MOVES = 2
STRESS_SCAN = 10
STRESS_REST = -5
STRESS_MAX = 100
WIN_GOAL = 0.80
GUARD_DUR = 2
INIT_SEEDS = 6
INIT_DEAD = 3

# Blight
BLIGHT_CHANCE = {0: 0.3, 1: 0.5, 2: 0.7}
BLIGHT_REACH = {0: 1, 1: 1, 2: 2}
