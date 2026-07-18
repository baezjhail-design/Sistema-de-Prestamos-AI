from database.database import SessionLocal
from Prestamos.loan_service import LoanService


class LoanController:
    def __init__(self):
        self.session = SessionLocal()
        self.service = LoanService(self.session)

    def list_loans(self):
        return self.service.list_loans()

    def create_loan(
        self,
        actor_user,
        client_id: int,
        loan_number: str,
        amount,
        interest_rate,
        term_months: int,
        frequency: str,
        amortization_method: str = "Frances",
        start_date=None,
        notes: str | None = None,
    ):
        return self.service.create_loan(
            actor_user,
            client_id,
            loan_number,
            amount,
            interest_rate,
            term_months,
            frequency,
            amortization_method,
            start_date,
            notes,
        )

    def update_loan_status(self, actor_user, loan_id: int, new_status: str):
        return self.service.update_loan_status(actor_user, loan_id, new_status)

    def get_loan(self, loan_id: int):
        return self.service.get_loan(loan_id)

    def get_loan_schedule(self, loan_id: int):
        return self.service.get_loan_schedule(loan_id)

    def get_client_loan_limit(self, client_id: int):
        return self.service.get_client_loan_limit(client_id)
