from app.models.place import Place
from app.persistence.repository import SQLAlchemyRepository


class PlaceRepository(SQLAlchemyRepository):
    def __init__(self, db_session=None):
        super().__init__(Place, db_session=db_session)

    def get_places_by_owner(self, owner_id):
        session = self._session()
        return session.query(self.model).filter(self.model.owner_id == owner_id).all()
