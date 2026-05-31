"""Graze system - triggers when enemy bullets pass near the player."""

import pygame
from core.ecs.component import (
    Position, Hitbox, GrazeDetector, Bullet, ColliderGroup, PlayerControlled, Sprite
)
from utils.math_utils import distance_sq
import settings


class GrazeSystem:
    def __init__(self):
        self.graze_count = 0
        self.graze_score = 0
        self.graze_bomb_charge = 0
        self._graze_effects: list[tuple[float, float, int]] = []  # x, y, timer

    def update(self, world, dt: float):
        players = world.get_entities_with(Position, GrazeDetector, ColliderGroup)

        for player in players:
            if player.get_component(ColliderGroup).group != settings.COL_PLAYER:
                continue

            pos_p = player.get_component(Position)
            gd = player.get_component(GrazeDetector)
            pc = player.get_component(PlayerControlled)

            graze_r_sq = gd.graze_radius * gd.graze_radius
            hit_r_sq = gd.hit_radius * gd.hit_radius

            for bullet in world.get_entities_with(Position, Hitbox, Bullet, ColliderGroup):
                bc = bullet.get_component(Bullet)
                if bc.owner != "enemy" or bc.grazed:
                    continue
                if bullet.get_component(ColliderGroup).group != settings.COL_ENEMY_BULLET:
                    continue

                pos_b = bullet.get_component(Position)
                dist_sq = distance_sq(pos_p.x, pos_p.y, pos_b.x, pos_b.y)

                # Must be within graze radius but outside hit radius
                if dist_sq < graze_r_sq and dist_sq > hit_r_sq:
                    bc.grazed = True
                    self.graze_count += 1
                    self.graze_score += settings.GRAZE_SCORE
                    self.graze_bomb_charge += settings.GRAZE_BOMB_CHARGE

                    # Add visual effect
                    self._graze_effects.append((pos_b.x, pos_b.y, 15))

        # Update graze visual effects
        self._graze_effects = [(x, y, t - 1) for x, y, t in self._graze_effects if t > 1]

    def render(self, screen: pygame.Surface):
        for x, y, timer in self._graze_effects:
            alpha = int(255 * timer / 15)
            radius = int(8 * (1 - timer / 15)) + 2
            color = (255, 255, min(100 + alpha, 255))
            pygame.draw.circle(screen, color, (int(x), int(y)), radius, 1)

    def reset(self):
        self.graze_count = 0
        self.graze_score = 0
        self.graze_bomb_charge = 0
        self._graze_effects.clear()
