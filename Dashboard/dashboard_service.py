from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import func, or_, and_, case
from sqlalchemy.orm import Session

from database.models import Client, Loan, Payment
from database.database import SessionLocal


class DashboardService:
    def __init__(self, session: Session | None = None):
        self.session = session or SessionLocal()

    def _safe_decimal(self, value: Any) -> Decimal:
        if value is None:
            return Decimal("0.00")
        return Decimal(str(value)).quantize(Decimal("0.01"))

    def _period_bounds(self, period: str, reference_date: datetime | None = None):
        today = reference_date or datetime.utcnow()
        if period == "today":
            start = today.replace(hour=0, minute=0, second=0, microsecond=0)
            end = today.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "week":
            start = (today - timedelta(days=today.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
            end = (start + timedelta(days=6)).replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "month":
            start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = (start.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
            end = end.replace(hour=23, minute=59, second=59, microsecond=999999)
        elif period == "custom":
            start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = today.replace(hour=23, minute=59, second=59, microsecond=999999)
        else:
            start = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            end = today.replace(hour=23, minute=59, second=59, microsecond=999999)
        return start, end

    def get_dashboard_data(self, period: str = "month") -> dict[str, Any]:
        start, end = self._period_bounds(period)
        current_month_start = start.replace(day=1)
        prev_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
        prev_month_end = current_month_start - timedelta(days=1)

        clients_total = self.session.query(func.count(Client.id)).scalar() or 0
        active_loans = self.session.query(func.count(Loan.id)).filter(Loan.status.in_(["Activo", "Aprobado"])).scalar() or 0
        overdue_loans = self.session.query(func.count(Loan.id)).filter(Loan.status == "En mora").scalar() or 0
        total_principal = self.session.query(func.coalesce(func.sum(Loan.amount), 0)).scalar() or 0
        total_recovered = self.session.query(func.coalesce(func.sum(Payment.amount), 0)).scalar() or 0

        current_month_payments = self.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter(
            Payment.payment_date >= current_month_start,
            Payment.payment_date <= end,
        ).scalar() or 0

        previous_month_payments = self.session.query(func.coalesce(func.sum(Payment.amount), 0)).filter(
            Payment.payment_date >= prev_month_start,
            Payment.payment_date <= prev_month_end,
        ).scalar() or 0

        delinquency_rate = Decimal("0.00")
        if total_principal:
            delinquency_rate = (Decimal(overdue_loans) / Decimal(active_loans or 1)) * Decimal("100")

        customers_previous_month = self.session.query(func.count(Client.id)).filter(Client.created_at < current_month_start).scalar() or 0
        customer_variation = Decimal("0.00")
        if customers_previous_month:
            customer_variation = ((Decimal(clients_total) - Decimal(customers_previous_month)) / Decimal(customers_previous_month)) * Decimal("100")

        due_today = self.session.query(Loan).filter(
            Loan.status.in_(["Activo", "Aprobado"]),
            Loan.end_date <= end,
        ).all()

        upcoming_payments = self.session.query(Loan).filter(
            Loan.status.in_(["Activo", "Aprobado"]),
            Loan.end_date.between(start, end + timedelta(days=3)),
        ).all()

        loan_status_breakdown = self.session.query(
            Loan.status,
            func.count(Loan.id),
        ).group_by(Loan.status).all()

        monthly_loans = self.session.query(
            func.strftime("%Y-%m", Loan.start_date).label("month"),
            func.count(Loan.id).label("count"),
            func.coalesce(func.sum(Loan.amount), 0).label("amount"),
        ).group_by("month").order_by("month").all()

        monthly_payments = self.session.query(
            func.strftime("%Y-%m", Payment.payment_date).label("month"),
            func.coalesce(func.sum(Payment.amount), 0).label("amount"),
        ).group_by("month").order_by("month").all()

        return {
            "period": period,
            "kpis": {
                "clients_registered": {"value": clients_total, "variation": float(customer_variation)},
                "active_loans": {"value": active_loans, "on_time": active_loans - overdue_loans, "overdue": overdue_loans},
                "pending_payments": {
                    "today": len([loan for loan in due_today if loan.end_date and loan.end_date.date() == datetime.utcnow().date()]),
                    "week": len([loan for loan in due_today if loan.end_date and loan.end_date.date() <= (datetime.utcnow() + timedelta(days=7)).date()]),
                    "overdue": overdue_loans,
                },
                "total_principal": float(total_principal),
                "total_recovered": float(total_recovered),
                "delinquency_rate": float(delinquency_rate),
                "monthly_interest_income": float(current_month_payments),
            },
            "charts": {
                "cash_flow": {
                    "labels": [row.month for row in monthly_payments[:6]],
                    "projected": [float(row.amount) for row in monthly_payments[:6]],
                    "real": [float(row.amount) for row in monthly_payments[:6]],
                },
                "loans_by_month": {
                    "labels": [row.month for row in monthly_loans[:6]],
                    "values": [row.count for row in monthly_loans[:6]],
                },
                "portfolio_status": {
                    "labels": [row.status for row in loan_status_breakdown],
                    "values": [row.count for row in loan_status_breakdown],
                },
            },
            "alerts": {
                "overdue_loans": [
                    {
                        "id": loan.id,
                        "loan_number": loan.loan_number,
                        "client": f"{loan.client.first_name} {loan.client.last_name}" if loan.client else "Sin cliente",
                        "due_date": loan.end_date.strftime("%Y-%m-%d") if loan.end_date else None,
                    }
                    for loan in due_today if loan.status == "En mora"
                ],
                "upcoming_payments": [
                    {
                        "id": loan.id,
                        "loan_number": loan.loan_number,
                        "client": f"{loan.client.first_name} {loan.client.last_name}" if loan.client else "Sin cliente",
                        "due_date": loan.end_date.strftime("%Y-%m-%d") if loan.end_date else None,
                    }
                    for loan in upcoming_payments if loan.status in ["Activo", "Aprobado"]
                ],
            },
        }
