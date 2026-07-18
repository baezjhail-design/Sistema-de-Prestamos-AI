import customtkinter as ctk
from decimal import Decimal, InvalidOperation
from datetime import datetime
from tkinter import messagebox

from sqlalchemy import or_

from components.navbar import Navbar
from database.database import SessionLocal
from database.models import Client
from Evaluacion.evaluation_service import EvaluationService
from Evaluacion.evaluation_model import EvaluationInput


class EvaluacionView(ctk.CTkFrame):
    EMPLOYMENT_TYPES = ["dependiente", "independiente", "desempleado", "otro"]

    def __init__(self, master, on_back, logout_callback, current_user):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.session = SessionLocal()
        self.service = EvaluationService(self.session)
        self.selected_client = None
        self._pending_job_id = None
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Evaluación de Clientes",
            actions=[
                {"text": "Volver", "command": self.on_back},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, sticky="ew")

        content = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f2f7")
        content.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure(0, weight=1)

        self._build_form_panel(content)
        self._build_result_panel(content)
        self._bind_input_events()

    def _build_form_panel(self, parent):
        form_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        form_frame.grid_columnconfigure(1, weight=1)
        form_frame.grid_rowconfigure(16, weight=1)

        title = ctk.CTkLabel(
            form_frame,
            text="Datos del cliente y solicitud",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=(20, 10))

        search_card = ctk.CTkFrame(form_frame, corner_radius=12, fg_color="#f8fafc")
        search_card.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 16))
        search_card.grid_columnconfigure(0, weight=1)
        search_card.grid_columnconfigure(1, weight=0)

        self.client_identifier_entry = ctk.CTkEntry(
            search_card,
            placeholder_text="ID, cédula/RNC o email",
        )
        self.client_identifier_entry.grid(row=0, column=0, sticky="ew", padx=16, pady=12)

        load_button = ctk.CTkButton(
            search_card,
            text="Cargar cliente",
            command=self._load_client,
            width=160,
        )
        load_button.grid(row=0, column=1, sticky="e", padx=16, pady=12)

        ctk.CTkLabel(search_card, text="Buscar cliente registrado:", anchor="w").grid(
            row=1, column=0, columnspan=2, padx=16, pady=(0, 8), sticky="w"
        )
        self.client_search_entry = ctk.CTkEntry(
            search_card,
            placeholder_text="Nombre, email o documento",
        )
        self.client_search_entry.grid(row=2, column=0, columnspan=2, padx=16, pady=(0, 8), sticky="ew")

        self.client_search_results = ctk.CTkScrollableFrame(
            search_card,
            corner_radius=12,
            fg_color="#ffffff",
            height=140,
        )
        self.client_search_results.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=16, pady=(0, 12))

        self.client_summary_label = ctk.CTkLabel(
            search_card,
            text="Cliente no seleccionado.",
            anchor="w",
            wraplength=360,
            text_color="#475569",
        )
        self.client_summary_label.grid(row=4, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 16))

        labels = [
            ("Salario mensual:", "monthly_salary_entry", "0.00"),
            ("Ingresos adicionales:", "additional_income_entry", "0.00"),
            ("Gastos fijos:", "fixed_expenses_entry", "0.00"),
            ("Antigüedad laboral (meses):", "employment_tenure_entry", "0"),
            ("Monto solicitado:", "requested_amount_entry", "0.00"),
            ("Plazo solicitado (meses):", "requested_term_entry", "12"),
        ]

        for index, (label_text, attr_name, placeholder) in enumerate(labels, start=5):
            ctk.CTkLabel(form_frame, text=label_text, anchor="w").grid(
                row=index, column=0, padx=20, pady=8, sticky="w"
            )
            entry = ctk.CTkEntry(form_frame, placeholder_text=placeholder)
            entry.grid(row=index, column=1, padx=20, pady=8, sticky="ew")
            setattr(self, attr_name, entry)

        ctk.CTkLabel(form_frame, text="Tipo de empleo:", anchor="w").grid(
            row=11, column=0, padx=20, pady=8, sticky="w"
        )
        self.employment_type_option = ctk.CTkOptionMenu(
            form_frame,
            values=self.EMPLOYMENT_TYPES,
            dynamic_resizing=False,
        )
        self.employment_type_option.set(self.EMPLOYMENT_TYPES[0])
        self.employment_type_option.grid(row=11, column=1, padx=20, pady=8, sticky="ew")

        self.has_guarantor_var = ctk.BooleanVar(value=False)
        self.guarantor_checkbox = ctk.CTkCheckBox(
            form_frame,
            text="Cuenta con garante",
            variable=self.has_guarantor_var,
            command=self._toggle_guarantor_fields,
        )
        self.guarantor_checkbox.grid(row=12, column=0, columnspan=2, sticky="w", padx=20, pady=8)

        ctk.CTkLabel(form_frame, text="Nombre del garante:", anchor="w").grid(
            row=13, column=0, padx=20, pady=8, sticky="w"
        )
        self.guarantor_name_entry = ctk.CTkEntry(form_frame, placeholder_text="Nombre del garante")
        self.guarantor_name_entry.grid(row=13, column=1, padx=20, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Ingresos del garante:", anchor="w").grid(
            row=14, column=0, padx=20, pady=8, sticky="w"
        )
        self.guarantor_income_entry = ctk.CTkEntry(form_frame, placeholder_text="0.00")
        self.guarantor_income_entry.grid(row=14, column=1, padx=20, pady=8, sticky="ew")

        self.guarantor_name_entry.configure(state="disabled")
        self.guarantor_income_entry.configure(state="disabled")

        button_frame = ctk.CTkFrame(form_frame, fg_color="#f8fafc", corner_radius=12)
        button_frame.grid(row=15, column=0, columnspan=2, padx=20, pady=(20, 20), sticky="ew")
        button_frame.grid_columnconfigure((0, 1), weight=1)

        evaluate_button = ctk.CTkButton(
            button_frame,
            text="Actualizar evaluación",
            command=self._update_preview,
        )
        evaluate_button.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        save_button = ctk.CTkButton(
            button_frame,
            text="Guardar evaluación",
            command=self._save_evaluation,
            fg_color="#10b981",
        )
        save_button.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        self.error_label = ctk.CTkLabel(
            form_frame,
            text="",
            text_color="#ef4444",
            anchor="w",
            wraplength=360,
        )
        self.error_label.grid(row=14, column=0, columnspan=2, sticky="w", padx=20, pady=(0, 10))

    def _build_result_panel(self, parent):
        result_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        result_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        result_frame.grid_columnconfigure(0, weight=1)
        result_frame.grid_rowconfigure(3, weight=1)

        header = ctk.CTkLabel(
            result_frame,
            text="Resumen de evaluación",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        self.risk_label = ctk.CTkLabel(
            result_frame,
            text="Riesgo: -",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        )
        self.risk_label.grid(row=1, column=0, sticky="w", padx=20, pady=(0, 10))

        summary_card = ctk.CTkFrame(result_frame, corner_radius=12, fg_color="#f8fafc")
        summary_card.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 16))
        summary_card.grid_columnconfigure(0, weight=1)
        summary_card.grid_columnconfigure(1, weight=1)

        labels = [
            ("Disponible:", "available_income_label"),
            ("Cuota estimada:", "installment_label"),
            ("Índice de deuda:", "debt_ratio_label"),
            ("Monto recomendado:", "recommended_amount_label"),
            ("Notas:", "notes_label"),
        ]

        for index, (text, attr_name) in enumerate(labels):
            ctk.CTkLabel(summary_card, text=text, anchor="w", text_color="#475569").grid(
                row=index, column=0, sticky="w", padx=16, pady=8
            )
            setattr(
                self,
                attr_name,
                ctk.CTkLabel(summary_card, text="-", anchor="w", wraplength=260, text_color="#0f172a"),
            )
            getattr(self, attr_name).grid(row=index, column=1, sticky="w", padx=16, pady=8)

        ctk.CTkLabel(
            result_frame,
            text="Advertencias y recomendaciones",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=3, column=0, sticky="w", padx=20, pady=(0, 10))

        self.warnings_text = ctk.CTkTextbox(result_frame, width=1, height=200)
        self.warnings_text.grid(row=4, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.warnings_text.configure(state="disabled")

    def _bind_input_events(self):
        input_widgets = [
            self.client_identifier_entry,
            self.monthly_salary_entry,
            self.additional_income_entry,
            self.fixed_expenses_entry,
            self.employment_tenure_entry,
            self.requested_amount_entry,
            self.requested_term_entry,
            self.guarantor_name_entry,
            self.guarantor_income_entry,
        ]
        for widget in input_widgets:
            widget.bind("<KeyRelease>", lambda event: self._schedule_evaluation())

        self.client_search_entry.bind("<KeyRelease>", lambda event: self._schedule_client_search())
        self.employment_type_option.configure(command=lambda _: self._schedule_evaluation())

    def _toggle_guarantor_fields(self):
        enabled = self.has_guarantor_var.get()
        self.guarantor_name_entry.configure(state="normal" if enabled else "disabled")
        self.guarantor_income_entry.configure(state="normal" if enabled else "disabled")
        self._schedule_evaluation()

    def _schedule_evaluation(self):
        if self._pending_job_id:
            self.after_cancel(self._pending_job_id)
        self._pending_job_id = self.after(600, self._update_preview)

    def _load_client(self):
        identifier = self.client_identifier_entry.get().strip()
        if not identifier:
            messagebox.showwarning("Carga de cliente", "Ingrese el ID, cédula/RNC o email del cliente.")
            return

        client = None
        try:
            client_id = int(identifier)
            client = self.session.query(Client).filter_by(id=client_id).first()
        except ValueError:
            client = self.session.query(Client).filter(
                (Client.identity_document == identifier) | (Client.email == identifier)
            ).first()

        if not client:
            messagebox.showerror("Cliente no encontrado", "No se encontró un cliente con ese identificador.")
            return

        self._display_selected_client(client)

    def _parse_decimal(self, value: str, default: Decimal = Decimal("0")) -> Decimal:
        if not value:
            return default
        try:
            return Decimal(value.replace(",", ".")).quantize(Decimal("0.01"))
        except (InvalidOperation, AttributeError):
            raise ValueError("Ingrese un número válido.")

    def _schedule_client_search(self):
        if hasattr(self, "_search_job_id") and self._search_job_id:
            self.after_cancel(self._search_job_id)
        self._search_job_id = self.after(500, self._update_client_search_results)

    def _update_client_search_results(self):
        query = self.client_search_entry.get().strip()
        if not query:
            self._clear_client_search_results()
            return

        clients = self.session.query(Client).filter(
            or_(
                Client.first_name.ilike(f"%{query}%"),
                Client.last_name.ilike(f"%{query}%"),
                Client.identity_document.ilike(f"%{query}%"),
                Client.email.ilike(f"%{query}%"),
            )
        ).limit(10).all()
        self._render_client_search_results(clients)

    def _clear_client_search_results(self):
        for child in self.client_search_results.winfo_children():
            child.destroy()

    def _render_client_search_results(self, clients):
        self._clear_client_search_results()
        if not clients:
            notice = ctk.CTkLabel(
                self.client_search_results,
                text="No hay clientes registrados que coincidan.",
                text_color="#64748b",
                anchor="w",
                wraplength=360,
            )
            notice.pack(fill="x", padx=14, pady=10)
            return

        for client in clients:
            label = ctk.CTkButton(
                self.client_search_results,
                text=(
                    f"{client.first_name} {client.last_name} — {client.identity_document}"
                    f" | {client.email or 'sin email'}"
                ),
                fg_color="#eef2ff",
                hover_color="#dbeafe",
                text_color="#1f2937",
                anchor="w",
                corner_radius=12,
                command=lambda client=client: self._display_selected_client(client),
            )
            label.pack(fill="x", padx=14, pady=6)

    def _display_selected_client(self, client: Client):
        self.selected_client = client
        self.client_identifier_entry.delete(0, "end")
        self.client_identifier_entry.insert(0, str(client.id))
        self.client_summary_label.configure(
            text=(
                f"Cliente: {client.first_name} {client.last_name} | "
                f"Documento: {client.identity_document} | Ingreso mensual: {client.monthly_income or 0:.2f}"
            )
        )
        if client.monthly_income is not None:
            self.monthly_salary_entry.delete(0, "end")
            self.monthly_salary_entry.insert(0, f"{client.monthly_income:.2f}")
        self._schedule_evaluation()

    def _parse_int(self, value: str, default: int = 0) -> int:
        if not value:
            return default
        try:
            return int(value)
        except ValueError:
            raise ValueError("Ingrese un valor entero válido.")

    def _gather_evaluation_input(self):
        identifier = self.client_identifier_entry.get().strip()
        if not identifier and self.selected_client is None:
            raise ValueError("Seleccione o cargue un cliente para evaluar.")

        if self.selected_client:
            client_id = self.selected_client.id
        else:
            try:
                client_id = int(identifier)
            except ValueError:
                client = self.session.query(Client).filter(
                    (Client.identity_document == identifier) | (Client.email == identifier)
                ).first()
                if not client:
                    raise ValueError("No se encontró el cliente ingresado.")
                client_id = client.id

        return EvaluationInput(
            client_id=client_id,
            monthly_salary=self._parse_decimal(self.monthly_salary_entry.get().strip()),
            additional_income=self._parse_decimal(self.additional_income_entry.get().strip()),
            fixed_expenses=self._parse_decimal(self.fixed_expenses_entry.get().strip()),
            employment_type=self.employment_type_option.get(),
            employment_tenure_months=self._parse_int(self.employment_tenure_entry.get().strip(), None),
            has_guarantor=self.has_guarantor_var.get(),
            guarantor_name=self.guarantor_name_entry.get().strip() or None,
            guarantor_income=self._parse_decimal(self.guarantor_income_entry.get().strip()),
            requested_amount=self._parse_decimal(self.requested_amount_entry.get().strip()),
            requested_term_months=self._parse_int(self.requested_term_entry.get().strip(), 0),
        )

    def _update_preview(self):
        try:
            evaluation_input = self._gather_evaluation_input()
            result = self.service.evaluate_cliente(
                evaluation_input,
                self.current_user.username,
                persist=False,
            )
            self._display_result(result)
            self.error_label.configure(text="")
        except Exception as exc:
            self._display_error(str(exc))
        finally:
            self._pending_job_id = None

    def _display_result(self, result):
        self.risk_label.configure(text=f"Riesgo: {result.risk_level}")
        self.available_income_label.configure(text=f"{result.available_income:.2f}")
        self.installment_label.configure(text=f"{result.score_details.get('installment')}")
        self.debt_ratio_label.configure(text=f"{result.debt_ratio}")
        self.recommended_amount_label.configure(text=f"{result.recommended_amount:.2f}")
        self.notes_label.configure(text=f"{result.notes or 'N/A'}")

        warnings_text = "\n".join(result.warnings) if result.warnings else "No se han identificado advertencias."
        self.warnings_text.configure(state="normal")
        self.warnings_text.delete("0.0", "end")
        self.warnings_text.insert("0.0", warnings_text)
        self.warnings_text.configure(state="disabled")

    def _display_error(self, message: str):
        self.error_label.configure(text=message)
        self.risk_label.configure(text="Riesgo: -")
        self.available_income_label.configure(text="-")
        self.installment_label.configure(text="-")
        self.debt_ratio_label.configure(text="-")
        self.recommended_amount_label.configure(text="-")
        self.notes_label.configure(text="-")
        self.warnings_text.configure(state="normal")
        self.warnings_text.delete("0.0", "end")
        self.warnings_text.configure(state="disabled")

    def _save_evaluation(self):
        try:
            evaluation_input = self._gather_evaluation_input()
            result = self.service.evaluate_cliente(
                evaluation_input,
                self.current_user.username,
                persist=True,
            )
            self._display_result(result)
            messagebox.showinfo("Evaluación guardada", "La evaluación se ha guardado correctamente.")
        except Exception as exc:
            self._display_error(str(exc))
