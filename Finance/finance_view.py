import customtkinter as ctk
from tkinter import filedialog, messagebox
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from Finance.finance_controller import FinanceController
from reports.report_service import ReportService


class FinanzasView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.controller = FinanceController()
        self.report_service = ReportService(self.controller.session)
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#f8fafc")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)

        title = ctk.CTkLabel(
            header_frame,
            text="Finanzas",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))

        buttons_frame = ctk.CTkFrame(header_frame, corner_radius=12, fg_color="#eef2ff")
        buttons_frame.grid(row=0, column=1, padx=16, pady=16, sticky="e")
        ctk.CTkButton(buttons_frame, text="Exportar Excel", command=self._on_export_excel, width=140).grid(row=0, column=0, padx=8, pady=8)
        ctk.CTkButton(buttons_frame, text="Exportar PDF", command=self._on_export_pdf, width=140).grid(row=0, column=1, padx=8, pady=8)
        ctk.CTkButton(buttons_frame, text="Volver", command=self.on_back, width=120).grid(row=0, column=2, padx=8, pady=8)
        ctk.CTkButton(buttons_frame, text="Cerrar sesión", command=self.logout_callback, width=120).grid(row=0, column=3, padx=8, pady=8)

        content_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f4f7")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        content_frame.grid_columnconfigure((0, 1), weight=1)
        content_frame.grid_rowconfigure((0, 1), weight=1)

        self._build_indicators(content_frame)
        self._build_charts(content_frame)
        self._build_tables(content_frame)

    def _build_indicators(self, parent):
        indicators = self.controller.get_budget_metrics()
        indicator_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        indicator_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=16)
        indicator_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        cards = [
            ("Ingresos totales", indicators["total_income"]),
            ("Dinero prestado", indicators["total_loaned"]),
            ("Pendiente", indicators["outstanding"]),
            ("Clientes", indicators["clients"]),
        ]
        for index, (label, value) in enumerate(cards):
            card = ctk.CTkFrame(indicator_frame, corner_radius=12, fg_color="#eef2ff")
            card.grid(row=0, column=index, padx=8, pady=8, sticky="nsew")
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=14, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=12, pady=(12, 6))
            ctk.CTkLabel(card, text=f"{value:.2f}" if isinstance(value, float) else value, font=ctk.CTkFont(size=26, weight="bold"), anchor="w").grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

    def _build_charts(self, parent):
        charts_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        charts_frame.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=16)
        charts_frame.grid_columnconfigure(0, weight=1)
        charts_frame.grid_rowconfigure((0, 1, 2), weight=1)

        ctk.CTkLabel(charts_frame, text="Flujo de ingresos (30 días)", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self._render_cash_flow_chart(charts_frame)

        ctk.CTkLabel(charts_frame, text="Dinero prestado por cliente", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=1, column=0, sticky="w", padx=16, pady=(16, 8))
        self._render_loans_by_client_chart(charts_frame)

        ctk.CTkLabel(charts_frame, text="Monto inicial por mes", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=2, column=0, sticky="w", padx=16, pady=(16, 8))
        self._render_initial_amount_chart(charts_frame)

    def _build_tables(self, parent):
        table_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        table_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=16)
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure((0, 1), weight=1)

        ctk.CTkLabel(table_frame, text="Resumen de presupuesto", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self._render_budget_summary(table_frame)

        ctk.CTkLabel(table_frame, text="Calendario de tendencias", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=1, column=0, sticky="w", padx=16, pady=(16, 8))
        self._render_calendar_trend(table_frame)

    def _render_cash_flow_chart(self, parent):
        cash_flow = self.controller.get_cash_flow(days=30)
        dates = [item[0].strftime("%d %b") for item in cash_flow]
        values = [item[1] for item in cash_flow]
        figure = Figure(figsize=(6, 2.5), dpi=100)
        ax = figure.add_subplot(111)
        ax.bar(dates, values, color="#2563eb")
        ax.set_xticks(dates[::5])
        ax.set_xticklabels(dates[::5], rotation=45, ha="right")
        ax.set_title("Ingresos diarios")
        ax.set_ylabel("Monto")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=16, pady=(0, 16))

    def _render_loans_by_client_chart(self, parent):
        loans_by_client = self.controller.get_loans_by_client()[:8]
        labels = [item[0] for item in loans_by_client]
        values = [item[1] for item in loans_by_client]
        figure = Figure(figsize=(6, 2.5), dpi=100)
        ax = figure.add_subplot(111)
        ax.barh(labels, values, color="#10b981")
        ax.set_title("Dinero prestado por cliente")
        ax.set_xlabel("Monto")
        ax.grid(axis="x", linestyle="--", alpha=0.4)
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

    def _render_initial_amount_chart(self, parent):
        initial_amount = self.controller.get_initial_amount_by_period()["monthly"]
        labels = [item[0].strftime("%b %Y") for item in initial_amount][-8:]
        values = [item[1] for item in initial_amount][-8:]
        figure = Figure(figsize=(6, 2.5), dpi=100)
        ax = figure.add_subplot(111)
        ax.plot(labels, values, marker="o", color="#f59e0b")
        ax.set_title("Monto inicial de préstamos por mes")
        ax.set_ylabel("Monto")
        ax.set_xticks(labels)
        ax.set_xticklabels(labels, rotation=45, ha="right")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 16))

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

    def _render_budget_summary(self, parent):
        metrics = self.controller.get_budget_metrics()
        table = ctk.CTkTextbox(parent, width=1, height=200)
        table.grid(row=0, column=0, sticky="nsew", padx=16, pady=(0, 16))
        table.configure(state="normal")
        table.insert("end", "Indicador | Valor\n")
        table.insert("end", "-------------------------------\n")
        table.insert("end", f"Total ingresos | {metrics['total_income']:.2f}\n")
        table.insert("end", f"Total prestado | {metrics['total_loaned']:.2f}\n")
        table.insert("end", f"Pendiente | {metrics['outstanding']:.2f}\n")
        table.insert("end", f"Clientes | {metrics['clients']}\n")
        table.insert("end", f"Promedio por cliente | {metrics['avg_loan_per_client']:.2f}\n")
        table.configure(state="disabled")

    def _render_calendar_trend(self, parent):
        trend = self.controller.get_trend_calendar(days=30)
        dates = [item["date"].strftime("%d %b") for item in trend]
        amounts = [item["amount"] for item in trend]
        figure = Figure(figsize=(6, 2), dpi=100)
        ax = figure.add_subplot(111)
        ax.plot(dates, amounts, marker="o", color="#8b5cf6")
        ax.set_title("Tendencia de pagos diarios")
        ax.set_xticks(dates[::5])
        ax.set_xticklabels(dates[::5], rotation=45, ha="right")
        ax.set_ylabel("Monto")
        ax.grid(axis="y", linestyle="--", alpha=0.4)
        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
