from database.database import SessionLocal
from Payment.payment_service import PaymentService


class PaymentController:
    def __init__(self):
        self.session = SessionLocal()
        self.service = PaymentService(self.session)

    def list_loans(self):
        return self.service.list_loans()

    def get_recent_payments(self, limit: int = 10):
        return self.service.get_recent_payments(limit)

    def register_payment(self, actor_user, loan_id: int, amount, payment_date=None, method: str = None, notes: str = None):
        return self.service.register_payment(actor_user, loan_id, amount, payment_date, method, notes)

    def generate_payment_receipt(self, payment_id: int, destination_folder: str = None):
        return self.service.generate_payment_receipt(payment_id, destination_folder)

    def get_payment_details(self, payment_id: int):
        return self.service.get_payment_details(payment_id)
