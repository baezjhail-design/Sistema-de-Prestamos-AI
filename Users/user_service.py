import bcrypt
import random
import string
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from database.models import Role, User
from Users.audit_service import AuditService


class UserService:
    def __init__(self, session: Session):
        self.session = session
        self.audit_service = AuditService(session)

    def _hash_password(self, plain_password: str) -> str:
        return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def _require_role(self, actor_user, allowed_roles):
        if actor_user is None or actor_user.role is None or actor_user.role.name not in allowed_roles:
            raise PermissionError(f"Acceso denegado. Se requiere uno de los roles: {', '.join(allowed_roles)}.")

    def get_by_username(self, username: str) -> User | None:
        return self.session.query(User).filter_by(username=username).first()

    def list_users(self, actor_user):
        self._require_role(actor_user, ["Administrador", "Analista"])
        return self.session.query(User).all()

    def create_user(self, actor_user, username: str, password: str, role_name: str, full_name: str = None, email: str = None) -> User:
        self._require_role(actor_user, ["Administrador"])
        role = self.session.query(Role).filter_by(name=role_name).first()
        if not role:
            raise ValueError(f"El rol '{role_name}' no existe.")

        if len(password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")

        password_hash = self._hash_password(password)
        user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            full_name=full_name,
            email=email,
            is_active=True,
        )
        self.session.add(user)
        try:
            self.session.commit()
            self.audit_service.log_action(
                actor_username=actor_user.username,
                action="crear_usuario",
                entity="Usuario",
                entity_id=username,
                details=f"Rol asignado: {role_name}",
            )
            return user
        except IntegrityError as error:
            self.session.rollback()
            raise ValueError("No se pudo crear el usuario. El nombre o el correo ya están en uso.") from error

    def register_user(
        self,
        username: str,
        password: str,
        full_name: str = None,
        email: str = None,
        phone: str = None,
        company: str = None,
        age: str = None,
    ) -> User:
        if not username or not password or not email:
            raise ValueError("Usuario, contraseña y correo electrónico son obligatorios.")

        if len(password) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres.")

        if self.session.query(User).filter_by(username=username).first():
            raise ValueError("El nombre de usuario ya está en uso.")

        if self.session.query(User).filter_by(email=email).first():
            raise ValueError("El correo electrónico ya está en uso.")

        # Obtener o crear el rol "Cajero"
        role = self.session.query(Role).filter_by(name="Cajero").first()
        if not role:
            # Si no existe, crear el rol Cajero
            role = Role(name="Cajero", description="Acceso de caja y pagos")
            self.session.add(role)
            self.session.commit()

        password_hash = self._hash_password(password)
        confirmation_code = self._generate_confirmation_code()
        user = User(
            username=username,
            password_hash=password_hash,
            role=role,
            full_name=full_name,
            email=email,
            phone=phone,
            company=company,
            age=int(age) if age and age.isdigit() else None,
            email_confirmed=False,
            confirmation_code=confirmation_code,
            is_active=True,
        )
        self.session.add(user)
        try:
            self.session.commit()
            self.audit_service.log_action(
                actor_username=username,
                action="registro_usuario",
                entity="Usuario",
                entity_id=username,
                details="Nuevo usuario registrado desde la pantalla de inicio.",
            )
            return user
        except IntegrityError as error:
            self.session.rollback()
            raise ValueError("No se pudo registrar el usuario. El nombre o el correo ya están en uso.") from error

    def _generate_confirmation_code(self, length: int = 6) -> str:
        return "".join(random.choices(string.digits, k=length))

    def delete_user(self, actor_user, username: str):
        self._require_role(actor_user, ["Administrador"])
        if actor_user.username == username:
            raise ValueError("No puede eliminar el usuario con el que ha iniciado sesión.")

        user = self.get_by_username(username)
        if not user:
            raise ValueError(f"Usuario '{username}' no encontrado.")

        self.session.delete(user)
        self.session.commit()
        self.audit_service.log_action(
            actor_username=actor_user.username,
            action="eliminar_usuario",
            entity="Usuario",
            entity_id=username,
            details=f"El usuario {username} fue eliminado.",
        )
        return True

    def change_user_role(self, actor_user, username: str, role_name: str):
        self._require_role(actor_user, ["Administrador"])
        user = self.get_by_username(username)
        if not user:
            raise ValueError(f"Usuario '{username}' no encontrado.")

        role = self.session.query(Role).filter_by(name=role_name).first()
        if not role:
            raise ValueError(f"El rol '{role_name}' no existe.")

        user.role = role
        self.session.commit()
        self.audit_service.log_action(
            actor_username=actor_user.username,
            action="cambiar_rol_usuario",
            entity="Usuario",
            entity_id=username,
            details=f"Nuevo rol: {role_name}",
        )
        return user

    def get_or_create_default_admin(self) -> User:
        admin_user = self.get_by_username("admin")
        if admin_user:
            return admin_user

        role = self.session.query(Role).filter_by(name="Administrador").first()
        if not role:
            raise ValueError("No existe el rol Administrador.")

        password_hash = self._hash_password("Admin123!")
        admin_user = User(
            username="admin",
            password_hash=password_hash,
            full_name="Administrador Principal",
            email="admin@sistema.com",
            role=role,
            is_active=True,
        )
        self.session.add(admin_user)
        self.session.commit()
        return admin_user
