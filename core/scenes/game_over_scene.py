"""Game Over scene."""

import pygame
from core.scenes.scene_manager import Scene
from core.resources.resource_manager import ResourceManager
import settings


class GameOverScene(Scene):
    def __init__(self, manager, game_scene):
        super().__init__(manager)
        self.game_scene = game_scene
        self.selected = 0
        self.options = ["Retry", "Title"]
        self.timer = 0

    def enter(self):
        self.selected = 0
        self.timer = 0

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected = (self.selected - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected = (self.selected + 1) % len(self.options)
            elif event.key in (pygame.K_RETURN, pygame.K_z):
                if self.selected == 0:
                    self.manager.switch_to("game")
                elif self.selected == 1:
                    self.manager.switch_to("title")

    def update(self, dt: float):
        self.timer += 1

    def render(self, screen: pygame.Surface):
        screen.fill((15, 5, 5))

        rm = ResourceManager()
        font_large = rm.get_font(None, 64)
        font_medium = rm.get_font(None, 36)
        font_small = rm.get_font(None, 24)

        # Game Over title
        import math
        pulse = int(20 * math.sin(self.timer * 0.08)) + 235
        title = font_large.render("GAME OVER", True, (pulse, 50, 50))
        screen.blit(title, (settings.SCREEN_WIDTH // 2 - title.get_width() // 2, 200))

        # Final score
        score = self.game_scene.item_system.score
        score_text = font_medium.render(f"Final Score: {score:,}", True, (255, 255, 200))
        screen.blit(score_text, (settings.SCREEN_WIDTH // 2 - score_text.get_width() // 2, 300))

        # Stats
        graze = self.game_scene.graze_system.graze_count
        stats = font_small.render(f"Graze Count: {graze}", True, (180, 180, 220))
        screen.blit(stats, (settings.SCREEN_WIDTH // 2 - stats.get_width() // 2, 350))

        # Options
        for i, option in enumerate(self.options):
            if i == self.selected:
                color = (255, 255, 100)
                prefix = "> "
            else:
                color = (180, 180, 180)
                prefix = "  "

            text = font_medium.render(prefix + option, True, color)
            x = settings.SCREEN_WIDTH // 2 - text.get_width() // 2
            screen.blit(text, (x, 430 + i * 50))

        # Footer
        footer = font_small.render("Z: Select  |  Arrow Keys: Navigate", True, (100, 100, 130))
        screen.blit(footer, (settings.SCREEN_WIDTH // 2 - footer.get_width() // 2,
                              settings.SCREEN_HEIGHT - 50))
