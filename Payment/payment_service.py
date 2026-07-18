import os
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from Users.audit_service import AuditService
from database.models import AuditLog, Client, Loan, Payment


class PaymentService:
    LATE_FEE_RATE_PER_DAY = Decimal("0.02")

    def __init__(self, session: Session):
        self.session = session
        self.audit_service = AuditService(session)

    def _to_decimal(self, value) -> Decimal:
        if value is None:
            return Decimal("0.00")
        if isinstance(value, Decimal):
            return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def calculate_late_fee(self, loan: Loan, payment_date: datetime, amount: Decimal) -> Decimal:
        if not loan.end_date or payment_date.date() <= loan.end_date.date():
            return Decimal("0.00")

        days_late = max((payment_date.date() - loan.end_date.date()).days, 0)
        if days_late <= 0:
            return Decimal("0.00")

        late_fee = amount * self.LATE_FEE_RATE_PER_DAY * Decimal(days_late)
        return late_fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def get_loan_outstanding(self, loan_id: int) -> Decimal:
        loan = self.session.query(Loan).filter_by(id=loan_id).first()
        if not loan:
            raise ValueError(f"Préstamo con id {loan_id} no encontrado.")

        paid = sum(
            (self._to_decimal(payment.amount) for payment in loan.payments),
            Decimal("0.00"),
        )
        outstanding = self._to_decimal(loan.amount) - paid
        return outstanding.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def list_loans(self):
        loans = self.session.query(Loan).join(Client).all()
        result = []
        for loan in loans:
            result.append({
                "id": loan.id,
                "loan_number": loan.loan_number,
                "client_name": f"{loan.client.first_name} {loan.client.last_name}",
                "status": loan.status,
                "outstanding": float(self.get_loan_outstanding(loan.id)),
                "end_date": loan.end_date.strftime("%Y-%m-%d") if loan.end_date else "",
            })
        return result

    def get_recent_payments(self, limit: int = 10):
        payments = (
            self.session.query(Payment)
            .join(Loan)
            .join(Client, Loan.client_id == Client.id)
            .order_by(Payment.payment_date.desc())
            .limit(limit)
            .all()
        )
        result = []
        for payment in payments:
            result.append({
                "id": payment.id,
                "fecha": payment.payment_date.strftime("%Y-%m-%d"),
                "prestamo": payment.loan.loan_number,
                "cliente": f"{payment.loan.client.first_name} {payment.loan.client.last_name}",
                "monto": float(self._to_decimal(payment.amount)),
                "metodo": payment.method or "Desconocido",
                "notas": payment.notes or "",
            })
        return result

    def _get_registration_audit(self, payment_id: int):
        return (
            self.session.query(AuditLog)
            .filter_by(action="registrar_pago", entity="Pago", entity_id=str(payment_id))
            .order_by(AuditLog.timestamp.desc())
            .first()
        )

    def register_payment(
        self,
        actor_user,
        loan_id: int,
        amount,
        payment_date: datetime = None,
        method: str = None,
        notes: str = None,
    ) -> Payment:
        loan = self.session.query(Loan).filter_by(id=loan_id).first()
        if not loan:
            raise ValueError("Préstamo no encontrado.")

        if actor_user is None:
            raise PermissionError("Se requiere un usuario autenticado para registrar pagos.")

        amount_dec = self._to_decimal(amount)
        if amount_dec <= Decimal("0.00"):
            raise ValueError("El monto del pago debe ser mayor que cero.")

        outstanding = self.get_loan_outstanding(loan_id)
        if outstanding <= Decimal("0.00"):
            raise ValueError("El préstamo ya está completamente pagado.")

        if amount_dec > outstanding:
            raise ValueError("El monto de pago no puede exceder el saldo pendiente.")

        payment_date = payment_date or datetime.utcnow()
        late_fee = self.calculate_late_fee(loan, payment_date, amount_dec)
        note_text = notes.strip() if notes else ""
        if late_fee > Decimal("0.00"):
            late_note = f"Mora calculada: {late_fee:.2f}"
            note_text = f"{note_text}\n{late_note}" if note_text else late_note

        payment = Payment(
            loan=loan,
            amount=amount_dec,
            payment_date=payment_date,
            method=method or "Efectivo",
            notes=note_text,
        )

        outstanding = self.get_loan_outstanding(loan_id)
        remaining = outstanding - amount_dec
        try:
            with self.session.begin():
                self.session.add(payment)
                if remaining <= Decimal("0.00"):
                    loan.status = "Pagado"
                elif loan.end_date and payment_date.date() > loan.end_date.date():
                    loan.status = "En mora"
                else:
                    loan.status = "Activo"
                self.session.add(loan)
                self.audit_service.log_action(
                    actor_username=actor_user.username,
                    action="registrar_pago",
                    entity="Pago",
                    entity_id=str(payment.id),
                    details=(
                        f"Pago registrado para préstamo {loan.loan_number}. "
                        f"Monto: {amount_dec:.2f}. Mora: {late_fee:.2f}. "
                        f"Saldo restante: {remaining:.2f}."
                    ),
                    commit=False,
                )

            self.session.refresh(payment)
            return payment
        except SQLAlchemyError as error:
            self.session.rollback()
            raise ValueError("No se pudo registrar el pago. Por favor intente de nuevo.") from error

    def generate_payment_receipt(self, payment_id: int, destination_folder: str = None) -> str:
        payment = self.session.query(Payment).filter_by(id=payment_id).first()
        if not payment:
            raise ValueError("Pago no encontrado.")

        loan = payment.loan
        client = loan.client
        late_fee = self.calculate_late_fee(loan, payment.payment_date, self._to_decimal(payment.amount))
        remaining = self.get_loan_outstanding(loan.id)
        receipt_folder = Path(destination_folder or Path.cwd() / "receipts")
        receipt_folder.mkdir(parents=True, exist_ok=True)

        filename = f"recibo_pago_{payment.id}_{payment.payment_date.strftime('%Y%m%d')}.pdf"
        file_path = receipt_folder / filename

        audit = self._get_registration_audit(payment.id)
        registered_by = audit.actor_username if audit else "Desconocido"
        registered_at = audit.timestamp.strftime("%Y-%m-%d %H:%M") if audit else "N/A"

        document = SimpleDocTemplate(str(file_path), pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []

        elements.append(Paragraph("Recibo de pago", styles["Title"]))
        elements.append(Spacer(1, 12))
        elements.append(Paragraph(f"Fecha de emisión: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
        elements.append(Spacer(1, 12))

        payment_data = [
            ["Número de recibo", str(payment.id)],
            ["Préstamo", loan.loan_number],
            ["Cliente", f"{client.first_name} {client.last_name}"],
            ["Documento", client.identity_document],
            ["Fecha de pago", payment.payment_date.strftime("%Y-%m-%d")],
            ["Método", payment.method or "Efectivo"],
            ["Monto pagado", f"{payment.amount:.2f}"],
            ["Mora aplicada", f"{late_fee:.2f}"],
            ["Saldo restante", f"{remaining:.2f}"],
            ["Registrado por", registered_by],
            ["Registrado en", registered_at],
        ]
        if payment.notes:
            payment_data.append(["Notas", payment.notes])

        table = Table(payment_data, hAlign="LEFT")
        elements.append(table)
        elements.append(Spacer(1, 16))
        elements.append(Paragraph("Gracias por su pago.", styles["Normal"]))

        document.build(elements)
        return str(file_path)

    def get_payment_details(self, payment_id: int):
        payment = self.session.query(Payment).filter_by(id=payment_id).first()
        if not payment:
            raise ValueError("Pago no encontrado.")

        loan = payment.loan
        return {
            "id": payment.id,
            "loan_number": loan.loan_number,
            "client_name": f"{loan.client.first_name} {loan.client.last_name}",
            "amount": float(self._to_decimal(payment.amount)),
            "payment_date": payment.payment_date.strftime("%Y-%m-%d"),
            "method": payment.method or "Efectivo",
            "notes": payment.notes or "",
            "outstanding": float(self.get_loan_outstanding(loan.id)),
        }
