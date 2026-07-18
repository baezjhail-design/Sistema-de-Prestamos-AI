from decimal import Decimal, getcontext
from datetime import datetime
from database.database import SessionLocal
from database.evaluation_model import ClientEvaluation
from database.models import Client, Loan, Payment
from .evaluation_model import EvaluationInput, EvaluationResult

getcontext().prec = 10


class EvaluationService:
    DEFAULT_MAX_DEBT_RATIO = Decimal("0.35")
    FORMAL_EMPLOYMENT_BONUS = Decimal("0.05")
    INDEPENDENT_EMPLOYMENT_PENALTY = Decimal("0.10")
    EMPLOYMENT_TENURE_THRESHOLD = 6
    GUARANTOR_BONUS = Decimal("0.10")

    def __init__(self, session=None, config=None):
        self.session = session or SessionLocal()
        self.config = config or {
            "max_debt_ratio": Decimal("0.35"),
            "min_tenure_months": 6,
            "guarantor_weight": Decimal("0.10"),
        }

    def evaluate_cliente(self, evaluation_input: EvaluationInput, analyst_username: str, persist: bool = True) -> EvaluationResult:
        if evaluation_input.monthly_salary <= 0:
            raise ValueError("El salario mensual debe ser mayor a 0.")

        client = self.session.query(Client).filter_by(id=evaluation_input.client_id).first()
        history = self._build_client_history(client)
        available_income = self._calculate_available_income(evaluation_input)
        installment = self._calculate_installment(evaluation_input.requested_amount, evaluation_input.requested_term_months)
        debt_ratio = self._calculate_debt_ratio(installment, available_income)
        risk_level, warnings = self._calculate_risk_level(
            client,
            history,
            evaluation_input,
            available_income,
            debt_ratio,
        )
        recommended_amount = self._calculate_recommended_amount(
            available_income,
            evaluation_input.requested_term_months,
            risk_level,
        )

        result = EvaluationResult(
            risk_level=risk_level,
            recommended_amount=recommended_amount,
            debt_ratio=debt_ratio,
            available_income=available_income,
            score_details={
                "available_income": str(available_income),
                "installment": str(installment),
                "debt_ratio": str(debt_ratio),
            },
            warnings=warnings,
            notes=None,
        )
        if persist:
            if client is None:
                raise ValueError("No se puede guardar la evaluación: cliente no encontrado.")
            self._save_evaluation(evaluation_input, result, analyst_username)
        return result

    def _calculate_available_income(self, evaluation_input: EvaluationInput) -> Decimal:
        additional_weight = Decimal("0.5")
        available_income = (
            evaluation_input.monthly_salary + evaluation_input.additional_income * additional_weight
        ) - evaluation_input.fixed_expenses
        return max(Decimal("0"), available_income)

    def _calculate_installment(self, amount: Decimal, term_months: int) -> Decimal:
        if term_months <= 0:
            raise ValueError("El plazo debe ser mayor que 0.")
        return amount / Decimal(term_months)

    def _calculate_debt_ratio(self, installment: Decimal, available_income: Decimal) -> Decimal:
        if available_income == 0:
            return Decimal("1")
        return (installment / available_income).quantize(Decimal("0.01"))

    def _calculate_risk_level(self, client, history, evaluation_input: EvaluationInput, available_income: Decimal, debt_ratio: Decimal):
        warnings = []
        if client is None:
            warnings.append("Cliente no encontrado en la base de datos.")
            client_type = "new"
        else:
            client_type = "existing"

        if history["active_mora"]:
            warnings.append("Cliente con préstamo en mora activa.")
            return "ALTO", warnings

        max_ratio = self.config.get("max_debt_ratio", self.DEFAULT_MAX_DEBT_RATIO)
        if debt_ratio > max_ratio:
            warnings.append("La cuota propuesta excede el máximo porcentaje de ingreso disponible.")

        if evaluation_input.employment_type == "independiente":
            warnings.append("Empleo independiente requiere mayor análisis de riesgo.")

        if evaluation_input.employment_tenure_months is not None and evaluation_input.employment_tenure_months < self.config.get("min_tenure_months", self.EMPLOYMENT_TENURE_THRESHOLD):
            warnings.append("Antigüedad laboral menor al mínimo recomendado.")

        if evaluation_input.has_guarantor and evaluation_input.guarantor_income > 0:
            warnings.append("Garante con ingresos verificables aumenta la probabilidad de aprobación.")

        if client_type == "new" and not warnings:
            return "BAJO", warnings

        late_ratio = history["late_ratio"]
        if late_ratio >= Decimal("0.3"):
            warnings.append("Más del 30% de los pagos anteriores han sido tardíos.")

        if debt_ratio <= max_ratio * Decimal("0.8") and not warnings:
            return "BAJO", warnings

        if debt_ratio <= max_ratio or history["late_ratio"] <= Decimal("0.15"):
            return "MEDIO", warnings

        return "ALTO", warnings

    def _calculate_recommended_amount(self, available_income: Decimal, term_months: int, risk_level: str) -> Decimal:
        base_amount = available_income * self.config.get("max_debt_ratio", self.DEFAULT_MAX_DEBT_RATIO) * Decimal(term_months)
        if risk_level == "MEDIO":
            base_amount *= Decimal("0.75")
        elif risk_level == "ALTO":
            base_amount *= Decimal("0.5")
        return base_amount.quantize(Decimal("0.01"))

    def _build_client_history(self, client):
        if client is None:
            return {
                "active_mora": False,
                "late_ratio": Decimal("0"),
                "total_loans": 0,
                "on_time_ratio": Decimal("0"),
            }

        loans = self.session.query(Loan).filter_by(client_id=client.id).all()
        late_payments = 0
        total_payments = 0
        active_mora = False

        for loan in loans:
            for payment in getattr(loan, "payments", []):
                total_payments += 1
                if loan.end_date and payment.payment_date > loan.end_date:
                    late_payments += 1
            if loan.status and loan.status.lower() == "mora":
                active_mora = True

        late_ratio = Decimal("0")
        if total_payments:
            late_ratio = (Decimal(late_payments) / Decimal(total_payments)).quantize(Decimal("0.01"))

        return {
            "active_mora": active_mora,
            "late_ratio": late_ratio,
            "total_loans": len(loans),
            "on_time_ratio": Decimal("1") - late_ratio,
        }

    def _save_evaluation(self, evaluation_input: EvaluationInput, result: EvaluationResult, analyst_username: str):
        evaluation = ClientEvaluation(
            client_id=evaluation_input.client_id,
            analyst_username=analyst_username,
            monthly_salary=evaluation_input.monthly_salary,
            additional_income=evaluation_input.additional_income,
            fixed_expenses=evaluation_input.fixed_expenses,
            employment_type=evaluation_input.employment_type,
            employment_tenure_months=evaluation_input.employment_tenure_months,
            has_guarantor="Sí" if evaluation_input.has_guarantor else "No",
            guarantor_name=evaluation_input.guarantor_name,
            guarantor_income=evaluation_input.guarantor_income,
            requested_amount=evaluation_input.requested_amount,
            requested_term_months=evaluation_input.requested_term_months,
            risk_level=result.risk_level,
            recommended_amount=result.recommended_amount,
        )
        self.session.add(evaluation)
        self.session.commit()
