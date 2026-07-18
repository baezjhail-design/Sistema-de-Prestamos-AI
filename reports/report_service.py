import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from sqlalchemy.orm import Session
from database.models import Payment, Loan, Client


class ReportService:
    def __init__(self, session: Session):
        self.session = session

    def _to_float(self, value):
        if value is None:
            return 0.0
        try:
            return float(value)
        except Exception:
            return 0.0

    def get_payments(self):
        payments = (
            self.session.query(Payment)
            .join(Loan)
            .join(Client, Loan.client_id == Client.id)
            .order_by(Payment.payment_date.desc())
            .all()
        )
        result = []
        for payment in payments:
            result.append({
                "fecha": payment.payment_date.strftime("%Y-%m-%d"),
                "prestamo": payment.loan.loan_number,
                "cliente": f"{payment.loan.client.first_name} {payment.loan.client.last_name}",
                "monto": self._to_float(payment.amount),
                "metodo": payment.method or "Desconocido",
            })
        return result

    def get_finance_summary(self):
        loans = self.session.query(Loan).all()
        total_loans = sum(self._to_float(loan.amount) for loan in loans)
        total_income = sum(
            self._to_float(payment.amount) for payment in self.session.query(Payment).all()
        )
        total_clients = self.session.query(Client).count()
        total_loans_count = len(loans)
        total_expenses = self._get_expenses_total()
        outstanding = max(total_loans - total_income, 0.0)
        net_result = total_income - total_expenses
        return {
            "total_loans": total_loans,
            "total_income": total_income,
            "total_expenses": total_expenses,
            "net_result": net_result,
            "outstanding": outstanding,
            "total_clients": total_clients,
            "loan_count": total_loans_count,
        }

    def _get_expenses_total(self):
        # Actualmente no hay modelo de gastos en el sistema, por lo que se devuelve 0.0.
        return 0.0

    def get_wallets(self):
        clients = self.session.query(Client).all()
        wallets = []
        for client in clients:
            total_loan = sum(
                self._to_float(loan.amount)
                for loan in self.session.query(Loan).filter_by(client_id=client.id).all()
            )
            wallets.append({
                "cliente": f"{client.first_name} {client.last_name}",
                "documento": client.identity_document,
                "monto_total": total_loan,
                "estado": client.status,
            })
        wallets.sort(key=lambda item: item["monto_total"], reverse=True)
        return wallets[:10]

    def get_matrix_payments(self):
        loans = self.session.query(Loan).all()
        matrix = []
        for loan in loans:
            payments = [self._to_float(payment.amount) for payment in loan.payments]
            matrix.append({
                "prestamo": loan.loan_number,
                "cliente": f"{loan.client.first_name} {loan.client.last_name}",
                "pagos": payments,
                "total": sum(payments),
            })
        return matrix

    def export_to_excel(self, file_path: str):
        workbook = Workbook()
        payments_sheet = workbook.active
        payments_sheet.title = "Pagos"
        payments = self.get_payments()
        headers = ["Fecha", "Préstamo", "Cliente", "Monto", "Método"]
        payments_sheet.append(headers)
        for row in payments:
            payments_sheet.append([row["fecha"], row["prestamo"], row["cliente"], row["monto"], row["metodo"]])

        finance_sheet = workbook.create_sheet(title="Finanzas")
        summary = self.get_finance_summary()
        for key, value in summary.items():
            finance_sheet.append([key.replace("_", " ").title(), value])

        expenses_sheet = workbook.create_sheet(title="Gastos")
        expenses = {"Gastos totales": summary["total_expenses"], "Resultado neto": summary["net_result"]}
        expenses_sheet.append(["Concepto", "Valor"])
        for key, value in expenses.items():
            expenses_sheet.append([key, value])

        wallet_sheet = workbook.create_sheet(title="Carteras")
        wallets = self.get_wallets()
        wallet_sheet.append(["Cliente", "Documento", "Monto Total", "Estado"])
        for wallet in wallets:
            wallet_sheet.append([wallet["cliente"], wallet["documento"], wallet["monto_total"], wallet["estado"]])

        matrix_sheet = workbook.create_sheet(title="Matriz de Pagos")
        matrix_sheet.append(["Préstamo", "Cliente", "Total Pagado"])
        for row in self.get_matrix_payments():
            matrix_sheet.append([row["prestamo"], row["cliente"], row["total"]])

        for sheet in workbook.worksheets:
            for column_cells in sheet.columns:
                length = max(len(str(cell.value or "")) for cell in column_cells)
                sheet.column_dimensions[get_column_letter(column_cells[0].column)].width = min(30, length + 2)

        workbook.save(file_path)
        return file_path

    def export_to_pdf(self, file_path: str):
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        styles = getSampleStyleSheet()
        elements = []
        summary = self.get_finance_summary()
        elements.append(Paragraph("Informe de finanzas", styles["Heading1"]))
        elements.append(Spacer(1, 12))

        summary_data = [["Concepto", "Valor"]]
        for key, value in summary.items():
            summary_data.append([key.replace("_", " ").title(), f"{value:.2f}"])
        elements.append(Table(summary_data, hAlign="LEFT"))
        elements.append(Spacer(1, 16))

        elements.append(Paragraph("Pagos recientes", styles["Heading2"]))
        payments = self.get_payments()[:10]
        payments_data = [["Fecha", "Préstamo", "Cliente", "Monto", "Método"]]
        for payment in payments:
            payments_data.append([payment["fecha"], payment["prestamo"], payment["cliente"], f"{payment['monto']:.2f}", payment["metodo"]])
        elements.append(Table(payments_data, hAlign="LEFT"))
        elements.append(Spacer(1, 16))

        elements.append(Paragraph("Carteras principales", styles["Heading2"]))
        wallets = self.get_wallets()[:10]
        wallet_data = [["Cliente", "Documento", "Monto Total", "Estado"]]
        for wallet in wallets:
            wallet_data.append([wallet["cliente"], wallet["documento"], f"{wallet["monto_total"]:.2f}", wallet["estado"]])
        elements.append(Table(wallet_data, hAlign="LEFT"))
        elements.append(Spacer(1, 16))

        expenses = self.get_finance_summary()
        elements.append(Paragraph("Resumen de gastos e ingresos", styles["Heading2"]))
        expenses_data = [
            ["Concepto", "Valor"],
            ["Ingresos totales", f"{expenses['total_income']:.2f}"],
            ["Gastos totales", f"{expenses['total_expenses']:.2f}"],
            ["Resultado neto", f"{expenses['net_result']:.2f}"],
        ]
        elements.append(Table(expenses_data, hAlign="LEFT"))

        doc.build(elements)
        return file_path
