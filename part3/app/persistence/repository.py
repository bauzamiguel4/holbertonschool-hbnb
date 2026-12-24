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


class SQLAlchemyRepository(Repository):
    def __init__(self, model, db_session=None):
        self.model = model
        self._db_session = db_session

    def _session(self):
        if self._db_session is not None:
            return self._db_session
        from app.extensions import db
        return db.session

    def add(self, obj):
        session = self._session()
        session.add(obj)
        session.commit()

    def get(self, obj_id):
        session = self._session()
        return session.query(self.model).get(obj_id)

    def get_all(self):
        session = self._session()
        return session.query(self.model).all()

    def update(self, obj_id, data):
        obj = self.get(obj_id)
        if obj is None:
            return None
        for key, value in data.items():
            if hasattr(obj, key) and key not in ("id", "created_at"):
                setattr(obj, key, value)
        self._session().commit()
        return obj

    def delete(self, obj_id):
        obj = self.get(obj_id)
        if obj is None:
            return False
        session = self._session()
        session.delete(obj)
        session.commit()
        return True

    def get_by_attribute(self, attr_name, value):
        session = self._session()
        column = getattr(self.model, attr_name, None)
        if column is None:
            return None
        return session.query(self.model).filter(column == value).first()
