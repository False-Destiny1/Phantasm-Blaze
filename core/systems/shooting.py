"""Shooting system - handles player and enemy shooting."""

import math
from core.ecs.component import (
    Position, Weapon, PlayerControlled, BulletPattern, Enemy, EnemyAI, BossData, Velocity
)
from entities.bullet import create_player_bullet, create_enemy_bullet, create_laser_beam
import settings


class ShootingSystem:
    def __init__(self, input_system):
        self.input_system = input_system
        self._laser_timer = 0

    def update(self, world, dt: float):
        # Player shooting
        if self.input_system.shoot_pressed:
            for entity in world.get_entities_with(Position, Weapon, PlayerControlled):
                pos = entity.get_component(Position)
                weapon = entity.get_component(Weapon)

                if weapon.switch_cooldown > 0:
                    weapon.switch_cooldown -= 1
                    continue

                if weapon.cooldown > 0:
                    weapon.cooldown -= 1
                    continue

                self._fire_player_weapon(world, pos, weapon)
                weapon.cooldown = weapon.max_cooldown

        # Enemy shooting via bullet patterns
        for entity in world.get_entities_with(Position, BulletPattern, Enemy):
            pattern = entity.get_component(BulletPattern)
            enemy = entity.get_component(BulletPattern)
            pos = entity.get_component(Position)

            pattern.timer += 1
            if pattern.timer >= pattern.interval:
                pattern.timer = 0
                self._fire_enemy_pattern(world, pos, pattern)

        # Boss shooting
        for entity in world.get_entities_with(Position, BulletPattern, BossData, EnemyAI):
            ai = entity.get_component(EnemyAI)
            if ai.behavior != "boss_active":
                continue

            pattern = entity.get_component(BulletPattern)
            pos = entity.get_component(Position)

            pattern.timer += 1
            if pattern.timer >= pattern.interval:
                pattern.timer = 0
                self._fire_enemy_pattern(world, pos, pattern)

    def _fire_player_weapon(self, world, pos, weapon: Weapon):
        if weapon.weapon_type == settings.WEAPON_MAGIC_BOLT:
            self._fire_magic_bolt(world, pos, weapon)
        elif weapon.weapon_type == settings.WEAPON_LASER:
            self._fire_laser(world, pos, weapon)
        elif weapon.weapon_type == settings.WEAPON_SPREAD:
            self._fire_spread(world, pos, weapon)

    def _fire_magic_bolt(self, world, pos, weapon: Weapon):
        level = weapon.level
        # Base shot
        create_player_bullet(world, pos.x, pos.y - 20, 0, -12, damage=2)

        if level >= 2:
            create_player_bullet(world, pos.x - 12, pos.y - 15, -0.5, -12, damage=1)
            create_player_bullet(world, pos.x + 12, pos.y - 15, 0.5, -12, damage=1)
        if level >= 3:
            create_player_bullet(world, pos.x - 24, pos.y - 10, -1.0, -11, damage=1)
            create_player_bullet(world, pos.x + 24, pos.y - 10, 1.0, -11, damage=1)
        if level >= 4:
            create_player_bullet(world, pos.x - 8, pos.y - 20, -0.3, -13, damage=2)
            create_player_bullet(world, pos.x + 8, pos.y - 20, 0.3, -13, damage=2)

    def _fire_laser(self, world, pos, weapon: Weapon):
        create_laser_beam(world, pos.x, pos.y, damage=3)
        if weapon.level >= 3:
            create_laser_beam(world, pos.x - 20, pos.y, damage=1)
            create_laser_beam(world, pos.x + 20, pos.y, damage=1)

    def _fire_spread(self, world, pos, weapon: Weapon):
        level = weapon.level
        count = 3 + level * 2
        spread = 30 + level * 10
        base_angle = -90  # upward

        for i in range(count):
            angle = base_angle + (i - (count - 1) / 2) * (spread / count)
            rad = math.radians(angle)
            vx = math.cos(rad) * 10
            vy = math.sin(rad) * 10
            create_player_bullet(world, pos.x, pos.y - 15, vx, vy, damage=1)

    def _fire_enemy_pattern(self, world, pos, pattern: BulletPattern):
        if pattern.pattern_type == "straight":
            self._pattern_straight(world, pos, pattern)
        elif pattern.pattern_type == "fan":
            self._pattern_fan(world, pos, pattern)
        elif pattern.pattern_type == "spiral":
            self._pattern_spiral(world, pos, pattern)
        elif pattern.pattern_type == "random":
            self._pattern_random(world, pos, pattern)

    def _pattern_straight(self, world, pos, pattern: BulletPattern):
        import random
        colors = ["bullet_enemy_red", "bullet_enemy_blue", "bullet_enemy_purple",
                  "bullet_enemy_yellow", "bullet_enemy_green"]
        color = random.choice(colors)
        angle = math.pi / 2  # downward
        create_enemy_bullet(world, pos.x, pos.y, angle, pattern.bullet_speed,
                            image_key=color)

    def _pattern_fan(self, world, pos, pattern: BulletPattern):
        import random
        colors = ["bullet_enemy_red", "bullet_enemy_blue", "bullet_enemy_purple"]
        color = random.choice(colors)

        count = pattern.bullet_count
        spread_rad = math.radians(pattern.spread_angle)
        base_angle = math.pi / 2  # downward

        for i in range(count):
            if count == 1:
                angle = base_angle
            else:
                angle = base_angle - spread_rad / 2 + (spread_rad / (count - 1)) * i
            create_enemy_bullet(world, pos.x, pos.y, angle, pattern.bullet_speed,
                                image_key=color)

    def _pattern_spiral(self, world, pos, pattern: BulletPattern):
        colors = ["bullet_enemy_purple", "bullet_enemy_blue", "bullet_enemy_green"]
        count = pattern.bullet_count
        pattern.current_angle += pattern.rotation_speed

        for i in range(count):
            angle = math.radians(pattern.current_angle + (360 / count) * i)
            color = colors[i % len(colors)]
            create_enemy_bullet(world, pos.x, pos.y, angle, pattern.bullet_speed,
                                image_key=color)

    def _pattern_random(self, world, pos, pattern: BulletPattern):
        import random
        colors = ["bullet_enemy_red", "bullet_enemy_blue", "bullet_enemy_yellow"]
        for _ in range(pattern.bullet_count):
            angle = random.uniform(0, 2 * math.pi)
            speed = pattern.bullet_speed * random.uniform(0.7, 1.3)
            color = random.choice(colors)
            create_enemy_bullet(world, pos.x, pos.y, angle, speed, image_key=color)
