"""Entity - an ID with a collection of components."""

_next_entity_id = 0


def generate_entity_id() -> int:
    global _next_entity_id
    _next_entity_id += 1
    return _next_entity_id


class Entity:
    __slots__ = ('id', '_components')

    def __init__(self, entity_id: int = None):
        self.id = entity_id if entity_id is not None else generate_entity_id()
        self._components: dict = {}

    def add_component(self, component):
        self._components[type(component)] = component
        return self

    def remove_component(self, component_type):
        self._components.pop(component_type, None)
        return self

    def get_component(self, component_type):
        return self._components.get(component_type)

    def has_component(self, component_type) -> bool:
        return component_type in self._components

    def has_components(self, *component_types) -> bool:
        return all(ct in self._components for ct in component_types)

    def __contains__(self, component_type):
        return component_type in self._components
