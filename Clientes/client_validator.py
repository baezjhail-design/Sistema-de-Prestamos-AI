from __future__ import annotations

import re
from decimal import Decimal
from datetime import datetime

from .client_model import ClienteData


class ClientValidator:
    CEDULA_PATTERN = re.compile(r"^(?:\d{10}|\d{3}-\d{7}-\d|\d{11})$")
    RNC_PATTERN = re.compile(r"^\d{9}$")
    PHONE_PATTERN = re.compile(r"^\+?\d{7,15}$")
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    @classmethod
    def validate_identity_document(cls, identity_document: str) -> str:
        if not identity_document:
            raise ValueError("La cédula/RNC es obligatoria.")
        identity_document = identity_document.strip()
        normalized = identity_document.replace(" ", "").replace("-", "")
        if cls.CEDULA_PATTERN.fullmatch(normalized):
            return normalized
        if cls.RNC_PATTERN.fullmatch(normalized):
            return normalized
        raise ValueError("Formato de cédula/RNC inválido.")

    @classmethod
    def validate_phone(cls, phone: str | None) -> str | None:
        if phone is None or not phone.strip():
            return None
        phone_value = phone.strip().replace(" ", "").replace("-", "")
        if not cls.PHONE_PATTERN.fullmatch(phone_value):
            raise ValueError("Formato de teléfono inválido.")
        return phone_value

    @classmethod
    def validate_email(cls, email: str | None) -> str | None:
        if email is None or not email.strip():
            return None
        email_value = email.strip().lower()
        if not cls.EMAIL_PATTERN.fullmatch(email_value):
            raise ValueError("Formato de email inválido.")
        return email_value

    @classmethod
    def validate_monthly_income(cls, income) -> Decimal | None:
        if income is None or str(income).strip() == "":
            return None
        try:
            value = Decimal(str(income)).quantize(Decimal("0.01"))
        except Exception as exc:
            raise ValueError("El ingreso mensual debe ser un número válido.") from exc
        if value < Decimal("0.00"):
            raise ValueError("El ingreso mensual no puede ser negativo.")
        return value

    @classmethod
    def validate(cls, data: ClienteData) -> ClienteData:
        first_name = data.first_name.strip() if data.first_name else ""
        last_name = data.last_name.strip() if data.last_name else ""
        if not first_name:
            raise ValueError("El nombre es obligatorio.")
        if not last_name:
            raise ValueError("El apellido es obligatorio.")

        identity_document = cls.validate_identity_document(data.identity_document)
        email = cls.validate_email(data.email)
        phone = cls.validate_phone(data.phone)
        monthly_income = cls.validate_monthly_income(data.monthly_income)

        return ClienteData(
            first_name=first_name,
            last_name=last_name,
            identity_document=identity_document,
            birth_date=data.birth_date,
            phone=phone,
            email=email,
            address=data.address.strip() if data.address else None,
            company=data.company.strip() if data.company else None,
            occupation=data.occupation.strip() if data.occupation else None,
            monthly_income=monthly_income,
            credit_score=data.credit_score,
            status=data.status or "Activo",
            created_at=data.created_at,
        )
