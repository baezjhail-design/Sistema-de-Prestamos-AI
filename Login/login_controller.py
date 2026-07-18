from database.database import SessionLocal
from database.models import User
from services.auth_service import AuthService
from services.email_service import EmailService
from Users.audit_service import AuditService
from Users.user_service import UserService


class LoginController:
    def __init__(self):
        self.session = SessionLocal()
        self.auth_service = AuthService(self.session)
        self.user_service = UserService(self.session)
        self.audit_service = AuditService(self.session)
        self.email_service = EmailService()

    def authenticate(self, username: str, password: str):
        user = self.auth_service.authenticate(username, password)
        if user:
            if not user.email_confirmed:
                raise ValueError(
                    "Debes confirmar tu correo electrónico antes de iniciar sesión."
                )
            self.audit_service.log_action(
                actor_username=username,
                action="login_exitoso",
                entity="Usuario",
                entity_id=username,
                details="Inicio de sesión exitoso.",
            )
            return user

        self.audit_service.log_action(
            actor_username=username,
            action="login_fallido",
            entity="Usuario",
            entity_id=username,
            details="Intento de inicio de sesión fallido.",
        )
        raise ValueError("Usuario o contraseña incorrectos.")

    def register_user(
        self,
        username: str,
        password: str,
        full_name: str,
        age: str,
        phone: str,
        email: str,
        company: str,
    ):
        user = self.user_service.register_user(
            username=username,
            password=password,
            full_name=full_name,
            email=email,
            phone=phone,
            company=company,
            age=age,
        )

        message = "Usuario registrado correctamente."
        if email:
            try:
                self.email_service.send_confirmation_email(
                    to_email=email,
                    username=username,
                    confirmation_code=user.confirmation_code,
                )
                message += " Se ha enviado un código de confirmación al correo."
            except Exception as exc:
                message += f" No se pudo enviar el correo de confirmación: {exc}"

        return user, message

    def confirm_email(self, username: str, code: str):
        user = self.session.query(User).filter_by(username=username).first()
        if not user:
            user = self.session.query(User).filter_by(email=username).first()

        if not user:
            raise ValueError("No se encontró un usuario con ese nombre o correo.")

        if user.email_confirmed:
            return user

        if not user.confirmation_code or user.confirmation_code != code:
            raise ValueError("El código de confirmación es incorrecto.")

        user.email_confirmed = True
        user.confirmation_code = None
        self.session.commit()
        self.audit_service.log_action(
            actor_username=user.username,
            action="confirmar_email",
            entity="Usuario",
            entity_id=user.username,
            details="Correo electrónico confirmado.",
        )
        return user

    def get_or_create_default_admin(self):
        return self.user_service.get_or_create_default_admin()
