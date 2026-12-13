from pathlib import Path

import pygame

pygame.init()

BASE_DIR = Path(__file__).resolve().parent.parent

# Окно и производительность
WIDTH, HEIGHT = 1280, 720
FPS = 60

# Геометрия трассы
ROAD_LEFT = 365
ROAD_RIGHT = 915
LANE_OFFSET = 165

# Палитра (Неоновая пастель)
PASTEL_PINK = (255, 182, 219)
HOT_PASTEL_PINK = (255, 115, 185)
PASTEL_LAVENDER = (216, 191, 255)
PASTEL_MINT = (165, 255, 220)
PASTEL_GOLD = (255, 235, 145)
DARK_VIOLET = (36, 22, 56)
WHITE = (255, 255, 255)

# Игровой баланс и прогрессия (финиш по таймеру 40 сек, цель от 5000 очков)
START_SPEED = 5.5
MAX_SPEED = 14.5
SPEED_GROWTH_RATE = 0.22
BOOST_SPEED_MULTIPLIER = 1.35
BOOST_SCORE_MULTIPLIER = 2.0

TARGET_SCORE = 5000
START_TIME_SEC = 40.0
RUSH_STAGE_DURATION = 38.0
FINAL_RUSH_THRESHOLD = 10.0
DISTANCE_SCORE_RATE = 1.1

# Параметры игрока и Glam Boost
PLAYER_SPEED_X = 8.5
PLAYER_TILT_ANGLE = 7
PLAYER_START_Y_OFFSET = 140
PLAYER_ROAD_MARGIN = 55
PLAYER_START_LIVES = 3
PLAYER_MAX_LIVES = 5
INVULN_DURATION = 1.5
SHOOT_COOLDOWN = 0.26
SHOT_SPEED = 16

BOOST_START_ENERGY = 40.0
BOOST_MAX_ENERGY = 100.0
BOOST_DRAIN_RATE = 34.0
BOOST_PASSIVE_REGEN = 1.5
BOOST_REENABLE_THRESHOLD = 25.0

# Бонусы, комбо и награды
SCORE_SHOOT_BIKE = 120
SCORE_RAM_BIKE = 160
SCORE_HEART_BONUS = 100
SCORE_TICKET_BONUS = 150
TIME_TICKET_BONUS = 6.0
MAX_COMBO_MULTIPLIER = 4

BOOST_GAIN_SHOOT = 18.0
BOOST_GAIN_HEART = 15.0
BOOST_GAIN_TICKET = 30.0

# Спавн трафика, бонусов и эффектов
SPAWN_INTERVAL_START = 1.45
SPAWN_INTERVAL_MIN = 0.65
SPAWN_INTERVAL_DECAY = 0.8
BONUS_SPAWN_INTERVAL = 2.4
BIKE_BASE_EXTRA_SPEED = 2.8
BIKE_PROGRESS_EXTRA_SPEED = 1.5

POPUP_RISE_SPEED = 55.0
POPUP_FADE_SPEED = 240.0
EXPLOSION_PARTICLE_COUNT = 14
EXPLOSION_FADE_SPEED = 480.0

# Единая система шрифтов
FONT_SCRIPT_TITLE = pygame.font.SysFont("georgia,times new roman", 48, bold=True, italic=True)
FONT_SCRIPT_SUB = pygame.font.SysFont("georgia,times new roman", 25, bold=True, italic=True)
FONT_BIG = pygame.font.SysFont("trebuchet ms,verdana,sans-serif", 32, bold=True)
FONT_MED = pygame.font.SysFont("trebuchet ms,verdana,sans-serif", 22, bold=True)
FONT_SMALL = pygame.font.SysFont("trebuchet ms,verdana,sans-serif", 18, bold=True)

def load_sprite(rel_path, size=None, clean_white=False, rotate_deg=0):
    full_path = BASE_DIR / rel_path
    if not full_path.exists():
        surf = pygame.Surface(size or (80, 80), pygame.SRCALPHA)
        pygame.draw.rect(surf, HOT_PASTEL_PINK, surf.get_rect(), border_radius=15)
        return surf

    img = pygame.image.load(str(full_path)).convert_alpha()
    if rotate_deg != 0:
        img = pygame.transform.rotate(img, rotate_deg)
    if size:
        img = pygame.transform.smoothscale(img, size)
    if clean_white:
        img.set_colorkey(WHITE)
    return img

def load_bg(rel_path, fallback="assets/images/road_bg.png"):
    full_path = BASE_DIR / rel_path
    target = full_path if full_path.exists() else (BASE_DIR / fallback)
    if not target.exists():
        surf = pygame.Surface((WIDTH, HEIGHT))
        surf.fill(DARK_VIOLET)
        return surf
    img = pygame.image.load(str(target)).convert()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))

def load_portrait(rel_path, target_h=610):
    img = load_sprite(rel_path, clean_white=False)
    ratio = target_h / float(img.get_height())
    new_w = int(img.get_width() * ratio)
    return pygame.transform.smoothscale(img, (new_w, target_h))





