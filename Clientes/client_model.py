from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal


@dataclass
class ClienteData:
    first_name: str
    last_name: str
    identity_document: str
    birth_date: datetime | None = None
    phone: str | None = None
    email: str | None = None
    address: str | None = None
    company: str | None = None
    occupation: str | None = None
    monthly_income: Decimal | None = None
    credit_score: int = 0
    status: str = "Activo"
    created_at: datetime | None = None
