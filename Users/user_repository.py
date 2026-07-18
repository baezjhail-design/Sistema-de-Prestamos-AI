from sqlalchemy.orm import Session
from database.models import User


class UserRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_by_username(self, username: str) -> User | None:
        return self.session.query(User).filter_by(username=username).first()

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.commit()
        return user

    def commit(self):
        self.session.commit()

    def rollback(self):
        self.session.rollback()
