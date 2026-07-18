from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import List

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from Users.audit_service import AuditService
from database.models import AuditLog, Client, Loan, Payment


class LoanStatus:
    PENDING = "Pendiente"
    APPROVED = "Aprobado"
    ACTIVE = "Activo"
    PAID = "Pagado"
    DELINQUENT = "En mora"
    CANCELED = "Cancelado"


class AmortizationMethod:
    FRANCAIS = "Frances"
    ALEMAN = "Aleman"
    SIMPLE = "Simple"


class LoanService:
    MAXIMUM_LOAN_MULTIPLIER = Decimal("5.0")
    MINIMUM_CREDIT_SCORE = 0
    DEFAULT_CREDIT_SCORE = 0

    def __init__(self, session: Session):
        self.session = session
        self.audit_service = AuditService(session)

    def _to_decimal(self, value) -> Decimal:
        """Convert value to Decimal with 2-digit currency precision."""
        if value is None:
            return Decimal("0.00")
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def _to_decimal(self, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def _safe_int(self, value, default=0) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return default

    def _validate_status_transition(self, current_status: str, new_status: str) -> bool:
        transitions = {
            LoanStatus.PENDING: {LoanStatus.APPROVED, LoanStatus.CANCELED},
            LoanStatus.APPROVED: {LoanStatus.ACTIVE, LoanStatus.CANCELED},
            LoanStatus.ACTIVE: {LoanStatus.PAID, LoanStatus.DELINQUENT, LoanStatus.CANCELED},
            LoanStatus.DELINQUENT: {LoanStatus.PAID, LoanStatus.CANCELED},
            LoanStatus.PAID: set(),
            LoanStatus.CANCELED: set(),
        }
        allowed = transitions.get(current_status, set())
        return new_status in allowed

    def get_maximum_loan_amount(self, client: Client) -> Decimal:
        monthly_income = self._to_decimal(client.monthly_income or Decimal("0.00"))
        credit_score = self._safe_int(client.credit_score, self.DEFAULT_CREDIT_SCORE)
        score_factor = Decimal("1.0") + Decimal(str(min(credit_score, 100))) / Decimal("100")
        max_by_income = monthly_income * self.MAXIMUM_LOAN_MULTIPLIER
        maximum = max_by_income * score_factor
        return maximum.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def calculate_amortization_schedule(
        self,
        principal,
        annual_interest_rate,
        term_months,
        method: str = AmortizationMethod.FRANCAIS,
        start_date: datetime | None = None,
    ) -> List[dict]:
        principal = self._to_decimal(principal)
        annual_interest_rate = self._to_decimal(annual_interest_rate)
        term_months = self._safe_int(term_months, 0)
        start_date = start_date or datetime.utcnow()

        if principal <= Decimal("0.00"):
            raise ValueError("El monto del préstamo debe ser mayor que cero.")
        if term_months <= 0:
            raise ValueError("El plazo debe ser mayor que cero meses.")
        if annual_interest_rate < Decimal("0.00"):
            raise ValueError("La tasa de interés no puede ser negativa.")

        schedule: List[dict] = []
        monthly_rate = (annual_interest_rate / Decimal("100")) / Decimal("12")
        remaining = principal

        if method == AmortizationMethod.FRANCAIS:
            if monthly_rate == Decimal("0.00"):
                payment = principal / term_months
            else:
                payment = principal * (monthly_rate / (Decimal("1.00") - (Decimal("1.00") + monthly_rate) ** (-term_months)))
            payment = payment.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            for period in range(1, term_months + 1):
                interest = (remaining * monthly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                principal_paid = (payment - interest).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                remaining = (remaining - principal_paid).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if period == term_months and remaining != Decimal("0.00"):
                    principal_paid += remaining
                    payment += remaining
                    remaining = Decimal("0.00")
                schedule.append({
                    "period": period,
                    "payment": float(payment),
                    "interest": float(interest),
                    "principal": float(principal_paid),
                    "balance": float(remaining),
                })
        elif method == AmortizationMethod.ALEMAN:
            principal_payment = (principal / term_months).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            for period in range(1, term_months + 1):
                interest = (remaining * monthly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                payment = (principal_payment + interest).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                remaining = (remaining - principal_payment).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if period == term_months and remaining != Decimal("0.00"):
                    remaining = Decimal("0.00")
                schedule.append({
                    "period": period,
                    "payment": float(payment),
                    "interest": float(interest),
                    "principal": float(principal_payment),
                    "balance": float(remaining),
                })
        elif method == AmortizationMethod.SIMPLE:
            principal_payment = (principal / term_months).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            for period in range(1, term_months + 1):
                interest = (principal * monthly_rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                payment = (principal_payment + interest).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                remaining = (remaining - principal_payment).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                if period == term_months and remaining != Decimal("0.00"):
                    remaining = Decimal("0.00")
                schedule.append({
                    "period": period,
                    "payment": float(payment),
                    "interest": float(interest),
                    "principal": float(principal_payment),
                    "balance": float(remaining),
                })
        else:
            raise ValueError(f"Método de amortización desconocido: {method}")

        return schedule

    def create_loan(
        self,
        actor_user,
        client_id: int,
        loan_number: str,
        amount,
        interest_rate,
        term_months: int,
        frequency: str,
        amortization_method: str = AmortizationMethod.FRANCAIS,
        start_date: datetime | None = None,
        notes: str | None = None,
    ) -> Loan:
        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para crear préstamos.")

        loan_number = loan_number.strip()
        if not loan_number:
            raise ValueError("El número de préstamo es obligatorio.")

        amount_dec = self._to_decimal(amount)
        interest_rate_dec = self._to_decimal(interest_rate)
        start_date = start_date or datetime.utcnow()
        term_months = self._safe_int(term_months, 0)

        if amount_dec <= Decimal("0.00"):
            raise ValueError("El monto del préstamo debe ser mayor que cero.")
        if interest_rate_dec < Decimal("0.00"):
            raise ValueError("La tasa de interés no puede ser negativa.")
        if term_months <= 0:
            raise ValueError("El plazo debe ser mayor que cero meses.")

        client = self.session.query(Client).filter_by(id=client_id).first()
        if not client:
            raise ValueError("Cliente no encontrado.")

        max_amount = self.get_maximum_loan_amount(client)
        if amount_dec > max_amount:
            raise ValueError(
                f"El monto solicitado excede el límite autorizado para este cliente: {max_amount:.2f}."
            )

        end_date = start_date + timedelta(days=term_months * 30)

        loan = Loan(
            loan_number=loan_number,
            client_id=client_id,
            amount=amount_dec,
            interest_rate=interest_rate_dec,
            term_months=term_months,
            frequency=frequency,
            amortization_method=amortization_method,
            start_date=start_date,
            end_date=end_date,
            status=LoanStatus.PENDING,
        )

        try:
            with self.session.begin():
                self.session.add(loan)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="crear_prestamo",
                    entity="Prestamo",
                    entity_id=loan_number,
                    details=(
                        f"Préstamo creado para cliente {client.first_name} {client.last_name}. "
                        f"Monto: {amount_dec:.2f}, tasa: {interest_rate_dec:.2f}%, plazo: {term_months} meses, "
                        f"método: {amortization_method}."
                    ),
                    commit=False,
                )

            self.session.refresh(loan)
            return loan
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo crear el préstamo. Por favor intente de nuevo.") from error

    def update_loan_status(self, actor_user, loan_id: int, new_status: str) -> Loan:
        loan = self.session.query(Loan).filter_by(id=loan_id).first()
        if not loan:
            raise ValueError("Préstamo no encontrado.")

        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para cambiar el estado del préstamo.")

        if not self._validate_status_transition(loan.status, new_status):
            raise ValueError(
                f"Transición de estado no permitida: {loan.status} -> {new_status}."
            )

        old_status = loan.status
        loan.status = new_status

        try:
            with self.session.begin():
                self.session.add(loan)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="cambiar_estado_prestamo",
                    entity="Prestamo",
                    entity_id=str(loan.id),
                    details=(
                        f"Estado de préstamo {loan.loan_number} cambiado de {old_status} a {new_status}."
                    ),
                    commit=False,
                )
            self.session.refresh(loan)
            return loan
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo actualizar el estado del préstamo.") from error

    def list_loans(self):
        loans = self.session.query(Loan).join(Client).all()
        result = []
        for loan in loans:
            result.append({
                "id": loan.id,
                "loan_number": loan.loan_number,
                "client_name": f"{loan.client.first_name} {loan.client.last_name}",
                "amount": float(self._to_decimal(loan.amount)),
                "status": loan.status,
                "start_date": loan.start_date.strftime("%Y-%m-%d") if loan.start_date else "",
                "end_date": loan.end_date.strftime("%Y-%m-%d") if loan.end_date else "",
                "method": loan.amortization_method,
            })
        return result

    def get_loan(self, loan_id: int) -> Loan:
        loan = self.session.query(Loan).filter_by(id=loan_id).first()
        if not loan:
            raise ValueError("Préstamo no encontrado.")
        return loan

    def get_loan_schedule(self, loan_id: int) -> List[dict]:
        loan = self.get_loan(loan_id)
        return self.calculate_amortization_schedule(
            principal=loan.amount,
            annual_interest_rate=loan.interest_rate,
            term_months=loan.term_months,
            method=loan.amortization_method,
            start_date=loan.start_date,
        )

    def get_client_loan_limit(self, client_id: int) -> Decimal:
        client = self.session.query(Client).filter_by(id=client_id).first()
        if not client:
            raise ValueError("Cliente no encontrado.")
        return self.get_maximum_loan_amount(client)
