"""Game constants and ASCII sprites for Space Invaders."""

# ASCII Sprites (each is a list of strings for multi-line rendering)
PLAYER_SPRITE = [
    " A ",
    "/H\\",
]

ENEMY_SPRITES = {
    "squid": [
        " o ",
        "/|\\",
    ],
    "crab": [
        "^o^",
        " W ",
    ],
    "octopus": [
        "(o)",
        "~|~",
    ],
}

BULLET_SPRITE = "|"
ENEMY_BULLET_SPRITE = ":"

# Enemy configuration by row (top to bottom)
ENEMY_ROW_TYPES = ["squid", "crab", "crab", "octopus", "octopus"]

# Points per enemy type
ENEMY_POINTS = {
    "squid": 30,
    "crab": 20,
    "octopus": 10,
}

# Game dimensions
MIN_TERMINAL_WIDTH = 80
MIN_TERMINAL_HEIGHT = 24
GAME_AREA_TOP = 3  # Space for UI
GAME_AREA_LEFT = 1
GAME_AREA_RIGHT_MARGIN = 1
GAME_AREA_BOTTOM_MARGIN = 2

# Player settings
PLAYER_START_LIVES = 3
PLAYER_SPEED = 1
PLAYER_WIDTH = 3
PLAYER_HEIGHT = 2
MAX_PLAYER_BULLETS = 3

# Enemy settings
ENEMY_COLS = 11
ENEMY_ROWS = 5
ENEMY_WIDTH = 3
ENEMY_HEIGHT = 2
ENEMY_HORIZONTAL_SPACING = 4
ENEMY_VERTICAL_SPACING = 2
ENEMY_DROP_AMOUNT = 1
INITIAL_ENEMY_MOVE_INTERVAL = 0.5  # seconds between moves
MIN_ENEMY_MOVE_INTERVAL = 0.05  # fastest speed
ENEMY_SHOOT_INTERVAL = 1.5  # seconds between enemy shots
MAX_ENEMY_BULLETS = 3

# Bullet settings
BULLET_SPEED = 1
BULLET_MOVE_INTERVAL = 0.03  # seconds between bullet moves

# Game timing
TARGET_FPS = 60
FRAME_TIME = 1.0 / TARGET_FPS

# Colors (curses color pair indices)
COLOR_DEFAULT = 0
COLOR_PLAYER = 1
COLOR_ENEMY_SQUID = 2
COLOR_ENEMY_CRAB = 3
COLOR_ENEMY_OCTOPUS = 4
COLOR_BULLET = 5
COLOR_UI = 6
COLOR_GAME_OVER = 7
