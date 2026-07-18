import customtkinter as ctk
from datetime import datetime
from decimal import Decimal, InvalidOperation
from tkinter import messagebox

from components.navbar import Navbar
from database.database import SessionLocal
from Clientes.client_controller import ClientController
from Clientes.client_model import ClienteData


class ClientesView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback, current_user):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.session = SessionLocal()
        self.controller = ClientController(self.session)
        self.selected_client_id = None
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Clientes",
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
            text="Gestión de clientes",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        description = ctk.CTkLabel(
            content,
            text="Administre clientes, datos de contacto y revise su historial de préstamos.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 16))

        self._build_client_form(content)
        self._build_client_list(content)
        self._refresh_client_list()

    def _build_client_form(self, parent):
        form_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        form_frame.grid(row=2, column=0, sticky="nsew", padx=(16, 8), pady=8)
        form_frame.grid_columnconfigure(1, weight=1)

        labels = [
            ("Nombre:", "first_name_entry"),
            ("Apellido:", "last_name_entry"),
            ("Cédula / RNC:", "identity_document_entry"),
            ("Fecha de nacimiento:", "birth_date_entry"),
            ("Teléfono:", "phone_entry"),
            ("Email:", "email_entry"),
            ("Dirección:", "address_entry"),
            ("Empresa:", "company_entry"),
            ("Ocupación:", "occupation_entry"),
            ("Salario mensual:", "monthly_income_entry"),
        ]

        for index, (text, name) in enumerate(labels):
            ctk.CTkLabel(form_frame, text=text, anchor="w").grid(
                row=index, column=0, padx=12, pady=6, sticky="w"
            )
            entry = ctk.CTkEntry(form_frame, placeholder_text=text)
            entry.grid(row=index, column=1, padx=12, pady=6, sticky="ew")
            setattr(self, name, entry)

        button_frame = ctk.CTkFrame(form_frame, fg_color="#f8fafc", corner_radius=12)
        button_frame.grid(row=len(labels), column=0, columnspan=2, padx=12, pady=(12, 16), sticky="ew")
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        create_button = ctk.CTkButton(
            button_frame,
            text="Crear cliente",
            command=self._on_create_client,
        )
        create_button.grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        update_button = ctk.CTkButton(
            button_frame,
            text="Actualizar cliente",
            command=self._on_update_client,
        )
        update_button.grid(row=0, column=1, padx=8, pady=8, sticky="ew")

        delete_button = ctk.CTkButton(
            button_frame,
            text="Eliminar cliente",
            command=self._on_delete_client,
            fg_color="#e11d48",
        )
        delete_button.grid(row=0, column=2, padx=8, pady=8, sticky="ew")

    def _build_client_list(self, parent):
        list_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        list_frame.grid(row=2, column=1, sticky="nsew", padx=(8, 16), pady=8)
        list_frame.grid_rowconfigure(4, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_frame,
            text="Buscar clientes",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        search_frame = ctk.CTkFrame(list_frame, fg_color="#f8fafc", corner_radius=12)
        search_frame.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))
        search_frame.grid_columnconfigure(0, weight=1)
        search_frame.grid_columnconfigure(1, weight=0)

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Nombre, documento, email o teléfono")
        self.search_entry.grid(row=0, column=0, padx=12, pady=12, sticky="ew")

        search_button = ctk.CTkButton(
            search_frame,
            text="Buscar",
            command=self._on_search_clients,
            width=120,
        )
        search_button.grid(row=0, column=1, padx=12, pady=12)

        identifier_frame = ctk.CTkFrame(list_frame, fg_color="#ffffff")
        identifier_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))
        identifier_frame.grid_columnconfigure(0, weight=1)
        identifier_frame.grid_columnconfigure(1, weight=0)

        self.client_identification_entry = ctk.CTkEntry(
            identifier_frame,
            placeholder_text="ID, cédula/RNC o email para cargar cliente",
        )
        self.client_identification_entry.grid(row=0, column=0, padx=12, pady=12, sticky="ew")

        load_button = ctk.CTkButton(
            identifier_frame,
            text="Cargar cliente",
            command=self._on_load_client,
            width=140,
        )
        load_button.grid(row=0, column=1, padx=12, pady=12)

        self.clients_list = ctk.CTkTextbox(list_frame, width=1, height=200)
        self.clients_list.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 8))
        self.clients_list.configure(state="disabled")

        details_frame = ctk.CTkFrame(list_frame, fg_color="#f8fafc", corner_radius=12)
        details_frame.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 8))
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            details_frame,
            text="Historial de préstamos del cliente",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(12, 8))

        self.loan_history = ctk.CTkTextbox(details_frame, width=1, height=140)
        self.loan_history.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.loan_history.configure(state="disabled")

        self._client_info_label = ctk.CTkLabel(
            details_frame,
            text="Seleccione un cliente para ver detalles.",
            anchor="w",
            wraplength=520,
        )
        self._client_info_label.grid(row=2, column=0, sticky="w", padx=16, pady=(0, 16))

    def _parse_date(self, date_text: str):
        if not date_text:
            return None
        try:
            return datetime.strptime(date_text.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError("La fecha debe tener el formato YYYY-MM-DD.")

    def _gather_client_data(self) -> ClienteData:
        return ClienteData(
            first_name=self.first_name_entry.get().strip(),
            last_name=self.last_name_entry.get().strip(),
            identity_document=self.identity_document_entry.get().strip(),
            birth_date=self._parse_date(self.birth_date_entry.get().strip()),
            phone=self.phone_entry.get().strip() or None,
            email=self.email_entry.get().strip() or None,
            address=self.address_entry.get().strip() or None,
            company=self.company_entry.get().strip() or None,
            occupation=self.occupation_entry.get().strip() or None,
            monthly_income=self._parse_monthly_income(self.monthly_income_entry.get().strip()),
            credit_score=0,
        )

    def _parse_monthly_income(self, text: str):
        if not text:
            return None
        normalized = text.replace(",", ".").strip()
        if not normalized:
            return None
        try:
            return Decimal(normalized)
        except InvalidOperation:
            raise ValueError("El salario mensual debe ser un número válido.")

    def _populate_form(self, client_data: dict):
        self.selected_client_id = client_data["id"]
        self.first_name_entry.delete(0, "end")
        self.first_name_entry.insert(0, client_data["first_name"])
        self.last_name_entry.delete(0, "end")
        self.last_name_entry.insert(0, client_data["last_name"])
        self.identity_document_entry.delete(0, "end")
        self.identity_document_entry.insert(0, client_data["identity_document"])
        self.birth_date_entry.delete(0, "end")
        self.birth_date_entry.insert(0, client_data.get("birth_date") or "")
        self.phone_entry.delete(0, "end")
        self.phone_entry.insert(0, client_data.get("phone") or "")
        self.email_entry.delete(0, "end")
        self.email_entry.insert(0, client_data.get("email") or "")
        self.address_entry.delete(0, "end")
        self.address_entry.insert(0, client_data.get("address") or "")
        self.company_entry.delete(0, "end")
        self.company_entry.insert(0, client_data.get("company") or "")
        self.occupation_entry.delete(0, "end")
        self.occupation_entry.insert(0, client_data.get("occupation") or "")
        self.monthly_income_entry.delete(0, "end")
        self.monthly_income_entry.insert(0, f"{client_data.get('monthly_income'):.2f}" if client_data.get("monthly_income") is not None else "")

        self._client_info_label.configure(
            text=(
                f"ID: {client_data['id']} - Score: {client_data['credit_score']} - "
                f"Estado: {client_data['status']}"
            )
        )
        self._refresh_loan_history(client_data["id"])

    def _refresh_client_list(self, query: str = ""):
        if query:
            clients = self.controller.search_clients(query)
        else:
            clients = self.controller.list_clients()

        self.clients_list.configure(state="normal")
        self.clients_list.delete("0.0", "end")
        if not clients:
            self.clients_list.insert("0.0", "No se encontraron clientes.")
        else:
            for client in clients:
                self.clients_list.insert(
                    "end",
                    (
                        f"{client['id']} | {client['first_name']} {client['last_name']} | "
                        f"{client['identity_document']} | Score: {client['credit_score']} | "
                        f"{client['status']}\n"
                    ),
                )
        self.clients_list.configure(state="disabled")

    def _refresh_loan_history(self, client_id: int):
        loans = self.controller.get_client_loans(client_id)
        self.loan_history.configure(state="normal")
        self.loan_history.delete("0.0", "end")
        if not loans:
            self.loan_history.insert("0.0", "El cliente no tiene préstamos registrados.")
        else:
            for loan in loans:
                self.loan_history.insert(
                    "end",
                    f"{loan['loan_number']} - {loan['status']} - {loan['amount']:.2f}\n",
                )
        self.loan_history.configure(state="disabled")

    def _on_search_clients(self):
        query = self.search_entry.get().strip()
        self._refresh_client_list(query)

    def _on_load_client(self):
        identifier = self.client_identification_entry.get().strip()
        if not identifier:
            messagebox.showwarning("Cargar cliente", "Ingrese el ID, cédula/RNC o email del cliente.")
            return
        try:
            client_data = self.controller.get_client_by_identifier(identifier)
            self._populate_form(client_data)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _clear_form(self):
        self.selected_client_id = None
        for field in [
            self.first_name_entry,
            self.last_name_entry,
            self.identity_document_entry,
            self.birth_date_entry,
            self.phone_entry,
            self.email_entry,
            self.address_entry,
            self.company_entry,
            self.occupation_entry,
            self.monthly_income_entry,
        ]:
            field.delete(0, "end")
        self._client_info_label.configure(text="Seleccione un cliente para ver detalles.")
        self.loan_history.configure(state="normal")
        self.loan_history.delete("0.0", "end")
        self.loan_history.configure(state="disabled")

    def _on_create_client(self):
        try:
            client_data = self._gather_client_data()
            client = self.controller.create_client(self.current_user, client_data)
            messagebox.showinfo("Cliente creado", f"Cliente {client.first_name} {client.last_name} creado correctamente.")
            self._clear_form()
            self._refresh_client_list()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _on_update_client(self):
        if not self.selected_client_id:
            messagebox.showwarning("Actualizar cliente", "Seleccione un cliente antes de actualizar.")
            return
        try:
            client_data = self._gather_client_data()
            client = self.controller.update_client(self.current_user, self.selected_client_id, client_data)
            messagebox.showinfo("Cliente actualizado", f"Cliente {client.first_name} {client.last_name} actualizado correctamente.")
            self._refresh_client_list()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def _on_delete_client(self):
        if not self.selected_client_id:
            messagebox.showwarning("Eliminar cliente", "Seleccione un cliente antes de eliminar.")
            return
        try:
            self.controller.delete_client(self.current_user, self.selected_client_id)
            messagebox.showinfo("Cliente eliminado", "Cliente eliminado correctamente.")
            self._clear_form()
            self._refresh_client_list()
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
