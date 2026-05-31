"""Singleton resource manager for loading and caching assets."""

import os
import pygame


class ResourceManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._images: dict[str, pygame.Surface] = {}
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._fonts: dict[tuple, pygame.font.Font] = {}
        self._base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

    def _resolve_path(self, relative_path: str) -> str:
        return os.path.join(self._base_path, relative_path)

    def load_image(self, key: str, path: str = None, size: tuple = None, colorkey: tuple = None) -> pygame.Surface:
        if key in self._images:
            return self._images[key]

        if path:
            surface = pygame.image.load(self._resolve_path(path)).convert_alpha()
        else:
            surface = self._images.get(key)
            if surface is None:
                return None

        if size:
            surface = pygame.transform.smoothscale(surface, size)
        if colorkey is not None:
            surface.set_colorkey(colorkey)

        self._images[key] = surface
        return surface

    def create_image(self, key: str, surface: pygame.Surface) -> pygame.Surface:
        self._images[key] = surface
        return surface

    def get_image(self, key: str) -> pygame.Surface | None:
        return self._images.get(key)

    def load_sound(self, key: str, path: str) -> pygame.mixer.Sound:
        if key in self._sounds:
            return self._sounds[key]
        sound = pygame.mixer.Sound(self._resolve_path(path))
        self._sounds[key] = sound
        return sound

    def get_sound(self, key: str) -> pygame.mixer.Sound | None:
        return self._sounds.get(key)

    def get_font(self, name: str = None, size: int = 24) -> pygame.font.Font:
        cache_key = (name, size)
        if cache_key not in self._fonts:
            self._fonts[cache_key] = pygame.font.Font(name, size)
        return self._fonts[cache_key]

    def clear(self):
        self._images.clear()
        self._sounds.clear()
        self._fonts.clear()


def create_placeholder_surfaces(rm: ResourceManager):
    """Create placeholder geometric sprites for development."""
    # Player sprite (blue magic circle)
    player_surf = pygame.Surface((48, 48), pygame.SRCALPHA)
    pygame.draw.circle(player_surf, (80, 150, 255), (24, 24), 20)
    pygame.draw.circle(player_surf, (150, 200, 255), (24, 24), 14)
    pygame.draw.circle(player_surf, (200, 230, 255), (24, 24), 8)
    rm.create_image("player", player_surf)

    # Hitpoint marker
    hit_surf = pygame.Surface((12, 12), pygame.SRCALPHA)
    pygame.draw.circle(hit_surf, (255, 255, 255), (6, 6), 4)
    pygame.draw.circle(hit_surf, (255, 100, 100), (6, 6), 6, 2)
    rm.create_image("hitpoint", hit_surf)

    # Enemy sprites
    for etype, color, size in [
        ("enemy_small", (255, 100, 100), (32, 32)),
        ("enemy_medium", (255, 160, 60), (48, 48)),
        ("enemy_large", (200, 80, 200), (64, 64)),
    ]:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        cx, cy = size[0] // 2, size[1] // 2
        r = min(cx, cy) - 2
        pygame.draw.circle(surf, color, (cx, cy), r)
        pygame.draw.circle(surf, tuple(min(c + 60, 255) for c in color), (cx, cy), r * 0.6)
        rm.create_image(etype, surf)

    # Boss sprite
    boss_surf = pygame.Surface((128, 128), pygame.SRCALPHA)
    pygame.draw.circle(boss_surf, (200, 50, 50), (64, 64), 60)
    pygame.draw.circle(boss_surf, (255, 100, 100), (64, 64), 48)
    pygame.draw.circle(boss_surf, (255, 180, 180), (64, 64), 30)
    rm.create_image("boss", boss_surf)

    # Bullet sprites
    bullet_configs = [
        ("bullet_player", (100, 200, 255), 5),
        ("bullet_enemy_red", (255, 80, 80), 6),
        ("bullet_enemy_blue", (80, 120, 255), 6),
        ("bullet_enemy_purple", (200, 80, 255), 6),
        ("bullet_enemy_yellow", (255, 255, 80), 5),
        ("bullet_enemy_green", (80, 255, 120), 5),
    ]
    for key, color, radius in bullet_configs:
        surf = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
        cx = radius * 2
        bright = tuple(min(c + 80, 255) for c in color)
        pygame.draw.circle(surf, bright, (cx, cx), radius)
        pygame.draw.circle(surf, color, (cx, cx), radius * 0.7)
        rm.create_image(key, surf)

    # Laser beam
    laser_surf = pygame.Surface((8, 32), pygame.SRCALPHA)
    pygame.draw.rect(laser_surf, (100, 200, 255), (2, 0, 4, 32))
    pygame.draw.rect(laser_surf, (200, 240, 255), (3, 0, 2, 32))
    rm.create_image("laser_beam", laser_surf)

    # Item sprites
    item_configs = [
        ("item_power", (255, 100, 255), "P"),
        ("item_score", (255, 255, 50), "S"),
        ("item_bomb_fragment", (50, 255, 255), "B"),
        ("item_life_fragment", (255, 100, 100), "1UP"),
    ]
    for key, color, text in item_configs:
        surf = pygame.Surface((24, 24), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (12, 12), 11)
        pygame.draw.circle(surf, (255, 255, 255), (12, 12), 11, 2)
        font = pygame.font.Font(None, 16)
        txt = font.render(text, True, (255, 255, 255))
        surf.blit(txt, (12 - txt.get_width() // 2, 12 - txt.get_height() // 2))
        rm.create_image(key, surf)

    # Explosion particle
    particle_surf = pygame.Surface((8, 8), pygame.SRCALPHA)
    pygame.draw.circle(particle_surf, (255, 255, 200), (4, 4), 4)
    rm.create_image("particle", particle_surf)
