"""Title screen scene."""

import pygame
from core.scenes.scene_manager import Scene
from core.resources.resource_manager import ResourceManager
import settings


class TitleScene(Scene):
    def __init__(self, manager):
        super().__init__(manager)
        self.selected = 0
        self.options = ["Start Game", "Controls"]
        self.show_controls = False
        self.title_timer = 0

    def enter(self):
        self.selected = 0
        self.show_controls = False
        self.title_timer = 0

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if self.show_controls:
                self.show_controls = False
                return

            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_z):
                if self.selected == 0:
                    self.manager.switch_to("game")
                elif self.selected == 1:
                    self.show_controls = True

    def update(self, dt: float):
        self.title_timer += 1

    def render(self, screen: pygame.Surface):
        screen.fill((10, 8, 30))

        # Animated starfield
        import random
        rng = random.Random(42)
        for _ in range(60):
            sx = rng.randint(0, settings.SCREEN_WIDTH)
            sy = rng.randint(0, settings.SCREEN_HEIGHT)
            sy = (sy + self.title_timer // 2) % settings.SCREEN_HEIGHT
            brightness = rng.randint(80, 200)
            screen.set_at((sx, sy), (brightness, brightness, min(brightness + 40, 255)))

        rm = ResourceManager()
        font_large = rm.get_font(None, 72)
        font_medium = rm.get_font(None, 36)
        font_small = rm.get_font(None, 24)

        if self.show_controls:
            self._render_controls(screen, font_medium, font_small)
            return

        # Title with glow effect
        import math
        glow = int(40 * math.sin(self.title_timer * 0.05)) + 215
        title_color = (glow, glow, min(glow + 30, 255))

        title = font_large.render("PHANTASM BLAZE", True, title_color)
        title_x = settings.SCREEN_WIDTH // 2 - title.get_width() // 2
        screen.blit(title, (title_x, 180))

        # Subtitle
        subtitle = font_small.render("~ A Bullet Hell Adventure ~", True, (180, 180, 220))
        sub_x = settings.SCREEN_WIDTH // 2 - subtitle.get_width() // 2
        screen.blit(subtitle, (sub_x, 270))

        # Menu options
        for i, option in enumerate(self.options):
            if i == self.selected:
                color = (255, 255, 100)
                prefix = "> "
            else:
                color = (180, 180, 180)
                prefix = "  "

            text = font_medium.render(prefix + option, True, color)
            x = settings.SCREEN_WIDTH // 2 - text.get_width() // 2
            screen.blit(text, (x, 380 + i * 50))

        # Footer
        footer = font_small.render("Z: Select  |  Arrow Keys: Navigate", True, (120, 120, 150))
        footer_x = settings.SCREEN_WIDTH // 2 - footer.get_width() // 2
        screen.blit(footer, (footer_x, settings.SCREEN_HEIGHT - 60))

    def _render_controls(self, screen, font_medium, font_small):
        title = font_medium.render("CONTROLS", True, (255, 255, 200))
        screen.blit(title, (settings.SCREEN_WIDTH // 2 - title.get_width() // 2, 100))

        controls = [
            ("Arrow Keys / WASD", "Move"),
            ("Shift", "Slow Mode (show hitbox)"),
            ("Z", "Shoot"),
            ("X", "Bomb (clear screen)"),
            ("C", "Switch Weapon"),
        ]

        for i, (key, desc) in enumerate(controls):
            key_text = font_small.render(key, True, (255, 200, 100))
            desc_text = font_small.render(desc, True, (200, 200, 200))
            screen.blit(key_text, (350, 200 + i * 45))
            screen.blit(desc_text, (600, 200 + i * 45))

        back = font_small.render("Press any key to return", True, (150, 150, 180))
        screen.blit(back, (settings.SCREEN_WIDTH // 2 - back.get_width() // 2, 500))
