"""All ECS components - pure data containers with no logic."""

from dataclasses import dataclass, field
from typing import Any
import pygame


@dataclass
class Position:
    x: float = 0.0
    y: float = 0.0


@dataclass
class Velocity:
    vx: float = 0.0
    vy: float = 0.0


@dataclass
class Health:
    current: int = 1
    max_hp: int = 1


@dataclass
class Hitbox:
    radius: float = 10.0


@dataclass
class Sprite:
    image: pygame.Surface = None
    rect: pygame.Rect = None
    layer: int = 0


@dataclass
class PlayerControlled:
    speed: float = 6.0
    slow_speed: float = 2.5
    is_slow: bool = False
    invincible_timer: int = 0
    spawn_protect_timer: int = 0


@dataclass
class Enemy:
    enemy_type: str = "small"
    score_value: int = 100
    phase: int = 0


@dataclass
class Bullet:
    damage: int = 1
    owner: str = "player"  # "player" or "enemy"
    grazed: bool = False


@dataclass
class Weapon:
    weapon_type: str = "magic_bolt"
    level: int = 1
    cooldown: int = 0
    max_cooldown: int = 8
    switch_cooldown: int = 0


@dataclass
class GrazeDetector:
    graze_radius: float = 28.0
    hit_radius: float = 3.0


@dataclass
class Item:
    item_type: str = "score"
    value: int = 100
    attracted: bool = False


@dataclass
class BombEffect:
    duration: int = 60
    timer: int = 0
    radius: float = 0.0
    max_radius: float = 800.0


@dataclass
class ColliderGroup:
    group: str = "player"


@dataclass
class Lifetime:
    remaining: int = -1  # -1 = infinite


@dataclass
class Particle:
    color: tuple = (255, 255, 255)
    alpha: int = 255
    fade_rate: float = 5.0
    size: float = 3.0
    shrink_rate: float = 0.1


@dataclass
class EnemyAI:
    behavior: str = "straight"  # straight, curve, chase, hover
    timer: int = 0
    phase_duration: int = 120
    target_x: float = 0.0
    target_y: float = 0.0


@dataclass
class BulletPattern:
    pattern_type: str = "straight"
    bullet_speed: float = 3.0
    bullet_count: int = 1
    spread_angle: float = 0.0
    rotation_speed: float = 0.0
    current_angle: float = 0.0
    interval: int = 30
    timer: int = 0


@dataclass
class BossData:
    phases: list = field(default_factory=list)
    current_phase: int = 0
    spell_card_name: str = ""
    phase_timer: int = 0


@dataclass
class ScrollBackground:
    speed: float = 1.0
    offset: float = 0.0
