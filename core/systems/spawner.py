"""Spawner system - reads level data and spawns enemies on a timeline."""

import json
import os
from entities.enemy import create_enemy, create_boss
from core.ecs.component import Enemy, BossData
import settings


class SpawnerSystem:
    def __init__(self):
        self.level_data: dict = {}
        self.current_frame: int = 0
        self.spawn_index: int = 0
        self.level_complete: bool = False
        self.boss_spawned: bool = False

    def load_level(self, level_path: str):
        full_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))), level_path)
        with open(full_path, 'r', encoding='utf-8') as f:
            self.level_data = json.load(f)
        self.current_frame = 0
        self.spawn_index = 0
        self.level_complete = False
        self.boss_spawned = False

    def update(self, world, dt: float):
        if not self.level_data or self.level_complete:
            return

        self.current_frame += 1
        spawns = self.level_data.get("spawns", [])

        # Spawn enemies from timeline
        while self.spawn_index < len(spawns):
            spawn = spawns[self.spawn_index]
            if self.current_frame >= spawn["frame"]:
                self._spawn_entity(world, spawn)
                self.spawn_index += 1
            else:
                break

        # Check if all spawns done and no enemies remain
        if self.spawn_index >= len(spawns):
            enemies = world.get_entities_with(Enemy, BossData)
            regular_enemies = world.get_entities_with(Enemy)
            boss_entities = world.get_entities_with(Enemy, BossData)

            if len(regular_enemies) == 0 and not self.boss_spawned:
                # Spawn boss if level data has one
                boss_data = self.level_data.get("boss")
                if boss_data:
                    self._spawn_boss(world, boss_data)
                    self.boss_spawned = True
                else:
                    self.level_complete = True

    def _spawn_entity(self, world, spawn: dict):
        enemy_type = spawn.get("type", settings.ENEMY_SMALL)
        x = spawn.get("x", settings.SCREEN_WIDTH / 2)
        y = spawn.get("y", -50)
        vx = spawn.get("vx", 0)
        vy = spawn.get("vy", 1.5)
        behavior = spawn.get("behavior", "straight")
        phase_duration = spawn.get("phase_duration", 300)

        create_enemy(world, enemy_type, x, y, vx, vy, behavior, phase_duration)

    def _spawn_boss(self, world, boss_data: dict):
        x = boss_data.get("x", settings.SCREEN_WIDTH / 2)
        y = boss_data.get("y", -80)
        phases = boss_data.get("phases", None)
        create_boss(world, x, y, phases)

    def check_boss_defeated(self, world) -> bool:
        if not self.boss_spawned:
            return False
        from core.ecs.component import Enemy, BossData
        bosses = world.get_entities_with(Enemy, BossData)
        return len(bosses) == 0

    def reset(self):
        self.current_frame = 0
        self.spawn_index = 0
        self.level_complete = False
        self.boss_spawned = False
