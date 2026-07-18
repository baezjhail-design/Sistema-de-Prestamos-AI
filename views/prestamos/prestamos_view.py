import customtkinter as ctk
from datetime import datetime
from decimal import Decimal, InvalidOperation
from tkinter import messagebox
from sqlalchemy import or_

from components.navbar import Navbar
from database.database import SessionLocal
from database.models import Client, Loan
from Prestamos.loan_controller import LoanController


class PrestamosView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback, current_user):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.session = SessionLocal()
        self.loan_controller = LoanController()
        self.selected_loan_id = None
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Préstamos",
            actions=[
                {"text": "Volver", "command": self.on_back},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, sticky="ew")

        content = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f2f7")
        content.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure(3, weight=1)

        header = ctk.CTkLabel(
            content,
            text="Gestión de préstamos",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        description = ctk.CTkLabel(
            content,
            text="Cree préstamos, revise límites y controle su estado con cálculos de amortización.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 16))

        self._build_loan_form(content)
        self._build_loan_list(content)
        self._refresh_loan_list()

    def _build_loan_form(self, parent):
        form_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        form_frame.grid(row=2, column=0, sticky="nsew", padx=(16, 8), pady=8)
        form_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form_frame, text="Cliente (ID, documento o email):", anchor="w").grid(
            row=0, column=0, padx=12, pady=8, sticky="w"
        )
        self.client_entry = ctk.CTkEntry(form_frame, placeholder_text="123 o ABC123456 o correo@dominio.com")
        self.client_entry.grid(row=0, column=1, padx=12, pady=8, sticky="ew")

        client_search_frame = ctk.CTkFrame(form_frame, fg_color="#f8fafc", corner_radius=12)
        client_search_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=12, pady=(0, 8))
        client_search_frame.grid_columnconfigure(0, weight=1)
        client_search_frame.grid_columnconfigure(1, weight=0)

        self.client_search_entry = ctk.CTkEntry(
            client_search_frame,
            placeholder_text="Buscar cliente por nombre, documento, email o ID",
        )
        self.client_search_entry.grid(row=0, column=0, padx=(12, 8), pady=8, sticky="ew")

        ctk.CTkButton(
            client_search_frame,
            text="Buscar cliente",
            command=self._search_clients,
            width=140,
        ).grid(row=0, column=1, padx=(0, 12), pady=8, sticky="e")

        self.client_search_results = ctk.CTkTextbox(form_frame, width=1, height=120)
        self.client_search_results.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=16, pady=(0, 8))
        self.client_search_results.configure(state="disabled")

        ctk.CTkLabel(form_frame, text="Número de préstamo:", anchor="w").grid(
            row=3, column=0, padx=12, pady=8, sticky="w"
        )
        self.loan_number_entry = ctk.CTkEntry(form_frame, placeholder_text="L-0001")
        self.loan_number_entry.grid(row=3, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Monto:", anchor="w").grid(
            row=4, column=0, padx=12, pady=8, sticky="w"
        )
        self.amount_entry = ctk.CTkEntry(form_frame, placeholder_text="0.00")
        self.amount_entry.grid(row=4, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Tasa de interés (%):", anchor="w").grid(
            row=5, column=0, padx=12, pady=8, sticky="w"
        )
        self.interest_entry = ctk.CTkEntry(form_frame, placeholder_text="12.5")
        self.interest_entry.grid(row=5, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Plazo (meses):", anchor="w").grid(
            row=6, column=0, padx=12, pady=8, sticky="w"
        )
        self.term_entry = ctk.CTkEntry(form_frame, placeholder_text="12")
        self.term_entry.grid(row=6, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Frecuencia de pago:", anchor="w").grid(
            row=7, column=0, padx=12, pady=8, sticky="w"
        )
        self.frequency_entry = ctk.CTkEntry(form_frame, placeholder_text="Mensual")
        self.frequency_entry.grid(row=7, column=1, padx=12, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Método de amortización:", anchor="w").grid(
            row=8, column=0, padx=12, pady=8, sticky="w"
        )
        self.method_option = ctk.CTkOptionMenu(
            form_frame,
            values=["Frances", "Aleman", "Simple"],
            dynamic_resizing=False,
        )
        self.method_option.set("Frances")
        self.method_option.grid(row=8, column=1, padx=12, pady=8, sticky="ew")

        button_frame = ctk.CTkFrame(form_frame, fg_color="#f8fafc", corner_radius=12)
        button_frame.grid(row=7, column=0, columnspan=2, padx=12, pady=(12, 16), sticky="ew")
        button_frame.grid_columnconfigure((0, 1), weight=1)

        create_button = ctk.CTkButton(
            button_frame,
            text="Crear préstamo",
            command=self._on_create_loan,
        )
        create_button.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        limit_button = ctk.CTkButton(
            button_frame,
            text="Ver límite",
            command=self._on_show_client_limit,
            fg_color="#7c3aed",
        )
        limit_button.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def _build_loan_list(self, parent):
        list_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        list_frame.grid(row=2, column=1, sticky="nsew", padx=(8, 16), pady=8)
        list_frame.grid_rowconfigure(2, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_frame,
            text="Préstamos registrados",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        search_frame = ctk.CTkFrame(list_frame, fg_color="#f8fafc", corner_radius=12)
        search_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))
        search_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(search_frame, text="Buscar:", anchor="w").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.loan_search_entry = ctk.CTkEntry(search_frame, placeholder_text="Cliente, documento o número de préstamo")
        self.loan_search_entry.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        self.loan_search_entry.bind("<KeyRelease>", lambda event: self._refresh_loan_list())

        self.loans_list = ctk.CTkTextbox(list_frame, width=1, height=180)
        self.loans_list.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))
        self.loans_list.configure(state="disabled")

        status_frame = ctk.CTkFrame(list_frame, fg_color="#f8fafc", corner_radius=12)
        status_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        status_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(status_frame, text="ID de préstamo:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.selected_loan_entry = ctk.CTkEntry(status_frame, placeholder_text="Seleccionar préstamo")
        self.selected_loan_entry.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        self.status_option = ctk.CTkOptionMenu(
            status_frame,
            values=[
                "Aprobado",
                "Activo",
                "Pagado",
                "En mora",
                "Cancelado",
            ],
            dynamic_resizing=False,
        )
        self.status_option.set("Aprobado")
        self.status_option.grid(row=1, column=0, columnspan=2, padx=8, pady=8, sticky="ew")

        update_button = ctk.CTkButton(
            status_frame,
            text="Actualizar estado",
            command=self._on_update_loan_status,
        )
        update_button.grid(row=2, column=0, columnspan=2, padx=8, pady=(0, 12), sticky="ew")

        schedule_label = ctk.CTkLabel(
            list_frame,
            text="Tabla de amortización",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        )
        schedule_label.grid(row=3, column=0, sticky="w", padx=16, pady=(8, 4))

        self.schedule_list = ctk.CTkTextbox(list_frame, width=1, height=200)
        self.schedule_list.grid(row=4, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.schedule_list.configure(state="disabled")

        refresh_button = ctk.CTkButton(
            list_frame,
            text="Ver detalle de préstamo",
            command=self._on_show_loan_schedule,
        )
        refresh_button.grid(row=5, column=0, padx=16, pady=(0, 16), sticky="ew")

    def _parse_client_id(self, client_text: str) -> int:
        if not client_text:
            raise ValueError("Ingrese el ID, documento o email del cliente.")
        try:
            return int(client_text)
        except ValueError:
            client = (
                self.session.query(Client)
                .filter(
                    or_(
                        Client.identity_document == client_text.strip(),
                        Client.email == client_text.strip(),
                    )
                )
                .first()
            )
            if not client:
                raise ValueError("Cliente no encontrado por ID, documento o email.")
            return client.id

    def _parse_int_field(self, text: str, field_name: str) -> int:
        normalized = text.strip()
        if not normalized:
            raise ValueError(f"Ingrese {field_name}.")
        try:
            return int(normalized)
        except ValueError:
            raise ValueError(f"{field_name} debe ser un número entero válido.")

    def _parse_decimal_field(self, text: str, field_name: str) -> Decimal:
        normalized = text.strip().replace(",", ".")
        if not normalized:
            raise ValueError(f"Ingrese {field_name}.")
        try:
            return Decimal(normalized)
        except InvalidOperation:
            raise ValueError(f"{field_name} debe ser un número válido.")

    def _search_clients(self):
        query = self.client_search_entry.get().strip()
        if not query:
            messagebox.showinfo("Buscar cliente", "Ingrese texto para buscar clientes registrados.")
            return

        clients = (
            self.session.query(Client)
            .filter(
                or_(
                    Client.first_name.ilike(f"%{query}%"),
                    Client.last_name.ilike(f"%{query}%"),
                    Client.identity_document.ilike(f"%{query}%"),
                    Client.email.ilike(f"%{query}%"),
                )
            )
            .order_by(Client.first_name, Client.last_name)
            .limit(20)
            .all()
        )

        self.client_search_results.configure(state="normal")
        self.client_search_results.delete("0.0", "end")
        if not clients:
            self.client_search_results.insert("0.0", "No se encontraron clientes con ese criterio.\n")
        else:
            self.client_search_results.insert("0.0", "ID | Nombre | Documento | Email\n")
            self.client_search_results.insert("end", "------------------------------------------------\n")
            for client in clients:
                self.client_search_results.insert(
                    "end",
                    f"{client.id} | {client.first_name} {client.last_name} | {client.identity_document} | {client.email or 'N/A'}\n",
                )
            self.client_search_results.insert(
                "end",
                "\nSeleccione un cliente y copie su ID a Cliente (ID, documento o email) para registrar el préstamo.",
            )
        self.client_search_results.configure(state="disabled")

    def _on_show_client_limit(self):
        client_text = self.client_entry.get().strip()
        try:
            client_id = self._parse_client_id(client_text)
            limit = self.loan_controller.get_client_loan_limit(client_id)
            messagebox.showinfo(
                "Límite de préstamo",
                f"Límite autorizado para este cliente: {limit:.2f}",
            )
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _on_create_loan(self):
        client_text = self.client_entry.get().strip()
        loan_number = self.loan_number_entry.get().strip()
        amount_text = self.amount_entry.get().strip().replace(",", ".")
        interest_text = self.interest_entry.get().strip().replace(",", ".")
        term_text = self.term_entry.get().strip()
        frequency = self.frequency_entry.get().strip() or "Mensual"
        amortization_method = self.method_option.get()

        try:
            client_id = self._parse_client_id(client_text)
            amount = self._parse_decimal_field(amount_text, "el monto")
            interest_rate = self._parse_decimal_field(interest_text, "la tasa de interés")
            term_months = self._parse_int_field(term_text, "el plazo (meses)")
            loan = self.loan_controller.create_loan(
                self.current_user,
                client_id,
                loan_number,
                amount,
                interest_rate,
                term_months,
                frequency,
                amortization_method,
                datetime.utcnow(),
            )
            messagebox.showinfo("Préstamo creado", f"Préstamo {loan.loan_number} creado correctamente.")
            self._refresh_loan_list()
            self._clear_loan_form()
        except Exception as exc:
            messagebox.showerror("Error al crear préstamo", str(exc))

    def _on_update_loan_status(self):
        loan_text = self.selected_loan_entry.get().strip()
        new_status = self.status_option.get()
        if not loan_text:
            messagebox.showerror("Error", "Ingrese el ID de préstamo para actualizar el estado.")
            return
        try:
            loan_id = int(loan_text)
            self.loan_controller.update_loan_status(self.current_user, loan_id, new_status)
            messagebox.showinfo("Estado actualizado", f"El estado del préstamo ha sido cambiado a {new_status}.")
            self._refresh_loan_list()
        except Exception as exc:
            messagebox.showerror("Error al actualizar estado", str(exc))

    def _on_show_loan_schedule(self):
        loan_text = self.selected_loan_entry.get().strip()
        if not loan_text:
            messagebox.showerror("Error", "Ingrese el ID de préstamo para ver la tabla de amortización.")
            return
        try:
            loan_id = int(loan_text)
            schedule = self.loan_controller.get_loan_schedule(loan_id)
            self.schedule_list.configure(state="normal")
            self.schedule_list.delete("0.0", "end")
            if not schedule:
                self.schedule_list.insert("0.0", "No hay datos de amortización disponibles.")
            else:
                for row in schedule:
                    self.schedule_list.insert(
                        "end",
                        f"{row['period']:>2}: Pago {row['payment']:.2f}, Interés {row['interest']:.2f}, Principal {row['principal']:.2f}, Saldo {row['balance']:.2f}\n",
                    )
            self.schedule_list.configure(state="disabled")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _clear_loan_form(self):
        self.client_entry.delete(0, "end")
        self.loan_number_entry.delete(0, "end")
        self.amount_entry.delete(0, "end")
        self.interest_entry.delete(0, "end")
        self.term_entry.delete(0, "end")
        self.frequency_entry.delete(0, "end")
        self.method_option.set("Frances")

    def _refresh_loan_list(self):
        query = self.loan_search_entry.get().strip()
        if query:
            loan_objects = (
                self.session.query(Loan)
                .join(Client)
                .filter(
                    or_(
                        Loan.loan_number.ilike(f"%{query}%"),
                        Client.first_name.ilike(f"%{query}%"),
                        Client.last_name.ilike(f"%{query}%"),
                        Client.identity_document.ilike(f"%{query}%"),
                    )
                )
                .order_by(Loan.start_date.desc())
                .all()
            )
            loans = [
                {
                    "id": loan.id,
                    "loan_number": loan.loan_number,
                    "client_name": f"{loan.client.first_name} {loan.client.last_name}",
                    "amount": float(loan.amount),
                    "status": loan.status,
                }
                for loan in loan_objects
            ]
        else:
            loans = self.loan_controller.list_loans()

        self.loans_list.configure(state="normal")
        self.loans_list.delete("0.0", "end")
        if not loans:
            self.loans_list.insert("0.0", "No hay préstamos registrados.")
        else:
            for loan in loans:
                self.loans_list.insert(
                    "end",
                    f"{loan['id']} - {loan['loan_number']} - {loan['client_name']} - {loan['amount']:.2f} - {loan['status']}\n",
                )
        self.loans_list.configure(state="disabled")
