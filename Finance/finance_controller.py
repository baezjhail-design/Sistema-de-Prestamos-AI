from database.database import SessionLocal
from Finance.finance_service import FinanceService


class FinanceController:
    def __init__(self):
        self.session = SessionLocal()
        self.service = FinanceService(self.session)

    def get_cash_flow(self, days=30):
        return self.service.get_cash_flow(days)

    def get_income_by_period(self):
        return self.service.get_income_by_period()

    def get_budget_metrics(self):
        return self.service.get_budget_metrics()

    def get_initial_amount_by_period(self):
        return self.service.get_initial_amount_by_period()

    def get_loans_by_client(self):
        return self.service.get_loans_by_client()

    def get_loan_distribution(self):
        return self.service.get_loan_distribution()

    def get_trend_calendar(self, days=30):
        return self.service.get_trend_calendar(days)
