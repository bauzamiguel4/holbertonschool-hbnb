from app.models.review import Review
from app.persistence.repository import SQLAlchemyRepository


class ReviewRepository(SQLAlchemyRepository):
    def __init__(self, db_session=None):
        super().__init__(Review, db_session=db_session)

    def get_reviews_by_place(self, place_id):
        session = self._session()
        return session.query(self.model).filter(self.model.place_id == place_id).all()

    def get_reviews_by_user(self, user_id):
        session = self._session()
        return session.query(self.model).filter(self.model.user_id == user_id).all()
