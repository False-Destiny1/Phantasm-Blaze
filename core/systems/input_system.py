"""Input system - reads keyboard state and updates player velocity."""

import pygame
from core.ecs.component import PlayerControlled, Velocity, Weapon


class InputSystem:
    def __init__(self):
        self.shoot_pressed = False
        self.bomb_pressed = False
        self.switch_weapon_pressed = False

    def update(self, world, dt: float):
        keys = pygame.key.get_pressed()
        mouse = pygame.mouse.get_pressed()
        self.shoot_pressed = False
        self.bomb_pressed = False

        for entity in world.get_entities_with(PlayerControlled, Velocity):
            pc = entity.get_component(PlayerControlled)
            vel = entity.get_component(Velocity)

            # Movement
            dx, dy = 0.0, 0.0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= 1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += 1
            if keys[pygame.K_UP] or keys[pygame.K_w]:
                dy -= 1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:
                dy += 1

            # Normalize diagonal movement
            if dx != 0 and dy != 0:
                dx *= 0.7071
                dy *= 0.7071

            # Slow mode
            pc.is_slow = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            speed = pc.slow_speed if pc.is_slow else pc.speed

            vel.vx = dx * speed
            vel.vy = dy * speed

            # Shoot (mouse left button or Z key)
            if mouse[0] or keys[pygame.K_z]:
                self.shoot_pressed = True

            # Bomb
            if keys[pygame.K_x]:
                self.bomb_pressed = True

            # Switch weapon (on key down only)
            if keys[pygame.K_c]:
                if not self.switch_weapon_pressed:
                    self.switch_weapon_pressed = True
                    weapon = entity.get_component(Weapon)
                    if weapon:
                        types = ["magic_bolt", "laser", "spread"]
                        idx = types.index(weapon.weapon_type) if weapon.weapon_type in types else 0
                        weapon.weapon_type = types[(idx + 1) % len(types)]
                        weapon.switch_cooldown = 15
            else:
                self.switch_weapon_pressed = False
