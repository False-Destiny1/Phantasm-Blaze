"""World - manages entities and systems."""

from core.ecs.entity import Entity


class World:
    def __init__(self):
        self._entities: dict[int, Entity] = {}
        self._systems: list = []
        self._pending_destroy: list[int] = []

    def create_entity(self) -> Entity:
        entity = Entity()
        self._entities[entity.id] = entity
        return entity

    def destroy_entity(self, entity_id: int):
        self._pending_destroy.append(entity_id)

    def _flush_destroyed(self):
        for eid in self._pending_destroy:
            self._entities.pop(eid, None)
        self._pending_destroy.clear()

    def get_entity(self, entity_id: int) -> Entity | None:
        return self._entities.get(entity_id)

    def get_entities_with(self, *component_types) -> list[Entity]:
        return [
            e for e in self._entities.values()
            if e.has_components(*component_types)
        ]

    def register_system(self, system, priority: int = 0):
        self._systems.append((priority, system))
        self._systems.sort(key=lambda x: x[0])

    def update(self, dt: float = 1.0):
        for _, system in self._systems:
            if hasattr(system, 'update'):
                system.update(self, dt)
        self._flush_destroyed()

    @property
    def entity_count(self) -> int:
        return len(self._entities)

    def clear(self):
        self._entities.clear()
        self._pending_destroy.clear()
