from app.models.amenity import Amenity
from app.persistence.repository import SQLAlchemyRepository


class AmenityRepository(SQLAlchemyRepository):
    def __init__(self, db_session=None):
        super().__init__(Amenity, db_session=db_session)

    def get_amenity_by_name(self, name):
        if not name:
            return None
        return self.get_by_attribute("name", name.strip())
