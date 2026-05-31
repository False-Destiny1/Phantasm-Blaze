"""Phantasm Blaze - A bullet hell shoot 'em up game."""

import sys
import pygame
import settings
from core.scenes.scene_manager import SceneManager
from core.scenes.title_scene import TitleScene
from core.scenes.game_scene import GameScene
from core.scenes.game_over_scene import GameOverScene
from core.resources.resource_manager import ResourceManager, create_placeholder_surfaces


def main():
    pygame.init()
    screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    pygame.display.set_caption(settings.TITLE)
    clock = pygame.time.Clock()

    # Initialize resource manager and create placeholder assets
    rm = ResourceManager()
    create_placeholder_surfaces(rm)

    # Set up scenes
    scene_manager = SceneManager()

    title_scene = TitleScene(scene_manager)
    game_scene = GameScene(scene_manager)
    game_scene.clock = clock
    game_over_scene = GameOverScene(scene_manager, game_scene)

    scene_manager.register("title", title_scene)
    scene_manager.register("game", game_scene)
    scene_manager.register("game_over", game_over_scene)

    scene_manager.switch_to("title")

    # Main game loop
    running = True
    while running:
        dt = clock.tick(settings.FPS) / (1000.0 / settings.FPS)  # normalize to 60fps

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if scene_manager.current_name == "game":
                        scene_manager.switch_to("title")
                    else:
                        running = False
            scene_manager.handle_event(event)

        scene_manager.update(dt)
        scene_manager.render(screen)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
