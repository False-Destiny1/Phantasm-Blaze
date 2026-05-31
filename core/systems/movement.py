"""Movement system - updates positions based on velocities."""

from core.ecs.component import Position, Velocity, PlayerControlled, Item
import settings


class MovementSystem:
    def update(self, world, dt: float):
        for entity in world.get_entities_with(Position, Velocity):
            pos = entity.get_component(Position)
            vel = entity.get_component(Velocity)

            pos.x += vel.vx * dt
            pos.y += vel.vy * dt

            # Player boundary constraints
            if entity.has_component(PlayerControlled):
                pos.x = max(16, min(settings.SCREEN_WIDTH - 16, pos.x))
                pos.y = max(16, min(settings.SCREEN_HEIGHT - 16, pos.y))

            # Item gravity (falling down)
            if entity.has_component(Item):
                item = entity.get_component(Item)
                if not item.attracted:
                    vel.vy = min(vel.vy + 0.02, 2.0)  # gentle gravity
