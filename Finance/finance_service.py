import calendar
from collections import defaultdict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Loan, Payment, Client


class FinanceService:
    def __init__(self, session: Session):
        self.session = session

    def _to_float(self, value):
        if value is None:
            return 0.0
        try:
            return float(value)
        except Exception:
            return 0.0

    def get_cash_flow(self, days=30):
        today = datetime.today().date()
        start = today - timedelta(days=days - 1)
        daily = defaultdict(float)
        for payment in self.session.query(Payment).filter(Payment.payment_date >= start).all():
            date_key = payment.payment_date.date()
            daily[date_key] += self._to_float(payment.amount)
        return [(start + timedelta(days=i), daily[start + timedelta(days=i)]) for i in range(days)]

    def get_income_by_period(self):
        payments = self.session.query(Payment).all()
        weekly = defaultdict(float)
        monthly = defaultdict(float)
        daily = defaultdict(float)
        for payment in payments:
            date = payment.payment_date.date()
            daily[date] += self._to_float(payment.amount)
            weekly_key = date - timedelta(days=date.weekday())
            weekly[weekly_key] += self._to_float(payment.amount)
            monthly[date.replace(day=1)] += self._to_float(payment.amount)
        return {
            "daily": sorted(daily.items()),
            "weekly": sorted(weekly.items()),
            "monthly": sorted(monthly.items()),
        }

    def get_initial_amount_by_period(self):
        loans = self.session.query(Loan).all()
        weekly = defaultdict(float)
        monthly = defaultdict(float)
        daily = defaultdict(float)
        for loan in loans:
            date = loan.start_date.date()
            daily[date] += self._to_float(loan.amount)
            weekly_key = date - timedelta(days=date.weekday())
            weekly[weekly_key] += self._to_float(loan.amount)
            monthly[date.replace(day=1)] += self._to_float(loan.amount)
        return {
            "daily": sorted(daily.items()),
            "weekly": sorted(weekly.items()),
            "monthly": sorted(monthly.items()),
        }

    def get_budget_metrics(self):
        payments = self.session.query(Payment).all()
        total_income = sum(self._to_float(payment.amount) for payment in payments)
        loans = self.session.query(Loan).all()
        total_loan = sum(self._to_float(loan.amount) for loan in loans)
        total_clients = self.session.query(Client).count()
        outstanding = max(total_loan - total_income, 0.0)
        return {
            "total_income": total_income,
            "total_loaned": total_loan,
            "outstanding": outstanding,
            "clients": total_clients,
            "avg_loan_per_client": total_loan / total_clients if total_clients else 0.0,
        }

    def get_loans_by_client(self):
        loans = self.session.query(Loan).join(Client).all()
        mapping = defaultdict(float)
        for loan in loans:
            client_name = f"{loan.client.first_name} {loan.client.last_name}"
            mapping[client_name] += self._to_float(loan.amount)
        return sorted(mapping.items(), key=lambda item: item[1], reverse=True)

    def get_loan_distribution(self):
        loans = self.session.query(Loan).all()
        distribution = defaultdict(float)
        for loan in loans:
            status = loan.status or "Desconocido"
            distribution[status] += self._to_float(loan.amount)
        return distribution

    def get_trend_calendar(self, days=30):
        today = datetime.today().date()
        start = today - timedelta(days=days - 1)
        calendar_values = defaultdict(float)
        for payment in self.session.query(Payment).filter(Payment.payment_date >= start).all():
            calendar_values[payment.payment_date.date()] += self._to_float(payment.amount)
        trend = []
        for i in range(days):
            date = start + timedelta(days=i)
            trend.append({"date": date, "amount": calendar_values[date]})
        return trend
