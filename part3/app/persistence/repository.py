from abc import ABC, abstractmethod


class Repository(ABC):
    @abstractmethod
    def add(self, obj):
        raise NotImplementedError

    @abstractmethod
    def get(self, obj_id):
        raise NotImplementedError

    @abstractmethod
    def get_all(self):
        raise NotImplementedError

    @abstractmethod
    def update(self, obj_id, data):
        raise NotImplementedError

    @abstractmethod
    def delete(self, obj_id):
        raise NotImplementedError

    @abstractmethod
    def get_by_attribute(self, attr_name, value):
        raise NotImplementedError


class InMemoryRepository(Repository):
    def __init__(self):
        self._storage = {}

    def add(self, obj):
        self._storage[obj.id] = obj

    def get(self, obj_id):
        return self._storage.get(obj_id)

    def get_all(self):
        return list(self._storage.values())

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if obj is not None:
            obj.update(data)
        return obj

    def delete(self, obj_id):
        return self._storage.pop(obj_id, None)

    def get_by_attribute(self, attr_name, value):
        for obj in self._storage.values():
            if getattr(obj, attr_name, None) == value:
                return obj
        return None
