from sqlalchemy import inspect, text

from .database import Base, engine
from . import models, evaluation_model


def apply_migrations() -> None:
    inspector = inspect(engine)
    Base.metadata.create_all(bind=engine)

    if inspector.has_table("clientes"):
        columns = [column["name"] for column in inspector.get_columns("clientes")]
        if "credit_score" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE clientes ADD COLUMN credit_score INTEGER DEFAULT 0")
                )
                connection.commit()

    if inspector.has_table("prestamos"):
        columns = [column["name"] for column in inspector.get_columns("prestamos")]
        if "amortization_method" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text(
                        "ALTER TABLE prestamos ADD COLUMN amortization_method VARCHAR(50) NOT NULL DEFAULT 'Frances'"
                    )
                )
                connection.commit()
        if "status" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text(
                        "ALTER TABLE prestamos ADD COLUMN status VARCHAR(50) NOT NULL DEFAULT 'Pendiente'"
                    )
                )
                connection.commit()

    if inspector.has_table("usuarios"):
        columns = [column["name"] for column in inspector.get_columns("usuarios")]
        if "phone" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE usuarios ADD COLUMN phone VARCHAR(50)")
                )
                connection.commit()
        if "company" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE usuarios ADD COLUMN company VARCHAR(120)" )
                )
                connection.commit()
        if "email_confirmed" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE usuarios ADD COLUMN email_confirmed INTEGER DEFAULT 0")
                )
                connection.commit()
        if "confirmation_code" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE usuarios ADD COLUMN confirmation_code VARCHAR(20)" )
                )
                connection.commit()
        if "age" not in columns:
            with engine.connect() as connection:
                connection.execute(
                    text("ALTER TABLE usuarios ADD COLUMN age INTEGER")
                )
                connection.commit()
