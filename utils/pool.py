"""Object pool for recycling game objects to reduce GC pressure."""


class ObjectPool:
    def __init__(self, factory, initial_size: int = 100):
        self._factory = factory
        self._available: list = []
        self._in_use: set = set()
        for _ in range(initial_size):
            self._available.append(factory())

    def acquire(self):
        if self._available:
            obj = self._available.pop()
        else:
            obj = self._factory()
        self._in_use.add(id(obj))
        return obj

    def release(self, obj):
        obj_id = id(obj)
        if obj_id in self._in_use:
            self._in_use.discard(obj_id)
            self._available.append(obj)

    def release_all(self):
        self._available.extend(self._in_use)
        self._in_use.clear()

    @property
    def available_count(self) -> int:
        return len(self._available)

    @property
    def in_use_count(self) -> int:
        return len(self._in_use)
