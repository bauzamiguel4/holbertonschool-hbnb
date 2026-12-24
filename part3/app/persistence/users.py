from app.models.user import User
from app.persistence.repository import SQLAlchemyRepository


class UserRepository(SQLAlchemyRepository):
    def __init__(self, db_session=None):
        super().__init__(User, db_session=db_session)

    def get_user_by_email(self, email):
        if not email:
            return None
        return self.get_by_attribute("email", email.strip().lower())
