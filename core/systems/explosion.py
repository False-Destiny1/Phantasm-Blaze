"""Explosion and particle effects system."""

import random
import pygame
from core.ecs.component import Position, Particle, Velocity, Lifetime, Sprite
import settings


class ExplosionSystem:
    def __init__(self):
        self._particles: list = []  # (x, y, vx, vy, life, max_life, color, size)

    def spawn_explosion(self, x: float, y: float, color: tuple = (255, 200, 50),
                        count: int = 12, speed: float = 3.0, life: int = 30):
        for _ in range(count):
            angle = random.uniform(0, 6.283)
            spd = random.uniform(0.5, speed)
            vx = __import__('math').cos(angle) * spd
            vy = __import__('math').sin(angle) * spd
            c = (
                min(color[0] + random.randint(-30, 30), 255),
                min(color[1] + random.randint(-30, 30), 255),
                min(color[2] + random.randint(-30, 30), 255)
            )
            self._particles.append([x, y, vx, vy, life, life, c, random.uniform(2, 5)])

    def spawn_bomb_effect(self, x: float, y: float):
        for _ in range(40):
            angle = random.uniform(0, 6.283)
            spd = random.uniform(1, 8)
            vx = __import__('math').cos(angle) * spd
            vy = __import__('math').sin(angle) * spd
            c = random.choice([(255, 255, 200), (200, 200, 255), (255, 200, 255)])
            self._particles.append([x, y, vx, vy, 45, 45, c, random.uniform(3, 7)])

    def spawn_graze_effect(self, x: float, y: float):
        for _ in range(5):
            vx = random.uniform(-1, 1)
            vy = random.uniform(-2, 0)
            self._particles.append([x, y, vx, vy, 15, 15, (255, 255, 150), 2])

    def update(self, world, dt: float):
        alive = []
        for p in self._particles:
            p[0] += p[2]  # x += vx
            p[1] += p[3]  # y += vy
            p[4] -= 1     # life -= 1
            p[2] *= 0.96  # friction
            p[3] *= 0.96
            if p[4] > 0:
                alive.append(p)
        self._particles = alive

    def render(self, screen: pygame.Surface):
        for x, y, vx, vy, life, max_life, color, size in self._particles:
            alpha = life / max_life
            current_size = max(1, int(size * alpha))
            bright_color = (
                min(int(color[0] * (0.5 + 0.5 * alpha)), 255),
                min(int(color[1] * (0.5 + 0.5 * alpha)), 255),
                min(int(color[2] * (0.5 + 0.5 * alpha)), 255)
            )
            pygame.draw.circle(screen, bright_color, (int(x), int(y)), current_size)

    def clear(self):
        self._particles.clear()
