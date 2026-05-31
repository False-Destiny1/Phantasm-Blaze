"""Global game configuration constants."""

# Screen
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "Phantasm Blaze"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 255, 50)
CYAN = (50, 255, 255)
MAGENTA = (255, 50, 255)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)
DARK_GRAY = (40, 40, 40)
LIGHT_BLUE = (173, 216, 230)

# Player defaults
PLAYER_SPEED = 6.0
PLAYER_SLOW_SPEED = 2.5
PLAYER_HITBOX_RADIUS = 3
PLAYER_GRAZE_RADIUS = 28
PLAYER_MAX_LIVES = 5
PLAYER_MAX_BOMBS = 5
PLAYER_INVINCIBLE_TIME = 120  # frames (2 seconds at 60fps)
PLAYER_SPAWN_PROTECT_TIME = 180  # frames (3 seconds)

# Gameplay
MAX_WEAPON_LEVEL = 5
GRAZE_SCORE = 50
GRAZE_BOMB_CHARGE = 1  # points toward bomb fragment
BOMB_FRAGMENTS_NEEDED = 3
LIFE_FRAGMENTS_NEEDED = 5
BOMB_CLEAR_SCORE = 100  # score per bullet cleared by bomb

# Bullet limits (for performance)
MAX_PLAYER_BULLETS = 100
MAX_ENEMY_BULLETS = 2000

# Layers (render order)
LAYER_BACKGROUND = 0
LAYER_ENEMY_BULLET = 10
LAYER_ENEMY = 20
LAYER_PLAYER_BULLET = 30
LAYER_PLAYER = 40
LAYER_ITEM = 50
LAYER_EFFECT = 60
LAYER_UI = 70

# Collision groups
COL_PLAYER = "player"
COL_ENEMY = "enemy"
COL_PLAYER_BULLET = "player_bullet"
COL_ENEMY_BULLET = "enemy_bullet"
COL_ITEM = "item"

# Item types
ITEM_POWER = "power"
ITEM_SCORE = "score"
ITEM_BOMB_FRAGMENT = "bomb_fragment"
ITEM_LIFE_FRAGMENT = "life_fragment"

# Weapon types
WEAPON_MAGIC_BOLT = "magic_bolt"
WEAPON_LASER = "laser"
WEAPON_SPREAD = "spread"

# Enemy types
ENEMY_SMALL = "small"
ENEMY_MEDIUM = "medium"
ENEMY_LARGE = "large"
ENEMY_BOSS = "boss"
