from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


@dataclass
class EvaluationInput:
    client_id: int
    monthly_salary: Decimal
    additional_income: Decimal
    fixed_expenses: Decimal
    employment_type: str
    employment_tenure_months: int | None
    has_guarantor: bool
    guarantor_name: str | None
    guarantor_income: Decimal
    requested_amount: Decimal
    requested_term_months: int


@dataclass
class EvaluationResult:
    risk_level: str
    recommended_amount: Decimal
    debt_ratio: Decimal
    available_income: Decimal
    score_details: dict
    warnings: list[str]
    notes: str | None = None
    evaluation_date: datetime = datetime.utcnow()
