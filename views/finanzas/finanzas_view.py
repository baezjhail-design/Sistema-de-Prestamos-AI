import customtkinter as ctk
from tkinter import filedialog, messagebox
from sqlalchemy import or_
from components.navbar import Navbar
from database.database import SessionLocal
from database.models import Client, Loan, Payment
from Finance.finance_controller import FinanceController
from reports.report_service import ReportService


class FinanzasView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.session = SessionLocal()
        self.controller = FinanceController()
        self.report_service = ReportService(self.session)
        self._build_ui()
        self._update_search_results()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Finanzas",
            actions=[
                {"text": "Volver", "command": self.on_back},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, sticky="ew")

        content = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f2f7")
        content.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(3, weight=1)

        header = ctk.CTkLabel(
            content,
            text="Resumen financiero",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        description = ctk.CTkLabel(
            content,
            text="Consulta rápido los indicadores clave y busca por cliente, documento o número de préstamo.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 16))

        search_frame = ctk.CTkFrame(content, corner_radius=12, fg_color="#ffffff")
        search_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))
        search_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(search_frame, text="Buscar cliente o préstamo:", anchor="w").grid(
            row=0, column=0, padx=12, pady=12, sticky="w"
        )
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Nombre, documento o número de préstamo",
        )
        self.search_entry.grid(row=0, column=1, padx=12, pady=12, sticky="ew")
        self.search_entry.bind("<KeyRelease>", lambda event: self._update_search_results())

        results_frame = ctk.CTkFrame(content, corner_radius=12, fg_color="#ffffff")
        results_frame.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 16))
        results_frame.grid_columnconfigure(0, weight=1)
        results_frame.grid_rowconfigure(2, weight=1)

        self.metrics_text = ctk.CTkTextbox(results_frame, width=1, height=160)
        self.metrics_text.grid(row=0, column=0, sticky="nsew", padx=16, pady=(16, 8))
        self.metrics_text.configure(state="disabled")

        self.results_text = ctk.CTkTextbox(results_frame, width=1, height=260)
        self.results_text.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.results_text.configure(state="disabled")

    def _update_search_results(self):
        query = self.search_entry.get().strip()
        metrics = self.controller.get_budget_metrics()

        self.metrics_text.configure(state="normal")
        self.metrics_text.delete("0.0", "end")
        self.metrics_text.insert("0.0", f"Total ingresos: {metrics['total_income']:.2f}\n")
        self.metrics_text.insert("end", f"Total prestado: {metrics['total_loaned']:.2f}\n")
        self.metrics_text.insert("end", f"Clientes registrados: {metrics['clients']}\n")
        self.metrics_text.insert("end", f"Saldo pendiente: {metrics['outstanding']:.2f}\n")
        self.metrics_text.insert("end", f"Promedio por cliente: {metrics['avg_loan_per_client']:.2f}\n")
        self.metrics_text.configure(state="disabled")

        if query:
            loans = self.session.query(Loan).join(Client).filter(
                or_(
                    Loan.loan_number.ilike(f"%{query}%"),
                    Client.first_name.ilike(f"%{query}%"),
                    Client.last_name.ilike(f"%{query}%"),
                    Client.identity_document.ilike(f"%{query}%"),
                    Client.email.ilike(f"%{query}%"),
                )
            ).all()
            payments = self.session.query(Payment).join(Loan).join(Client).filter(
                or_(
                    Loan.loan_number.ilike(f"%{query}%"),
                    Client.first_name.ilike(f"%{query}%"),
                    Client.last_name.ilike(f"%{query}%"),
                    Client.identity_document.ilike(f"%{query}%"),
                    Client.email.ilike(f"%{query}%"),
                )
            ).order_by(Payment.payment_date.desc()).limit(8).all()
            clients = self.session.query(Client).filter(
                or_(
                    Client.first_name.ilike(f"%{query}%"),
                    Client.last_name.ilike(f"%{query}%"),
                    Client.identity_document.ilike(f"%{query}%"),
                    Client.email.ilike(f"%{query}%"),
                )
            ).order_by(Client.first_name, Client.last_name).limit(8).all()
        else:
            loans = self.session.query(Loan).join(Client).order_by(Loan.start_date.desc()).limit(8).all()
            payments = self.session.query(Payment).join(Loan).join(Client).order_by(Payment.payment_date.desc()).limit(8).all()
            clients = self.session.query(Client).order_by(Client.first_name, Client.last_name).limit(8).all()

        self.results_text.configure(state="normal")
        self.results_text.delete("0.0", "end")
        if not loans and not payments and not clients:
            self.results_text.insert("0.0", "No se encontraron resultados para la búsqueda.\n")
        else:
            if loans:
                self.results_text.insert("0.0", "Préstamos encontrados:\n")
                self.results_text.insert("end", "ID | Número | Cliente | Monto | Estado | Fecha inicio\n")
                self.results_text.insert("end", "-------------------------------------------------------------\n")
                for loan in loans:
                    self.results_text.insert(
                        "end",
                        f"{loan.id} | {loan.loan_number} | {loan.client.first_name} {loan.client.last_name} | {float(loan.amount):.2f} | {loan.status} | {loan.start_date.strftime('%Y-%m-%d')}\n",
                    )
                self.results_text.insert("end", "\n")

            if payments:
                self.results_text.insert("end", "Pagos recientes:\n")
                self.results_text.insert("end", "ID | Préstamo | Cliente | Fecha | Monto | Método\n")
                self.results_text.insert("end", "-------------------------------------------------------------\n")
                for payment in payments:
                    self.results_text.insert(
                        "end",
                        f"{payment.id} | {payment.loan.loan_number} | {payment.loan.client.first_name} {payment.loan.client.last_name} | {payment.payment_date.strftime('%Y-%m-%d')} | {float(payment.amount):.2f} | {payment.method or 'N/A'}\n",
                    )
                self.results_text.insert("end", "\n")

            if clients:
                self.results_text.insert("end", "Clientes relacionados:\n")
                self.results_text.insert("end", "ID | Cliente | Documento | Email\n")
                self.results_text.insert("end", "-------------------------------------------------------------\n")
                for client in clients:
                    self.results_text.insert(
                        "end",
                        f"{client.id} | {client.first_name} {client.last_name} | {client.identity_document} | {client.email or 'N/A'}\n",
                    )
        self.results_text.configure(state="disabled")

    def _on_export_excel(self):
        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Guardar reporte Excel",
        )
        if not save_path:
            return
        try:
            self.report_service.export_to_excel(save_path)
            messagebox.showinfo("Exportado", f"Reporte exportado a Excel en:\n{save_path}")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo exportar a Excel. {exc}")

    def _on_export_pdf(self):
        save_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="Guardar reporte PDF",
        )
        if not save_path:
            return
        try:
            self.report_service.export_to_pdf(save_path)
            messagebox.showinfo("Exportado", f"Reporte exportado a PDF en:\n{save_path}")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo exportar a PDF. {exc}")
