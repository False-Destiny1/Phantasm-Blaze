"""Enemy entity factory."""

import pygame
from core.ecs.component import (
    Position, Velocity, Health, Hitbox, Sprite, Enemy, ColliderGroup,
    EnemyAI, BulletPattern, Lifetime
)
from core.resources.resource_manager import ResourceManager
import settings


def create_enemy(world, enemy_type: str, x: float, y: float,
                 vx: float = 0, vy: float = 1.5,
                 behavior: str = "straight", phase_duration: int = 300):
    rm = ResourceManager()

    configs = {
        settings.ENEMY_SMALL: {
            "image": "enemy_small", "hp": 3, "score": 100,
            "radius": 14, "layer": settings.LAYER_ENEMY,
            "pattern": None
        },
        settings.ENEMY_MEDIUM: {
            "image": "enemy_medium", "hp": 15, "score": 500,
            "radius": 22, "layer": settings.LAYER_ENEMY,
            "pattern": BulletPattern(
                pattern_type="fan", bullet_speed=3.0, bullet_count=5,
                spread_angle=60.0, interval=45, timer=0
            )
        },
        settings.ENEMY_LARGE: {
            "image": "enemy_large", "hp": 40, "score": 1000,
            "radius": 28, "layer": settings.LAYER_ENEMY,
            "pattern": BulletPattern(
                pattern_type="spiral", bullet_speed=2.5, bullet_count=8,
                rotation_speed=3.0, interval=20, timer=0
            )
        },
    }

    cfg = configs.get(enemy_type, configs[settings.ENEMY_SMALL])
    img = rm.get_image(cfg["image"])

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(vx, vy))
    entity.add_component(Health(current=cfg["hp"], max_hp=cfg["hp"]))
    entity.add_component(Hitbox(radius=cfg["radius"]))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 32, 32),
        layer=cfg["layer"]
    ))
    entity.add_component(Enemy(enemy_type=enemy_type, score_value=cfg["score"]))
    entity.add_component(ColliderGroup(group=settings.COL_ENEMY))
    entity.add_component(EnemyAI(
        behavior=behavior, timer=0, phase_duration=phase_duration
    ))
    entity.add_component(Lifetime(remaining=1800))

    if cfg["pattern"]:
        entity.add_component(cfg["pattern"])

    return entity


def create_boss(world, x: float, y: float, phases: list = None):
    rm = ResourceManager()
    img = rm.get_image("boss")

    from core.ecs.component import BossData

    if phases is None:
        phases = [
            {
                "hp": 200,
                "spell_card": "Magic Sign: Stardust Reverie",
                "pattern": BulletPattern(
                    pattern_type="spiral", bullet_speed=2.5, bullet_count=12,
                    rotation_speed=2.0, interval=15, timer=0
                )
            },
            {
                "hp": 300,
                "spell_card": "Dream Sign: Phantasm Shower",
                "pattern": BulletPattern(
                    pattern_type="fan", bullet_speed=3.5, bullet_count=20,
                    spread_angle=120.0, interval=25, timer=0
                )
            },
        ]

    total_hp = sum(p["hp"] for p in phases)

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(0, 0.5))
    entity.add_component(Health(current=total_hp, max_hp=total_hp))
    entity.add_component(Hitbox(radius=55))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 128, 128),
        layer=settings.LAYER_ENEMY
    ))
    entity.add_component(Enemy(enemy_type=settings.ENEMY_BOSS, score_value=10000))
    entity.add_component(ColliderGroup(group=settings.COL_ENEMY))
    entity.add_component(BossData(
        phases=phases, current_phase=0,
        spell_card_name=phases[0]["spell_card"]
    ))
    entity.add_component(EnemyAI(behavior="boss_enter", timer=0, phase_duration=120))
    entity.add_component(Lifetime(remaining=36000))

    if phases[0].get("pattern"):
        entity.add_component(phases[0]["pattern"])

    return entity
