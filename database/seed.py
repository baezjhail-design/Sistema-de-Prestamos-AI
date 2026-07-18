import os
import bcrypt
from sqlalchemy.exc import IntegrityError
from .database import SessionLocal, engine
from .models import Base, Role, User, Configuration
from utils.config_utils import load_config


def seed_data() -> None:
    """Inicializa datos en la base de datos: roles, admin, y configuración."""
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()

    # Crear roles (siempre)
    try:
        admin_role = Role(name="Administrador", description="Acceso total al sistema")
        cashier_role = Role(name="Cajero", description="Acceso de caja y pagos")
        analyst_role = Role(name="Analista", description="Acceso a reportes y finanzas")

        session.add_all([admin_role, cashier_role, analyst_role])
        session.flush()  # Asegurar que se preparen
        session.commit()
    except IntegrityError:
        session.rollback()
        admin_role = session.query(Role).filter_by(name="Administrador").first()
        cashier_role = session.query(Role).filter_by(name="Cajero").first()
        analyst_role = session.query(Role).filter_by(name="Analista").first()

    # Crear admin preconfigurado (siempre, con email confirmado)
    try:
        existing_admin = session.query(User).filter_by(username="admin").first()
        if not existing_admin:
            password = bcrypt.hashpw(b"Admin123!", bcrypt.gensalt()).decode("utf-8")
            admin_user = User(
                username="admin",
                password_hash=password,
                full_name="Administrador Principal",
                email="admin@sistema.com",
                phone="",
                company="",
                age=None,
                role=admin_role,
                is_active=True,
                email_confirmed=True,  # Admin ya tiene email confirmado
                confirmation_code=None,
            )
            session.add(admin_user)
            session.flush()  # Asegurar que se prepare antes de commit
            session.commit()
    except IntegrityError as e:
        session.rollback()
        print(f"Admin already exists or error: {e}")

    session.close()
