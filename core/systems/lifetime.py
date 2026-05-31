"""Lifetime system - destroys entities when their lifetime expires."""

from core.ecs.component import Lifetime


class LifetimeSystem:
    def update(self, world, dt: float):
        for entity in world.get_entities_with(Lifetime):
            lt = entity.get_component(Lifetime)
            if lt.remaining > 0:
                lt.remaining -= 1
                if lt.remaining <= 0:
                    world.destroy_entity(entity.id)
