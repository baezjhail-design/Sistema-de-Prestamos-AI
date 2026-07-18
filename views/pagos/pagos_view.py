import os
from datetime import datetime
import customtkinter as ctk
from tkinter import filedialog, messagebox
from components.navbar import Navbar
from database.database import SessionLocal
from database.models import Loan
from Payment.payment_controller import PaymentController


class PagosView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback, current_user):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.session = SessionLocal()
        self.payment_controller = PaymentController()
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Pagos",
            actions=[
                {"text": "Volver", "command": self.on_back},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, sticky="ew")

        content = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f2f7")
        content.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure(2, weight=1)

        header = ctk.CTkLabel(
            content,
            text="Control de pagos",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        description = ctk.CTkLabel(
            content,
            text="Registre pagos, revise vencimientos y genere recibos de abonos.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 16))

        self._build_payment_form(content)
        self._build_recent_activity(content)

    def _build_payment_form(self, parent):
        form_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        form_frame.grid(row=2, column=0, sticky="nsew", padx=(16, 8), pady=8)
        form_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form_frame, text="Préstamo:", anchor="w").grid(row=0, column=0, padx=12, pady=8, sticky="w")
        self.loan_entry = ctk.CTkEntry(form_frame, placeholder_text="ID de préstamo o número")
        self.loan_entry.grid(row=0, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Monto:", anchor="w").grid(row=1, column=0, padx=12, pady=8, sticky="w")
        self.amount_entry = ctk.CTkEntry(form_frame, placeholder_text="0.00")
        self.amount_entry.grid(row=1, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Fecha de pago:", anchor="w").grid(row=2, column=0, padx=12, pady=8, sticky="w")
        self.date_entry = ctk.CTkEntry(form_frame, placeholder_text="YYYY-MM-DD")
        self.date_entry.grid(row=2, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Método:", anchor="w").grid(row=3, column=0, padx=12, pady=8, sticky="w")
        self.method_entry = ctk.CTkEntry(form_frame, placeholder_text="Efectivo, Transferencia, Tarjeta")
        self.method_entry.grid(row=3, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Notas:", anchor="nw").grid(row=4, column=0, padx=12, pady=8, sticky="nw")
        self.notes_entry = ctk.CTkTextbox(form_frame, width=1, height=100)
        self.notes_entry.grid(row=4, column=1, padx=12, pady=8, sticky="ew")

        submit_button = ctk.CTkButton(
            form_frame,
            text="Registrar pago",
            command=self._on_register_payment,
        )
        submit_button.grid(row=5, column=0, columnspan=2, padx=12, pady=(0, 16), sticky="ew")

    def _build_recent_activity(self, parent):
        activity_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        activity_frame.grid(row=2, column=1, sticky="nsew", padx=(8, 16), pady=8)
        activity_frame.grid_rowconfigure(1, weight=1)
        activity_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            activity_frame,
            text="Pagos recientes",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.payments_list = ctk.CTkTextbox(activity_frame, width=1, height=280)
        self.payments_list.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.payments_list.configure(state="disabled")

        receipt_button = ctk.CTkButton(
            activity_frame,
            text="Generar recibo",
            command=self._on_generate_receipt,
            width=180,
        )
        receipt_button.grid(row=2, column=0, sticky="e", padx=16, pady=(0, 16))

        self._refresh_recent_payments()

    def _refresh_recent_payments(self):
        payments = self.payment_controller.get_recent_payments()
        self.payments_list.configure(state="normal")
        self.payments_list.delete("0.0", "end")
        if not payments:
            self.payments_list.insert("0.0", "No hay pagos registrados.")
        else:
            for payment in payments:
                self.payments_list.insert(
                    "end",
                    f"{payment['id']} - {payment['fecha']} - {payment['prestamo']} - {payment['cliente']} - {payment['monto']:.2f} ({payment['metodo']})\n",
                )
        self.payments_list.configure(state="disabled")

    def _parse_date(self, date_text: str):
        if not date_text:
            return datetime.utcnow()
        try:
            return datetime.strptime(date_text.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("La fecha debe tener el formato YYYY-MM-DD.")

    def _parse_loan_id(self, loan_text: str):
        if not loan_text:
            raise ValueError("Ingrese el ID o número de préstamo.")
        try:
            return int(loan_text)
        except ValueError:
            loan = self.session.query(Loan).filter_by(loan_number=loan_text.strip()).first()
            if not loan:
                raise ValueError("Préstamo no encontrado por ID o número.")
            return loan.id

    def _on_register_payment(self):
        loan_text = self.loan_entry.get().strip()
        amount_text = self.amount_entry.get().strip()
        date_text = self.date_entry.get().strip()
        method = self.method_entry.get().strip() or "Efectivo"
        notes = self.notes_entry.get("0.0", "end").strip()

        try:
            loan_id = self._parse_loan_id(loan_text)
            amount = amount_text.replace(",", ".")
            payment_date = self._parse_date(date_text)
            payment = self.payment_controller.register_payment(
                self.current_user,
                loan_id,
                amount,
                payment_date,
                method,
                notes,
            )
            messagebox.showinfo("Pago registrado", f"Pago registrado correctamente: {payment.id}")
            self._refresh_recent_payments()
            self.loan_entry.delete(0, "end")
            self.amount_entry.delete(0, "end")
            self.date_entry.delete(0, "end")
            self.method_entry.delete(0, "end")
            self.notes_entry.delete("0.0", "end")
        except Exception as exc:
            messagebox.showerror("Error al registrar pago", str(exc))

    def _on_generate_receipt(self):
        selected_text = self.payments_list.get("0.0", "end").strip()
        if not selected_text or selected_text == "No hay pagos registrados.":
            messagebox.showwarning("Seleccionar pago", "No hay pagos disponibles para generar recibo.")
            return

        last_line = selected_text.strip().splitlines()[-1]
        if not last_line:
            messagebox.showwarning("Seleccionar pago", "Seleccione un pago válido de la lista.")
            return

        try:
            payment_id_text = last_line.split(" - ")[0].strip()
            payment_id = int(payment_id_text)
            save_folder = filedialog.askdirectory(title="Guardar recibo")
            if not save_folder:
                return
            file_path = self.payment_controller.generate_payment_receipt(payment_id, save_folder)
            messagebox.showinfo("Recibo generado", f"Recibo generado en:\n{file_path}")
        except Exception as exc:
            messagebox.showerror("Error al generar recibo", str(exc))
