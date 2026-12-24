# settings.py — single source of truth for all constants

# --- Screen ---
WIDTH  = 800
HEIGHT = 600
FPS    = 60
TITLE  = "Dragon Ball Platformer"

# --- World ---
TILE_SIZE = 32
GRAVITY   = 0.6
MAX_FALL_SPEED = 18

# --- Player ---
PLAYER_SPEED      = 4
PLAYER_JUMP_FORCE = -14
PLAYER_MAX_HP     = 100
PLAYER_LIVES      = 3
PLAYER_INVINCIBLE_DURATION = 90   # frames of invincibility after a hit
MELEE_DAMAGE      = 25
MELEE_RANGE       = 50            # pixels in front of player
MELEE_DURATION    = 12            # frames the hitbox stays active

# --- Ki Blast ---
KI_BLAST_SPEED  = 9
KI_BLAST_DAMAGE = 20
KI_BLAST_RADIUS = 8
KI_BLAST_COLOR  = (255, 230, 50)
KI_BLAST_LIFETIME = 90           # frames before auto-despawn

# --- Enemies ---
SOLDIER_HP    = 60
SOLDIER_SPEED = 1.5
SOLDIER_DAMAGE = 15

NAMEKIAN_HP    = 90
NAMEKIAN_SPEED = 1.8
NAMEKIAN_DAMAGE = 20

ALIEN_HP          = 70
ALIEN_SPEED       = 1.6
ALIEN_DAMAGE      = 15
ALIEN_SHOOT_RATE  = 120          # frames between alien shots
ALIEN_PROJ_SPEED  = 4
ALIEN_PROJ_DAMAGE = 15
ALIEN_PROJ_COLOR  = (0, 240, 240)     # bright cyan — readable on any background

ENEMY_KNOCK_DURATION = 10        # frames of knockback after hit

# --- Boss: Cell (Level 1) ---
CELL_HP                   = 300
CELL_SPEED_P1             = 1.4
CELL_SPEED_P2             = 2.8
CELL_SHOOT_RATE_P1        = 130
CELL_SHOOT_RATE_P2        = 55
CELL_PROJ_SPEED           = 5
CELL_PROJ_DAMAGE          = 18
CELL_PROJ_COLOR           = (100, 255, 80)   # bright lime green
CELL_CONTACT_DAMAGE       = 20
CELL_PHASE2_HP_THRESHOLD  = 0.5

# --- Boss: Frieza (Level 2) ---
FRIEZA_HP                  = 400
FRIEZA_SPEED_P1            = 1.2
FRIEZA_SPEED_P2            = 2.5
FRIEZA_SHOOT_RATE_P1       = 150
FRIEZA_SHOOT_RATE_P2       = 60
FRIEZA_PROJ_SPEED          = 5
FRIEZA_PROJ_DAMAGE         = 20
FRIEZA_PROJ_COLOR          = (255, 60, 255)  # hot magenta — readable on Namek purple
FRIEZA_CONTACT_DAMAGE      = 25
FRIEZA_PHASE2_HP_THRESHOLD = 0.5

# --- Boss: Beerus (Level 3) ---
BEERUS_HP                  = 500
BEERUS_SPEED_P1            = 1.6
BEERUS_SPEED_P2            = 3.2
BEERUS_SHOOT_RATE_P1       = 100
BEERUS_SHOOT_RATE_P2       = 40
BEERUS_PROJ_SPEED          = 7
BEERUS_PROJ_DAMAGE         = 25
BEERUS_PROJ_COLOR          = (255, 180, 0)   # gold/amber — readable on black space
BEERUS_CONTACT_DAMAGE      = 30
BEERUS_PHASE2_HP_THRESHOLD = 0.5

# --- Score ---
SCORE_ENEMY_KILL = 100
SCORE_BOSS_KILL  = 1000
SCORE_COIN       = 50

# --- Colors (general) ---
BLACK       = (0,   0,   0)
WHITE       = (255, 255, 255)
RED         = (220, 30,  30)
GREEN       = (30,  200, 30)
BLUE        = (30,  100, 220)
YELLOW      = (255, 220, 0)
ORANGE      = (230, 110, 0)
GRAY        = (120, 120, 120)
DARK_GRAY   = (50,  50,  50)
LIGHT_GRAY  = (180, 180, 180)
PURPLE      = (140, 0,   200)
CYAN        = (0,   220, 220)

# --- Level theme colors ---
# Each entry: (sky, ground_top, ground_body, accent, enemy_tint)
LEVEL_THEMES = {
    1: {
        "sky":          (100, 180, 255),
        "ground_top":   (80,  180, 60),
        "ground_body":  (100, 70,  30),
        "platform":     (60,  140, 40),
        "accent":       (255, 220, 50),
        "name":         "EARTH",
    },
    2: {
        "sky":          (40,  10,  60),
        "ground_top":   (100, 60,  160),
        "ground_body":  (60,  20,  100),
        "platform":     (80,  40,  130),
        "accent":       (140, 255, 180),
        "name":         "NAMEK",
    },
    3: {
        "sky":          (5,   5,   15),
        "ground_top":   (60,  60,  80),
        "ground_body":  (30,  30,  50),
        "platform":     (50,  50,  70),
        "accent":       (0,   200, 255),
        "name":         "SPACE",
    },
}

# --- UI ---
UI_FONT_SIZE_LARGE  = 48
UI_FONT_SIZE_MEDIUM = 32
UI_FONT_SIZE_SMALL  = 20
HUD_HEIGHT          = 48          # reserved pixels at the top for the HUD
BUTTON_WIDTH        = 220
BUTTON_HEIGHT       = 52
BUTTON_COLOR        = (40,  40,  80)
BUTTON_HOVER_COLOR  = (70,  70,  140)
BUTTON_TEXT_COLOR   = WHITE
BUTTON_BORDER_COLOR = (100, 100, 180)

# --- Transition ---
TRANSITION_DURATION = 90          # frames for the black-fade level title card
