import os
import shutil
from datetime import datetime
from database.models import User, Configuration
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError


class ConfigurationController:
    def __init__(self, session: Session):
        self.session = session

    def change_password(self, user_id: int, current_password: str, new_password: str, auth_service) -> None:
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            raise ValueError("Usuario no encontrado.")

        if not auth_service.verify_password(current_password, user.password_hash):
            raise ValueError("La contraseña actual es incorrecta.")

        if len(new_password) < 8:
            raise ValueError("La nueva contraseña debe tener al menos 8 caracteres.")

        user.password_hash = auth_service.hash_password(new_password)
        self.session.commit()

    def get_user_history(self, user_id: int) -> list[dict]:
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            return []

        history = [
            {"fecha": user.created_at.strftime("%Y-%m-%d %H:%M"), "evento": "Cuenta creada"},
            {"fecha": datetime.utcnow().strftime("%Y-%m-%d %H:%M"), "evento": "Último acceso"},
        ]
        return history

    def create_backup(self, backup_folder: str, db_path: str) -> str:
        os.makedirs(backup_folder, exist_ok=True)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_folder, f"backup_{timestamp}.db")
        shutil.copy2(db_path, backup_path)
        return backup_path

    def delete_account(self, user_id: int) -> None:
        user = self.session.query(User).filter_by(id=user_id).first()
        if not user:
            raise ValueError("Usuario no encontrado.")

        self.session.delete(user)
        self.session.commit()

    def get_configuration(self) -> Configuration | None:
        return self.session.query(Configuration).first()

    def update_configuration(self, data: dict) -> Configuration:
        config = self.get_configuration()
        if not config:
            config = Configuration(**data)
            self.session.add(config)
        else:
            for key, value in data.items():
                setattr(config, key, value)
        self.session.commit()
        return config
