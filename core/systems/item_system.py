"""Item system - handles item pickup, attraction, and scoring."""

import math
from core.ecs.component import (
    Position, Velocity, Item, PlayerControlled, Weapon, ColliderGroup
)
import settings


class ItemSystem:
    def __init__(self):
        self.score = 0
        self.power_level = 0
        self.bomb_fragments = 0
        self.life_fragments = 0
        self.lives = settings.PLAYER_MAX_LIVES
        self.bombs = settings.PLAYER_MAX_BOMBS

    def update(self, world, dt: float):
        # Find player position for attraction
        player_pos = None
        player_slow = False
        for entity in world.get_entities_with(Position, PlayerControlled):
            player_pos = entity.get_component(Position)
            pc = entity.get_component(PlayerControlled)
            player_slow = pc.is_slow
            break

        # Update items
        for entity in world.get_entities_with(Position, Velocity, Item):
            pos = entity.get_component(Position)
            vel = entity.get_component(Velocity)
            item = entity.get_component(Item)

            # Auto-attract if above screen top 1/4 or player is in slow mode
            if player_pos:
                should_attract = (
                    player_slow or
                    pos.y < settings.SCREEN_HEIGHT * 0.25
                )

                if should_attract and not item.attracted:
                    item.attracted = True

                if item.attracted:
                    dx = player_pos.x - pos.x
                    dy = player_pos.y - pos.y
                    dist = math.sqrt(dx * dx + dy * dy)
                    if dist > 0:
                        speed = 12.0
                        vel.vx = (dx / dist) * speed
                        vel.vy = (dy / dist) * speed

            # Remove items that fall off screen
            if pos.y > settings.SCREEN_HEIGHT + 50:
                world.destroy_entity(entity.id)

    def handle_pickup(self, item_type: str, value: int):
        if item_type == settings.ITEM_POWER:
            self.power_level = min(self.power_level + value, 100)
        elif item_type == settings.ITEM_SCORE:
            self.score += value
        elif item_type == settings.ITEM_BOMB_FRAGMENT:
            self.bomb_fragments += value
            if self.bomb_fragments >= settings.BOMB_FRAGMENTS_NEEDED:
                self.bomb_fragments -= settings.BOMB_FRAGMENTS_NEEDED
                self.bombs = min(self.bombs + 1, settings.PLAYER_MAX_BOMBS)
        elif item_type == settings.ITEM_LIFE_FRAGMENT:
            self.life_fragments += value
            if self.life_fragments >= settings.LIFE_FRAGMENTS_NEEDED:
                self.life_fragments -= settings.LIFE_FRAGMENTS_NEEDED
                self.lives = min(self.lives + 1, settings.PLAYER_MAX_LIVES)

    def get_weapon_level(self) -> int:
        return min(1 + self.power_level // 20, settings.MAX_WEAPON_LEVEL)

    def reset(self):
        self.score = 0
        self.power_level = 0
        self.bomb_fragments = 0
        self.life_fragments = 0
        self.lives = settings.PLAYER_MAX_LIVES
        self.bombs = settings.PLAYER_MAX_BOMBS
