"""Bullet entity factory."""

import math
import pygame
from core.ecs.component import (
    Position, Velocity, Hitbox, Sprite, Bullet, ColliderGroup, Lifetime
)
from core.resources.resource_manager import ResourceManager
import settings


def create_player_bullet(world, x: float, y: float, vx: float = 0, vy: float = -12,
                         damage: int = 1, image_key: str = "bullet_player"):
    rm = ResourceManager()
    img = rm.get_image(image_key)

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(vx, vy))
    entity.add_component(Hitbox(radius=4))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 10, 10),
        layer=settings.LAYER_PLAYER_BULLET
    ))
    entity.add_component(Bullet(damage=damage, owner="player"))
    entity.add_component(ColliderGroup(group=settings.COL_PLAYER_BULLET))
    entity.add_component(Lifetime(remaining=180))

    return entity


def create_enemy_bullet(world, x: float, y: float, angle: float, speed: float = 3.0,
                        damage: int = 1, image_key: str = "bullet_enemy_red"):
    rm = ResourceManager()
    img = rm.get_image(image_key)

    vx = math.cos(angle) * speed
    vy = math.sin(angle) * speed

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(vx, vy))
    entity.add_component(Hitbox(radius=5))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 12, 12),
        layer=settings.LAYER_ENEMY_BULLET
    ))
    entity.add_component(Bullet(damage=damage, owner="enemy"))
    entity.add_component(ColliderGroup(group=settings.COL_ENEMY_BULLET))
    entity.add_component(Lifetime(remaining=600))

    return entity


def create_laser_beam(world, x: float, y: float, damage: int = 2):
    rm = ResourceManager()
    img = rm.get_image("laser_beam")
    if img:
        img = pygame.transform.scale(img, (10, settings.SCREEN_HEIGHT))

    entity = world.create_entity()
    entity.add_component(Position(x, y - settings.SCREEN_HEIGHT / 2))
    entity.add_component(Velocity(0, 0))
    entity.add_component(Hitbox(radius=5))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 10, settings.SCREEN_HEIGHT),
        layer=settings.LAYER_PLAYER_BULLET
    ))
    entity.add_component(Bullet(damage=damage, owner="player"))
    entity.add_component(ColliderGroup(group=settings.COL_PLAYER_BULLET))
    entity.add_component(Lifetime(remaining=3))

    return entity
