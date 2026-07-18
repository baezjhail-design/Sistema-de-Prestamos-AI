import customtkinter as ctk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from components.navbar import Navbar
from components.sidebar import Sidebar
from components.kpi_card import KpiCard
from styles.theme import THEME
from Dashboard.dashboard_service import DashboardService


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, config, navigate_callback=None, logout_callback=None):
        super().__init__(master)
        self.config = config
        self.navigate_callback = navigate_callback
        self.logout_callback = logout_callback
        self.service = DashboardService()
        self._build_ui()
        self._load_dashboard()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        # Layout: navbar across top, sidebar left, content right
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        navbar = Navbar(
            self,
            title="Dashboard",
            actions=[
                {"text": "Actualizar", "command": self._load_dashboard},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, columnspan=2, sticky="ew")

        sidebar = Sidebar(self, sections=[
            {"id": "dashboard", "text": "Dashboard"},
            {"id": "prestamos", "text": "Préstamos"},
            {"id": "pagos", "text": "Pagos"},
            {"id": "finanzas", "text": "Finanzas"},
            {"id": "reportes", "text": "Reportes"},
            {"id": "evaluacion", "text": "Evaluación"},
            {"id": "clientes", "text": "Clientes"},
            {"id": "calendar", "text": "Calendario"},
            {"id": "chatbot", "text": "Asesor financiero"},
            {"id": "config", "text": "Configuración"},
        ], command=self._on_sidebar_select)
        sidebar.grid(row=1, column=0, sticky="ns", padx=(12, 6), pady=12)

        content = ctk.CTkScrollableFrame(self, corner_radius=12, fg_color=THEME["BG_LIGHT"])
        content.grid(row=1, column=1, sticky="nsew", padx=(6, 20), pady=12)
        content.grid_columnconfigure((0, 1), weight=1)

        header = ctk.CTkFrame(content, fg_color=None)
        header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=10, pady=(10, 12))
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)

        self.title_label = ctk.CTkLabel(header, text="Panel financiero", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.grid(row=0, column=0, sticky="w")

        self.period_var = ctk.StringVar(value="month")
        self.period_menu = ctk.CTkOptionMenu(
            header,
            values=["today", "week", "month"],
            variable=self.period_var,
            command=lambda *_: self._load_dashboard(),
        )
        self.period_menu.grid(row=0, column=1, padx=8)

        self.loading_label = ctk.CTkLabel(header, text="Cargando dashboard...", text_color="#64748b")
        self.loading_label.grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.kpi_frame = ctk.CTkFrame(content, corner_radius=16, fg_color="#ffffff")
        self.kpi_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=10, pady=(0, 12))
        self.kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.chart_frame = ctk.CTkFrame(content, corner_radius=16, fg_color="#ffffff")
        self.chart_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=(0, 12))
        self.chart_frame.grid_columnconfigure(0, weight=1)
        self.chart_frame.grid_rowconfigure(0, weight=1)

        self.bar_frame = ctk.CTkFrame(content, corner_radius=16, fg_color="#ffffff")
        self.bar_frame.grid(row=2, column=1, sticky="nsew", padx=10, pady=(0, 12))
        self.bar_frame.grid_columnconfigure(0, weight=1)
        self.bar_frame.grid_rowconfigure(0, weight=1)

        self.alert_frame = ctk.CTkFrame(content, corner_radius=16, fg_color="#ffffff")
        self.alert_frame.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 12))
        self.alert_frame.grid_columnconfigure(0, weight=1)

        self.quick_actions_frame = ctk.CTkFrame(content, corner_radius=16, fg_color="#ffffff")
        self.quick_actions_frame.grid(row=3, column=1, sticky="nsew", padx=10, pady=(0, 12))
        self.quick_actions_frame.grid_columnconfigure(0, weight=1)

    def _clear_widgets(self, frame):
        for child in frame.winfo_children():
            child.destroy()

    def _create_kpi_card(self, parent, title, value, subtitle="", color="#2563eb"):
        card = KpiCard(parent, title=title, value=value, subtitle=subtitle, color=color)
        return card

    def _draw_line_chart(self, parent, labels, series1, series2):
        fig, ax = plt.subplots(figsize=(4.2, 2.2), dpi=120)
        ax.plot(labels, series1, marker="o", color="#2563eb", linewidth=2, label="Cobros reales")
        ax.plot(labels, series2, marker="o", color="#10b981", linewidth=2, linestyle="--", label="Cobros proyectados")
        ax.set_title("Cobros últimos 6 meses")
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=20)
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        return canvas

    def _draw_bar_chart(self, parent, labels, values):
        fig, ax = plt.subplots(figsize=(4.2, 2.2), dpi=120)
        ax.bar(labels, values, color="#7c3aed")
        ax.set_title("Préstamos por mes")
        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=20)
        ax.grid(axis="y", alpha=0.2)
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        return canvas

    def _draw_pie_chart(self, parent, labels, values):
        fig, ax = plt.subplots(figsize=(3.8, 2.2), dpi=120)
        colors = ["#10b981", "#f59e0b", "#3b82f6", "#ef4444"]
        ax.pie(values, labels=labels, autopct="%1.1f%%", colors=colors[:len(labels)], wedgeprops={"linewidth": 1, "edgecolor": "white"})
        ax.set_title("Distribución de cartera")
        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        return canvas

    def _load_dashboard(self):
        self.loading_label.configure(text="Cargando dashboard...")
        data = self.service.get_dashboard_data(self.period_var.get())
        self.loading_label.configure(text=f"Periodo: {data['period']}")

        self._clear_widgets(self.kpi_frame)
        self._clear_widgets(self.chart_frame)
        self._clear_widgets(self.bar_frame)
        self._clear_widgets(self.alert_frame)
        self._clear_widgets(self.quick_actions_frame)

        kpis = data["kpis"]
        self.kpi_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        self._create_kpi_card(self.kpi_frame, "Clientes registrados", f"{kpis['clients_registered']['value']}", f"Variación: {kpis['clients_registered']['variation']:+.1f}%", "#2563eb").grid(row=0, column=0, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Préstamos activos", f"{kpis['active_loans']['value']}", f"Al día: {kpis['active_loans']['on_time']} · Mora: {kpis['active_loans']['overdue']}", "#0f766e").grid(row=0, column=1, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Pagos pendientes", f"{kpis['pending_payments']['today']}", f"Hoy: {kpis['pending_payments']['today']} · Semana: {kpis['pending_payments']['week']}", "#c2410c").grid(row=0, column=2, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Tasa de morosidad", f"{kpis['delinquency_rate']:.1f}%", "Riesgo alto" if kpis['delinquency_rate'] > 10 else "Riesgo controlado", "#dc2626" if kpis['delinquency_rate'] > 10 else "#16a34a").grid(row=0, column=3, padx=8, pady=8, sticky="nsew")

        self._create_kpi_card(self.kpi_frame, "Monto prestado", f"${kpis['total_principal']:,.2f}", "Capital total", "#7c3aed").grid(row=1, column=0, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Monto recuperado", f"${kpis['total_recovered']:,.2f}", "Cobros acumulados", "#059669").grid(row=1, column=1, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Ingresos por intereses", f"${kpis['monthly_interest_income']:,.2f}", "Mes actual", "#ea580c").grid(row=1, column=2, padx=8, pady=8, sticky="nsew")
        self._create_kpi_card(self.kpi_frame, "Pagos próximos a vencer", f"{len(data['alerts']['upcoming_payments'])}", "Próximos 3 días", "#2563eb").grid(row=1, column=3, padx=8, pady=8, sticky="nsew")

        charts = data["charts"]
        chart_label = ctk.CTkLabel(self.chart_frame, text="Cobros proyectados vs reales", font=ctk.CTkFont(size=16, weight="bold"))
        chart_label.pack(anchor="w", padx=10, pady=(10, 4))
        self._draw_line_chart(self.chart_frame, charts["cash_flow"]["labels"], charts["cash_flow"]["real"], charts["cash_flow"]["projected"])

        bar_label = ctk.CTkLabel(self.bar_frame, text="Préstamos otorgados por mes", font=ctk.CTkFont(size=16, weight="bold"))
        bar_label.pack(anchor="w", padx=10, pady=(10, 4))
        self._draw_bar_chart(self.bar_frame, charts["loans_by_month"]["labels"], charts["loans_by_month"]["values"])

        alert_label = ctk.CTkLabel(self.alert_frame, text="Alertas de cartera", font=ctk.CTkFont(size=16, weight="bold"))
        alert_label.pack(anchor="w", padx=10, pady=(10, 4))
        self._build_alerts_list(data["alerts"])

        quick_label = ctk.CTkLabel(self.quick_actions_frame, text="Accesos rápidos", font=ctk.CTkFont(size=16, weight="bold"))
        quick_label.pack(anchor="w", padx=10, pady=(10, 4))
        self._build_quick_actions()

    def _build_alerts_list(self, alerts):
        container = ctk.CTkFrame(self.alert_frame, fg_color=None)
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        if alerts["overdue_loans"]:
            for item in alerts["overdue_loans"]:
                card = ctk.CTkFrame(container, corner_radius=10, fg_color="#fee2e2")
                card.pack(fill="x", pady=4)
                ctk.CTkLabel(card, text=f"{item['loan_number']} · {item['client']}", font=ctk.CTkFont(size=13, weight="bold"), anchor="w").pack(anchor="w", padx=10, pady=(8, 2))
                ctk.CTkLabel(card, text=f"Vence: {item['due_date']}", text_color="#7f1d1d", anchor="w").pack(anchor="w", padx=10, pady=(0, 8))
        else:
            ctk.CTkLabel(container, text="No hay préstamos vencidos en este periodo.", text_color="#64748b").pack(anchor="w", padx=8, pady=8)

    def _build_quick_actions(self):
        container = ctk.CTkFrame(self.quick_actions_frame, fg_color=None)
        container.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        ctk.CTkButton(container, text="Nuevo préstamo", command=lambda: self.navigate_callback("Préstamos") if self.navigate_callback else None).pack(fill="x", pady=6)
        ctk.CTkButton(container, text="Registrar pago", command=lambda: self.navigate_callback("Pagos") if self.navigate_callback else None).pack(fill="x", pady=6)
        ctk.CTkButton(container, text="Ver clientes", command=lambda: self.navigate_callback("Clientes") if self.navigate_callback else None).pack(fill="x", pady=6)
        ctk.CTkButton(container, text="Evaluar cliente", command=lambda: self.navigate_callback("Evaluación") if self.navigate_callback else None).pack(fill="x", pady=6)
        ctk.CTkButton(container, text="Calendario", command=lambda: self.navigate_callback("Calendario") if self.navigate_callback else None).pack(fill="x", pady=6)

    def _on_sidebar_select(self, section_id):
        # Map sidebar ids to navigation routes expected by the app
        mapping = {
            "dashboard": "Dashboard",
            "prestamos": "Préstamos",
            "pagos": "Pagos",
            "finanzas": "Finanzas",
            "reportes": "Reportes",
            "evaluacion": "Evaluación",
            "clientes": "Clientes",
            "calendar": "Calendario",
            "chatbot": "Chatbot",
            "config": "Configuración",
        }
        target = mapping.get(section_id, section_id)
        if self.navigate_callback:
            self.navigate_callback(target)
