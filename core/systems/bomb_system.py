"""Bomb system - handles bomb activation and clearing enemy bullets."""

import pygame
from core.ecs.component import (
    Position, Bullet, ColliderGroup, Health, PlayerControlled, Item
)
from core.systems.explosion import ExplosionSystem
from core.systems.item_system import ItemSystem
from entities.item import create_item
import settings


class BombSystem:
    def __init__(self, input_system, explosion_system: ExplosionSystem, item_system: ItemSystem):
        self.input_system = input_system
        self.explosion_system = explosion_system
        self.item_system = item_system
        self.active = False
        self.timer = 0
        self.duration = 90  # frames
        self.flash_timer = 0

    def update(self, world, dt: float):
        # Check for bomb activation
        if self.input_system.bomb_pressed and not self.active:
            if self.item_system.bombs > 0:
                self.item_system.bombs -= 1
                self.active = True
                self.timer = self.duration
                self.flash_timer = 20

                # Find player position for visual effect
                for entity in world.get_entities_with(Position, PlayerControlled):
                    pos = entity.get_component(Position)
                    self.explosion_system.spawn_bomb_effect(pos.x, pos.y)
                    # Make player invincible during bomb
                    pc = entity.get_component(PlayerControlled)
                    pc.invincible_timer = max(pc.invincible_timer, self.duration)
                    break

        if self.active:
            self.timer -= 1
            self.flash_timer = max(0, self.flash_timer - 1)

            # Clear all enemy bullets
            for entity in world.get_entities_with(Position, Bullet, ColliderGroup):
                bullet = entity.get_component(Bullet)
                cg = entity.get_component(ColliderGroup)
                if bullet.owner == "enemy" and cg.group == settings.COL_ENEMY_BULLET:
                    pos = entity.get_component(Position)
                    # Convert bullet to score item with small chance
                    if self.timer % 3 == 0:  # every 3 frames
                        self.item_system.score += settings.BOMB_CLEAR_SCORE
                    self.explosion_system.spawn_graze_effect(pos.x, pos.y)
                    world.destroy_entity(entity.id)

            if self.timer <= 0:
                self.active = False

    def render(self, screen: pygame.Surface):
        if self.active and self.flash_timer > 0:
            # Screen flash effect
            flash = pygame.Surface((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
            alpha = int(150 * self.flash_timer / 20)
            flash.fill((255, 255, 255))
            flash.set_alpha(alpha)
            screen.blit(flash, (0, 0))

    def reset(self):
        self.active = False
        self.timer = 0
        self.flash_timer = 0
