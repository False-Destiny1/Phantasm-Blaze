"""Enemy AI system - controls enemy movement behavior."""

import math
from core.ecs.component import (
    Position, Velocity, EnemyAI, Enemy, Health, BossData, BulletPattern
)
from utils.math_utils import lerp
import settings


class EnemyAISystem:
    def update(self, world, dt: float):
        for entity in world.get_entities_with(Position, Velocity, EnemyAI):
            pos = entity.get_component(Position)
            vel = entity.get_component(Velocity)
            ai = entity.get_component(EnemyAI)

            ai.timer += 1

            if ai.behavior == "straight":
                self._behavior_straight(pos, vel, ai)
            elif ai.behavior == "curve":
                self._behavior_curve(pos, vel, ai)
            elif ai.behavior == "chase":
                self._behavior_chase(world, pos, vel, ai)
            elif ai.behavior == "hover":
                self._behavior_hover(pos, vel, ai)
            elif ai.behavior == "boss_enter":
                self._behavior_boss_enter(entity, pos, vel, ai)
            elif ai.behavior == "boss_active":
                self._behavior_boss_active(entity, pos, vel, ai)

            # Remove enemies that go off screen
            if (pos.y > settings.SCREEN_HEIGHT + 100 or
                pos.x < -100 or pos.x > settings.SCREEN_WIDTH + 100):
                world.destroy_entity(entity.id)

    def _behavior_straight(self, pos, vel, ai):
        # Just keep moving in current direction
        pass

    def _behavior_curve(self, pos, vel, ai):
        # Sinusoidal movement
        vel.vx = math.sin(ai.timer * 0.05) * 2.0

    def _behavior_chase(self, world, pos, vel, ai):
        # Find player and move toward them slowly
        players = world.get_entities_with(Position)
        from core.ecs.component import PlayerControlled
        for p in players:
            if p.has_component(PlayerControlled):
                ppos = p.get_component(Position)
                dx = ppos.x - pos.x
                dy = ppos.y - pos.y
                dist = math.sqrt(dx * dx + dy * dy)
                if dist > 0:
                    vel.vx = (dx / dist) * 1.0
                    vel.vy = (dy / dist) * 0.5
                break

    def _behavior_hover(self, pos, vel, ai):
        # Move to target position and hover
        if ai.timer < ai.phase_duration // 3:
            # Move to position
            vel.vy = max(vel.vy - 0.05, 0)
        else:
            # Hover
            vel.vy = math.sin(ai.timer * 0.03) * 0.5
            vel.vx = math.cos(ai.timer * 0.02) * 1.0

    def _behavior_boss_enter(self, entity, pos, vel, ai):
        # Boss enters from top and moves to center
        target_y = 150
        if pos.y < target_y:
            vel.vy = 1.5
            vel.vx = 0
        else:
            vel.vy = 0
            ai.behavior = "boss_active"
            ai.timer = 0

    def _behavior_boss_active(self, entity, pos, vel, ai):
        # Boss hovers and moves side to side
        vel.vx = math.sin(ai.timer * 0.015) * 2.0
        vel.vy = math.cos(ai.timer * 0.02) * 0.8

        # Check boss phase transitions
        boss = entity.get_component(BossData)
        health = entity.get_component(Health)
        if boss and health:
            self._check_boss_phase(entity, boss, health)

    def _check_boss_phase(self, entity, boss: BossData, health: Health):
        # Calculate HP thresholds for phase transitions
        total_hp = sum(p["hp"] for p in boss.phases)
        current_phase_hp = 0
        for i in range(boss.current_phase + 1):
            current_phase_hp += boss.phases[i]["hp"]

        hp_threshold = total_hp - current_phase_hp

        if health.current <= hp_threshold and boss.current_phase < len(boss.phases) - 1:
            boss.current_phase += 1
            phase = boss.phases[boss.current_phase]
            boss.spell_card_name = phase["spell_card"]
            boss.phase_timer = 0

            # Update bullet pattern
            if phase.get("pattern"):
                entity.remove_component(BulletPattern)
                entity.add_component(phase["pattern"])
