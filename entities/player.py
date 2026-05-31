"""Player entity factory."""

import pygame
from core.ecs.component import (
    Position, Velocity, Health, Hitbox, Sprite,
    PlayerControlled, Weapon, GrazeDetector, ColliderGroup
)
from core.resources.resource_manager import ResourceManager
import settings


def create_player(world, x: float = None, y: float = None):
    rm = ResourceManager()
    if x is None:
        x = settings.SCREEN_WIDTH / 2
    if y is None:
        y = settings.SCREEN_HEIGHT - 100

    player_img = rm.get_image("player")

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(0, 0))
    entity.add_component(Health(current=3, max_hp=3))
    entity.add_component(Hitbox(radius=settings.PLAYER_HITBOX_RADIUS))
    entity.add_component(Sprite(
        image=player_img,
        rect=player_img.get_rect() if player_img else pygame.Rect(0, 0, 48, 48),
        layer=settings.LAYER_PLAYER
    ))
    entity.add_component(PlayerControlled(
        speed=settings.PLAYER_SPEED,
        slow_speed=settings.PLAYER_SLOW_SPEED,
        invincible_timer=settings.PLAYER_SPAWN_PROTECT_TIME,
        spawn_protect_timer=settings.PLAYER_SPAWN_PROTECT_TIME
    ))
    entity.add_component(Weapon(
        weapon_type=settings.WEAPON_MAGIC_BOLT,
        level=1,
        cooldown=0,
        max_cooldown=8
    ))
    entity.add_component(GrazeDetector(
        graze_radius=settings.PLAYER_GRAZE_RADIUS,
        hit_radius=settings.PLAYER_HITBOX_RADIUS
    ))
    entity.add_component(ColliderGroup(group=settings.COL_PLAYER))

    return entity
