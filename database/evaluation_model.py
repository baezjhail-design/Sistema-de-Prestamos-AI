from datetime import datetime
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, Numeric
from sqlalchemy.orm import relationship
from .database import Base


class ClientEvaluation(Base):
    __tablename__ = "evaluaciones_clientes"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    analyst_username = Column(String(100), nullable=False)
    evaluated_at = Column(DateTime, default=datetime.utcnow)
    monthly_salary = Column(Numeric(12, 2), nullable=False)
    additional_income = Column(Numeric(12, 2), nullable=True, default=0)
    fixed_expenses = Column(Numeric(12, 2), nullable=False)
    employment_type = Column(String(50), nullable=False)
    employment_tenure_months = Column(Integer, nullable=True)
    has_guarantor = Column(String(5), nullable=False, default="No")
    guarantor_name = Column(String(120), nullable=True)
    guarantor_income = Column(Numeric(12, 2), nullable=True, default=0)
    requested_amount = Column(Numeric(12, 2), nullable=False)
    requested_term_months = Column(Integer, nullable=False)
    risk_level = Column(String(20), nullable=False)
    recommended_amount = Column(Numeric(12, 2), nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    client = relationship("Client")
