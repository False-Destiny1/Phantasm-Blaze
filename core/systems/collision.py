"""Collision detection system with spatial grid optimization."""

import settings
from core.ecs.component import (
    Position, Hitbox, ColliderGroup, Health, Bullet, Item, Enemy, PlayerControlled
)
from utils.math_utils import circle_collision


CELL_SIZE = 64


class CollisionSystem:
    def __init__(self):
        self.grid: dict[tuple[int, int], list] = {}

    def update(self, world, dt: float):
        self.grid.clear()

        # Insert all collidable entities into grid
        for entity in world.get_entities_with(Position, Hitbox, ColliderGroup):
            pos = entity.get_component(Position)
            hitbox = entity.get_component(Hitbox)
            cg = entity.get_component(ColliderGroup)
            cx = int(pos.x) // CELL_SIZE
            cy = int(pos.y) // CELL_SIZE
            key = (cx, cy)
            if key not in self.grid:
                self.grid[key] = []
            self.grid[key].append((entity, pos, hitbox, cg.group))

        # Check collisions between groups
        self._check_group_collision(world, settings.COL_PLAYER_BULLET, settings.COL_ENEMY)
        self._check_group_collision(world, settings.COL_ENEMY_BULLET, settings.COL_PLAYER)
        self._check_group_collision(world, settings.COL_PLAYER, settings.COL_ITEM)
        self._check_group_collision(world, settings.COL_PLAYER, settings.COL_ENEMY)

    def _check_group_collision(self, world, group_a: str, group_b: str):
        checked = set()

        for key, cell_entities in self.grid.items():
            for entry in cell_entities:
                if entry[3] != group_a:
                    continue
                ea, pos_a, hb_a, _ = entry

                # Check this cell and 8 neighboring cells
                cx, cy = key
                for dx in range(-1, 2):
                    for dy in range(-1, 2):
                        neighbor_key = (cx + dx, cy + dy)
                        if neighbor_key not in self.grid:
                            continue
                        for entry_b in self.grid[neighbor_key]:
                            if entry_b[3] != group_b:
                                continue
                            eb = entry_b[0]

                            # Avoid checking same pair twice
                            pair = (ea.id, eb.id)
                            if pair in checked:
                                continue
                            checked.add(pair)

                            pos_b, hb_b = entry_b[1], entry_b[2]
                            if circle_collision(pos_a.x, pos_a.y, hb_a.radius,
                                                pos_b.x, pos_b.y, hb_b.radius):
                                self._resolve_collision(world, ea, eb, group_a, group_b)

    def _resolve_collision(self, world, entity_a, entity_b, group_a, group_b):
        # Player bullet hits enemy
        if group_a == settings.COL_PLAYER_BULLET and group_b == settings.COL_ENEMY:
            bullet = entity_a.get_component(Bullet)
            health_b = entity_b.get_component(Health)
            if bullet and health_b:
                health_b.current -= bullet.damage
                world.destroy_entity(entity_a.id)

        # Enemy bullet hits player
        elif group_a == settings.COL_ENEMY_BULLET and group_b == settings.COL_PLAYER:
            pc = entity_b.get_component(PlayerControlled)
            if pc and (pc.invincible_timer > 0 or pc.spawn_protect_timer > 0):
                return  # invincible
            health_b = entity_b.get_component(Health)
            if health_b:
                health_b.current -= 1
                pc.invincible_timer = settings.PLAYER_INVINCIBLE_TIME
            world.destroy_entity(entity_a.id)

        # Player picks up item
        elif group_a == settings.COL_PLAYER and group_b == settings.COL_ITEM:
            item = entity_b.get_component(Item)
            if item:
                item.attracted = True  # mark for pickup
                world.destroy_entity(entity_b.id)

        # Player touches enemy
        elif group_a == settings.COL_PLAYER and group_b == settings.COL_ENEMY:
            pc = entity_a.get_component(PlayerControlled)
            if pc and (pc.invincible_timer > 0 or pc.spawn_protect_timer > 0):
                return
            health_a = entity_a.get_component(Health)
            health_b = entity_b.get_component(Health)
            if health_a:
                health_a.current -= 1
                pc.invincible_timer = settings.PLAYER_INVINCIBLE_TIME
            if health_b:
                health_b.current -= 1
