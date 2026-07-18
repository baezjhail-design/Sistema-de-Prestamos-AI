import customtkinter as ctk
from datetime import datetime, timedelta
from tkinter import messagebox

from components.navbar import Navbar
from database.database import SessionLocal
from database.models import Client, Loan, Payment


class CalendarView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback, current_user, navigate_callback=None):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.navigate_callback = navigate_callback
        self.session = SessionLocal()
        self.selected_client_id = None
        self.selected_status = "Todos"
        self.start_date = datetime.today().date() - timedelta(days=30)
        self.end_date = datetime.today().date() + timedelta(days=30)
        self._build_ui()
        self._load_events()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Calendario",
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
            text="Calendario de préstamos y pagos",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        description = ctk.CTkLabel(
            content,
            text="Visualiza los eventos generados a partir de préstamos y pagos. Filtra por cliente, estado o rango de fechas.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, columnspan=2, sticky="w", padx=16, pady=(0, 16))

        filter_frame = ctk.CTkFrame(content, corner_radius=12, fg_color="#ffffff")
        filter_frame.grid(row=2, column=0, columnspan=2, sticky="ew", padx=16, pady=(0, 16))
        filter_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.client_filter_entry = ctk.CTkEntry(filter_frame, placeholder_text="Buscar cliente por nombre o documento")
        self.client_filter_entry.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        self.client_filter_entry.bind("<KeyRelease>", lambda event: self._load_events())

        self.status_filter_option = ctk.CTkOptionMenu(
            filter_frame,
            values=["Todos", "Aprobado", "Activo", "Pagado", "En mora", "Cancelado"],
            dynamic_resizing=False,
        )
        self.status_filter_option.set("Todos")
        self.status_filter_option.grid(row=0, column=1, padx=12, pady=12, sticky="ew")
        self.status_filter_option.configure(command=lambda _: self._load_events())

        self.date_window_option = ctk.CTkOptionMenu(
            filter_frame,
            values=["Últimos 30 días", "Mes actual", "Próximo mes"],
            dynamic_resizing=False,
        )
        self.date_window_option.set("Últimos 30 días")
        self.date_window_option.grid(row=0, column=2, padx=12, pady=12, sticky="ew")
        self.date_window_option.configure(command=lambda _: self._apply_date_window())

        refresh_button = ctk.CTkButton(filter_frame, text="Actualizar", command=self._load_events)
        refresh_button.grid(row=0, column=3, padx=12, pady=12, sticky="ew")

        self.calendar_frame = ctk.CTkFrame(content, corner_radius=12, fg_color="#ffffff")
        self.calendar_frame.grid(row=3, column=0, sticky="nsew", padx=(16, 8), pady=(0, 16))
        self.calendar_frame.grid_columnconfigure(0, weight=1)
        self.calendar_frame.grid_rowconfigure(0, weight=1)

        self.details_frame = ctk.CTkFrame(content, corner_radius=12, fg_color="#ffffff")
        self.details_frame.grid(row=3, column=1, sticky="nsew", padx=(8, 16), pady=(0, 16))
        self.details_frame.grid_columnconfigure(0, weight=1)
        self.details_frame.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(
            self.details_frame,
            text="Alertas rápidas",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        self.alerts_text = ctk.CTkTextbox(self.details_frame, width=1, height=100)
        self.alerts_text.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self.alerts_text.configure(state="disabled")

        ctk.CTkLabel(
            self.details_frame,
            text="Detalle del evento seleccionado",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=2, column=0, sticky="w", padx=16, pady=(0, 8))

        self.event_details_text = ctk.CTkTextbox(self.details_frame, width=1, height=220)
        self.event_details_text.grid(row=3, column=0, sticky="nsew", padx=16, pady=(0, 12))
        self.event_details_text.configure(state="disabled")

        self.action_buttons_frame = ctk.CTkFrame(self.details_frame, fg_color="#f8fafc", corner_radius=12)
        self.action_buttons_frame.grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 16))
        self.action_buttons_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkButton(
            self.action_buttons_frame,
            text="Registrar pago",
            fg_color="#10b981",
            command=lambda: self.navigate_callback("Pagos") if self.navigate_callback else None,
        ).grid(row=0, column=0, padx=8, pady=8, sticky="ew")

        ctk.CTkButton(
            self.action_buttons_frame,
            text="Ver préstamos",
            fg_color="#3b82f6",
            command=lambda: self.navigate_callback("Préstamos") if self.navigate_callback else None,
        ).grid(row=0, column=1, padx=8, pady=8, sticky="ew")

    def _get_date_range(self):
        window = self.date_window_option.get()
        today = datetime.today().date()
        if window == "Mes actual":
            start = today.replace(day=1)
            end = (start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        elif window == "Próximo mes":
            start = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
            end = (start + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        else:
            start = today - timedelta(days=30)
            end = today + timedelta(days=30)
        return start, end

    def _apply_date_window(self):
        self.start_date, self.end_date = self._get_date_range()
        self._load_events()

    def _load_events(self):
        self.start_date, self.end_date = self._get_date_range()
        client_query = self.client_filter_entry.get().strip().lower()
        status_filter = self.status_filter_option.get()

        loans = self.session.query(Loan).all()
        payments = self.session.query(Payment).all()

        self.events = []
        self.event_lookup = {}

        for loan in loans:
            loan_number = loan.loan_number.lower() if loan.loan_number else ""
            if client_query and not (
                client_query in loan.client.first_name.lower()
                or client_query in loan.client.last_name.lower()
                or client_query in loan.client.identity_document.lower()
                or client_query in loan_number
            ):
                continue
            if status_filter != "Todos" and loan.status != status_filter:
                continue
            loan_date = loan.start_date.date() if loan.start_date else None
            if loan_date and not (self.start_date <= loan_date <= self.end_date):
                continue
            self._append_event(
                event_type="Préstamo creado",
                title=f"{loan.loan_number} - {loan.client.first_name} {loan.client.last_name}",
                date=loan_date,
                details=(
                    f"Cliente: {loan.client.first_name} {loan.client.last_name}\n"
                    f"Documento: {loan.client.identity_document}\n"
                    f"Monto: {loan.amount:.2f}\n"
                    f"Estado: {loan.status}\n"
                    f"Inicio: {loan.start_date.strftime('%Y-%m-%d')}\n"
                    f"Fin: {loan.end_date.strftime('%Y-%m-%d')}\n"
                ),
                entity=loan,
            )

        for payment in payments:
            payment_date = payment.payment_date.date() if payment.payment_date else None
            payment_loan_number = payment.loan.loan_number.lower() if payment.loan.loan_number else ""
            if payment_date and not (self.start_date <= payment_date <= self.end_date):
                continue
            if client_query and not (
                client_query in payment.loan.client.first_name.lower()
                or client_query in payment.loan.client.last_name.lower()
                or client_query in payment.loan.client.identity_document.lower()
                or client_query in payment_loan_number
            ):
                continue
            if status_filter != "Todos" and payment.loan.status != status_filter:
                continue
            self._append_event(
                event_type="Pago registrado",
                title=f"{payment.loan.loan_number} - {payment.loan.client.first_name} {payment.loan.client.last_name}",
                date=payment_date,
                details=(
                    f"Cliente: {payment.loan.client.first_name} {payment.loan.client.last_name}\n"
                    f"Documento: {payment.loan.client.identity_document}\n"
                    f"Monto: {payment.amount:.2f}\n"
                    f"Fecha de pago: {payment.payment_date.strftime('%Y-%m-%d')}\n"
                    f"Estado del préstamo: {payment.loan.status}\n"
                    f"Notas: {payment.notes or 'N/A'}\n"
                ),
                entity=payment,
            )

        self.events.sort(key=lambda item: (item["date"], item["type"]))
        self._render_alert_summary()
        self._render_calendar()

    def _render_alert_summary(self):
        overdue_loans = self.session.query(Loan).filter(Loan.status == "En mora").all()
        upcoming_due_soon = self.session.query(Loan).filter(
            Loan.status.in_(["Activo", "Aprobado"]),
            Loan.end_date >= datetime.today(),
            Loan.end_date <= datetime.today() + timedelta(days=7),
        ).all()

        lines = []
        lines.append(f"Préstamos en mora: {len(overdue_loans)}")
        if overdue_loans:
            for loan in overdue_loans[:3]:
                lines.append(
                    f"{loan.loan_number} - {loan.client.first_name} {loan.client.last_name} - Vence: {loan.end_date.strftime('%Y-%m-%d')}"
                )
        lines.append(f"Próximos vencimientos (7 días): {len(upcoming_due_soon)}")
        if upcoming_due_soon:
            for loan in upcoming_due_soon[:3]:
                lines.append(
                    f"{loan.loan_number} - {loan.client.first_name} {loan.client.last_name} - Vence: {loan.end_date.strftime('%Y-%m-%d')}"
                )

        self.alerts_text.configure(state="normal")
        self.alerts_text.delete("0.0", "end")
        self.alerts_text.insert("0.0", "\n".join(lines))
        self.alerts_text.configure(state="disabled")

    def _append_event(self, event_type, title, date, details, entity):
        if not date:
            return
        event = {
            "type": event_type,
            "title": title,
            "date": date,
            "details": details,
            "entity": entity,
        }
        self.events.append(event)
        self.event_lookup[f"{event_type}:{title}:{date}"] = event

    def _render_calendar(self):
        for child in self.calendar_frame.winfo_children():
            child.destroy()

        days = (self.end_date - self.start_date).days + 1
        if days > 31:
            self.calendar_frame.grid_rowconfigure(0, weight=0)
            notice = ctk.CTkLabel(
                self.calendar_frame,
                text="El rango seleccionado es amplio. Use la lista de eventos para filtrar resultados.",
                text_color="#475569",
                wraplength=520,
                anchor="w",
            )
            notice.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
            self._render_event_list(start_row=1)
            return

        row = 0
        current = self.start_date
        while current <= self.end_date:
            column = 0
            day_frame = ctk.CTkFrame(self.calendar_frame, fg_color="#f8fafc", corner_radius=12)
            day_frame.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)
            day_frame.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(day_frame, text=current.strftime("%a %d %b"), font=ctk.CTkFont(size=14, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=8, pady=(8, 4))

            day_events = [event for event in self.events if event["date"] == current]
            if day_events:
                for idx, event in enumerate(day_events[:3], start=1):
                    btn = ctk.CTkButton(
                        day_frame,
                        text=f"{event['type']}\n{event['title']}",
                        fg_color="#eef2ff",
                        hover_color="#dbeafe",
                        text_color="#1f2937",
                        anchor="w",
                        corner_radius=10,
                        height=60,
                        command=lambda event=event: self._display_event_details(event),
                    )
                    btn.grid(row=idx, column=0, sticky="ew", padx=8, pady=4)
            else:
                ctk.CTkLabel(day_frame, text="Sin eventos", text_color="#94a3b8", anchor="w").grid(row=1, column=0, sticky="w", padx=8, pady=8)

            current += timedelta(days=1)
            row += 1
        self._render_event_list(row)

    def _render_event_list(self, start_row=0):
        list_frame = ctk.CTkFrame(self.calendar_frame, fg_color="#ffffff", corner_radius=12)
        list_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=16)
        list_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            list_frame,
            text="Eventos",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(12, 8))

        if not self.events:
            ctk.CTkLabel(
                list_frame,
                text="No hay eventos en el rango seleccionado.",
                anchor="w",
                text_color="#64748b",
            ).grid(row=start_row + 1, column=0, sticky="w", padx=12, pady=12)
            return

        for idx, event in enumerate(self.events[:20], start=start_row + 1):
            item = ctk.CTkButton(
                list_frame,
                text=f"{event['date'].strftime('%Y-%m-%d')} | {event['type']} | {event['title']}",
                fg_color="#f8fafc",
                hover_color="#e0e7ff",
                text_color="#1f2937",
                anchor="w",
                corner_radius=12,
                command=lambda event=event: self._display_event_details(event),
            )
            item.grid(row=idx, column=0, sticky="ew", padx=12, pady=6)

    def _display_event_details(self, event):
        self.event_details_text.configure(state="normal")
        self.event_details_text.delete("0.0", "end")
        self.event_details_text.insert("0.0", event["details"])
        self.event_details_text.configure(state="disabled")
