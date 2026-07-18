from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Boolean, Text, Numeric
from sqlalchemy.orm import relationship
from .database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(150), nullable=True)
    email = Column(String(120), unique=True, nullable=True)
    age = Column(Integer, nullable=True)
    phone = Column(String(50), nullable=True)
    company = Column(String(120), nullable=True)
    email_confirmed = Column(Boolean, default=False)
    confirmation_code = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)

    role = relationship("Role", back_populates="users")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    actor_username = Column(String(50), nullable=False)
    action = Column(String(120), nullable=False)
    entity = Column(String(120), nullable=False)
    entity_id = Column(String(120), nullable=True)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class Client(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    identity_document = Column(String(50), unique=True, nullable=False)
    birth_date = Column(DateTime, nullable=True)
    phone = Column(String(50), nullable=True)
    email = Column(String(120), unique=True, nullable=True)
    address = Column(String(255), nullable=True)
    company = Column(String(120), nullable=True)
    occupation = Column(String(120), nullable=True)
    monthly_income = Column(Numeric(12, 2), nullable=True)
    credit_score = Column(Integer, nullable=True, default=0)
    status = Column(String(50), default="Activo")
    created_at = Column(DateTime, default=datetime.utcnow)


class Loan(Base):
    __tablename__ = "prestamos"

    id = Column(Integer, primary_key=True, index=True)
    loan_number = Column(String(50), unique=True, nullable=False)
    client_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    term_months = Column(Integer, nullable=False)
    frequency = Column(String(50), nullable=False)
    amortization_method = Column(String(50), nullable=False, default="Frances")
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    status = Column(String(50), default="Pendiente")
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client")
    payments = relationship("Payment", back_populates="loan")


class Payment(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, ForeignKey("prestamos.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    payment_date = Column(DateTime, nullable=False)
    method = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    loan = relationship("Loan", back_populates="payments")


class Configuration(Base):
    __tablename__ = "configuracion"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String(255), nullable=True)
    address = Column(String(255), nullable=True)
    email = Column(String(120), nullable=True)
    phone = Column(String(50), nullable=True)
    currency = Column(String(20), default="USD")
    tax_rate = Column(Numeric(5, 2), default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
