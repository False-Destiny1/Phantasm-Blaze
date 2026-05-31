"""Item entity factory."""

import pygame
from core.ecs.component import (
    Position, Velocity, Hitbox, Sprite, Item, ColliderGroup, Lifetime
)
from core.resources.resource_manager import ResourceManager
import settings


def create_item(world, item_type: str, x: float, y: float, vy: float = 1.0):
    rm = ResourceManager()

    configs = {
        settings.ITEM_POWER: {
            "image": "item_power", "value": 1, "radius": 10
        },
        settings.ITEM_SCORE: {
            "image": "item_score", "value": 500, "radius": 10
        },
        settings.ITEM_BOMB_FRAGMENT: {
            "image": "item_bomb_fragment", "value": 1, "radius": 10
        },
        settings.ITEM_LIFE_FRAGMENT: {
            "image": "item_life_fragment", "value": 1, "radius": 12
        },
    }

    cfg = configs.get(item_type, configs[settings.ITEM_SCORE])
    img = rm.get_image(cfg["image"])

    entity = world.create_entity()
    entity.add_component(Position(x, y))
    entity.add_component(Velocity(0, vy))
    entity.add_component(Hitbox(radius=cfg["radius"]))
    entity.add_component(Sprite(
        image=img,
        rect=img.get_rect() if img else pygame.Rect(0, 0, 24, 24),
        layer=settings.LAYER_ITEM
    ))
    entity.add_component(Item(item_type=item_type, value=cfg["value"]))
    entity.add_component(ColliderGroup(group=settings.COL_ITEM))
    entity.add_component(Lifetime(remaining=600))

    return entity


def spawn_enemy_drops(world, x: float, y: float, enemy_type: str):
    """Spawn items when an enemy is destroyed."""
    import random

    if enemy_type == settings.ENEMY_SMALL:
        # Small chance for power or score
        if random.random() < 0.3:
            create_item(world, settings.ITEM_POWER, x, y)
        elif random.random() < 0.5:
            create_item(world, settings.ITEM_SCORE, x, y)

    elif enemy_type == settings.ENEMY_MEDIUM:
        # Guaranteed drop
        create_item(world, settings.ITEM_POWER, x - 10, y)
        create_item(world, settings.ITEM_SCORE, x + 10, y)
        if random.random() < 0.2:
            create_item(world, settings.ITEM_BOMB_FRAGMENT, x, y - 10)

    elif enemy_type == settings.ENEMY_LARGE:
        # Multiple drops
        for i in range(3):
            create_item(world, settings.ITEM_POWER, x + (i - 1) * 15, y)
        create_item(world, settings.ITEM_SCORE, x, y - 15)
        if random.random() < 0.5:
            create_item(world, settings.ITEM_BOMB_FRAGMENT, x, y - 25)

    elif enemy_type == settings.ENEMY_BOSS:
        # Boss drops lots of items
        for i in range(10):
            create_item(world, settings.ITEM_POWER, x + (i - 5) * 20, y)
        for i in range(5):
            create_item(world, settings.ITEM_SCORE, x + (i - 2) * 25, y - 20)
        create_item(world, settings.ITEM_LIFE_FRAGMENT, x, y - 40)
        create_item(world, settings.ITEM_BOMB_FRAGMENT, x - 30, y - 40)
        create_item(world, settings.ITEM_BOMB_FRAGMENT, x + 30, y - 40)
