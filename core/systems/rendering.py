"""Rendering system - draws all visible entities."""

import pygame
from core.ecs.component import (
    Position, Sprite, PlayerControlled, GrazeDetector,
    Health, BulletPattern, BossData, ScrollBackground
)
import settings


class RenderingSystem:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen

    def update(self, world, dt: float):
        # Draw background
        self._draw_background(world, dt)

        # Collect all renderable entities
        renderables = []
        for entity in world.get_entities_with(Position, Sprite):
            pos = entity.get_component(Position)
            sprite = entity.get_component(Sprite)
            renderables.append((sprite.layer, pos, sprite, entity))

        # Sort by layer
        renderables.sort(key=lambda x: x[0])

        # Draw in order
        for layer, pos, sprite, entity in renderables:
            if sprite.image and sprite.rect:
                draw_x = pos.x - sprite.rect.width // 2
                draw_y = pos.y - sprite.rect.height // 2
                self.screen.blit(sprite.image, (draw_x, draw_y))

            # Draw hitpoint for player in slow mode
            if entity.has_component(PlayerControlled):
                pc = entity.get_component(PlayerControlled)
                if pc.is_slow:
                    gd = entity.get_component(GrazeDetector)
                    if gd:
                        pygame.draw.circle(self.screen, (255, 255, 255),
                                           (int(pos.x), int(pos.y)), int(gd.hit_radius), 1)
                        pygame.draw.circle(self.screen, (255, 100, 100),
                                           (int(pos.x), int(pos.y)), 3)

    def _draw_background(self, world, dt: float = 1.0):
        for entity in world.get_entities_with(ScrollBackground):
            bg = entity.get_component(ScrollBackground)
            bg.offset = (bg.offset + bg.speed * dt) % settings.SCREEN_HEIGHT

            # Simple starfield background
            self.screen.fill((10, 10, 30))

            # Draw scrolling stars (simple dots)
            import random
            rng = random.Random(42)
            for _ in range(80):
                sx = rng.randint(0, settings.SCREEN_WIDTH)
                sy = rng.randint(0, settings.SCREEN_HEIGHT)
                sy = (sy + int(bg.offset)) % settings.SCREEN_HEIGHT
                brightness = rng.randint(100, 255)
                size = rng.choice([1, 1, 1, 2])
                color = (brightness, brightness, min(brightness + 30, 255))
                if size == 1:
                    self.screen.set_at((sx, sy), color)
                else:
                    pygame.draw.circle(self.screen, color, (sx, sy), size)
