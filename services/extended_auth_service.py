import bcrypt
from sqlalchemy.orm import Session
from database.models import User
from utils.config_utils import load_config


class ExtendedAuthService:
    def __init__(self, session: Session):
        self.session = session
        self._bcrypt_rounds = load_config().get("security", {}).get("bcrypt_rounds", 12)

    def hash_password(self, plain_password: str) -> str:
        return bcrypt.hashpw(
            plain_password.encode("utf-8"),
            bcrypt.gensalt(rounds=self._bcrypt_rounds),
        ).decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

    def authenticate(self, username: str, password: str) -> User | None:
        user = self.session.query(User).filter_by(username=username).first()
        if user and self.verify_password(password, user.password_hash):
            return user
        return None
