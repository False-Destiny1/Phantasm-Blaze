"""Scene manager for handling game state transitions."""

import pygame


class Scene:
    def __init__(self, manager):
        self.manager = manager

    def enter(self):
        pass

    def exit(self):
        pass

    def handle_event(self, event: pygame.event.Event):
        pass

    def update(self, dt: float):
        pass

    def render(self, screen: pygame.Surface):
        pass


class SceneManager:
    def __init__(self):
        self._scenes: dict[str, Scene] = {}
        self._current: Scene | None = None
        self._current_name: str = ""

    def register(self, name: str, scene: Scene):
        self._scenes[name] = scene

    def switch_to(self, name: str):
        if self._current:
            self._current.exit()
        self._current = self._scenes[name]
        self._current_name = name
        self._current.enter()

    @property
    def current_name(self) -> str:
        return self._current_name

    def handle_event(self, event: pygame.event.Event):
        if self._current:
            self._current.handle_event(event)

    def update(self, dt: float):
        if self._current:
            self._current.update(dt)

    def render(self, screen: pygame.Surface):
        if self._current:
            self._current.render(screen)
