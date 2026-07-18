import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from components.navbar import Navbar
from database.database import SessionLocal
from reports.report_service import ReportService
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ReportesView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.session = SessionLocal()
        self.service = ReportService(self.session)
        self.selected_bar = None
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Reportes",
            actions=[
                {"text": "Volver", "command": self.on_back},
                {"text": "Cerrar sesión", "command": self.logout_callback},
            ],
        )
        navbar.grid(row=0, column=0, sticky="ew")

        header_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#f8fafc")
        header_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        header_frame.grid_columnconfigure(1, weight=0)

        header = ctk.CTkLabel(
            header_frame,
            text="Panel de reportes interactivo",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, sticky="w", padx=16, pady=16)

        description = ctk.CTkLabel(
            header_frame,
            text="Visualiza pagos, finanzas, carteras y matrices con gráficos dinámicos. Exporta directo a Excel o PDF.",
            anchor="w",
            wraplength=760,
        )
        description.grid(row=1, column=0, sticky="w", padx=16, pady=(0, 16))

        buttons_frame = ctk.CTkFrame(self, corner_radius=12, fg_color="#f8fafc")
        buttons_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 10))
        buttons_frame.grid_columnconfigure((0, 1), weight=1)

        excel_button = ctk.CTkButton(buttons_frame, text="Exportar a Excel", command=self._on_export_excel)
        excel_button.grid(row=0, column=0, padx=10, pady=12, sticky="ew")
        pdf_button = ctk.CTkButton(buttons_frame, text="Exportar a PDF", command=self._on_export_pdf)
        pdf_button.grid(row=0, column=1, padx=10, pady=12, sticky="ew")

        content = ctk.CTkFrame(self, corner_radius=12, fg_color="#f2f4f7")
        content.grid(row=3, column=0, sticky="nsew", padx=20, pady=(0, 20))
        content.grid_columnconfigure((0, 1), weight=1)
        content.grid_rowconfigure(1, weight=1)

        self._build_summary_cards(content)
        self._build_charts_and_tables(content)

    def _build_summary_cards(self, parent):
        summary_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        summary_frame.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=16)
        summary_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        summary = self.service.get_finance_summary()
        stats = [
            ("Total prestado", summary["total_loans"]),
            ("Total ingresos", summary["total_income"]),
            ("Gastos totales", summary["total_expenses"]),
            ("Resultado neto", summary["net_result"]),
        ]

        for index, (label, value) in enumerate(stats):
            card = ctk.CTkFrame(summary_frame, corner_radius=12, fg_color="#eef2ff")
            card.grid(row=0, column=index, padx=8, pady=8, sticky="nsew")
            ctk.CTkLabel(card, text=label, font=ctk.CTkFont(size=14, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=12, pady=(12, 6))
            ctk.CTkLabel(card, text=f"{value:.2f}" if isinstance(value, float) else value, font=ctk.CTkFont(size=26, weight="bold"), anchor="w").grid(row=1, column=0, sticky="w", padx=12, pady=(0, 12))

    def _build_charts_and_tables(self, parent):
        chart_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        chart_frame.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=16)
        chart_frame.grid_rowconfigure(1, weight=1)
        chart_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(chart_frame, text="Pagos por préstamo", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self._build_payments_chart(chart_frame)

        table_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        table_frame.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=16)
        table_frame.grid_rowconfigure(1, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(table_frame, text="Panel de datos", font=ctk.CTkFont(size=18, weight="bold"), anchor="w").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self._build_detail_panel(table_frame)

    def _build_payments_chart(self, parent):
        payments = self.service.get_payments()[:10]
        labels = [p["prestamo"] for p in payments]
        values = [p["monto"] for p in payments]
        figure = Figure(figsize=(6, 3), dpi=100)
        axis = figure.add_subplot(111)
        bars = axis.bar(labels, values, color="#2563eb")
        axis.set_title("Pagos recientes por préstamo")
        axis.set_ylabel("Monto")
        axis.tick_params(axis="x", rotation=45)
        axis.grid(axis="y", linestyle="--", alpha=0.4)

        canvas = FigureCanvasTkAgg(figure, master=parent)
        canvas.draw()
        canvas.get_tk_widget().grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))

        def on_click(event):
            for index, bar in enumerate(bars):
                if bar.contains(event)[0]:
                    self._animate_bar(bar, bars)
                    payment = payments[index]
                    messagebox.showinfo(
                        "Detalle de pago",
                        f"Préstamo: {payment['prestamo']}\nCliente: {payment['cliente']}\nMonto: {payment['monto']:.2f}\nMétodo: {payment['metodo']}",
                    )
                    break

        canvas.mpl_connect("button_press_event", on_click)

    def _animate_bar(self, selected_bar, bars):
        for bar in bars:
            bar.set_color("#93c5fd")
        selected_bar.set_color("#1d4ed8")
        if selected_bar.figure:
            selected_bar.figure.canvas.draw_idle()

    def _build_detail_panel(self, parent):
        tabview = ctk.CTkTabview(parent)
        tabview.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        tabview.add("Pagos")
        tabview.add("Finanzas")
        tabview.add("Carteras")
        tabview.add("Matrices")
        tabview.set("Pagos")

        self._render_tab_content(tabview.tab("Pagos"), self.service.get_payments(), ["fecha", "prestamo", "cliente", "monto", "metodo"])
        self._render_tab_content(tabview.tab("Finanzas"), [self.service.get_finance_summary()], ["total_loans", "total_income", "total_expenses", "net_result", "outstanding", "total_clients"])
        self._render_tab_content(tabview.tab("Carteras"), self.service.get_wallets(), ["cliente", "documento", "monto_total", "estado"])
        self._render_tab_content(tabview.tab("Matrices"), self.service.get_matrix_payments(), ["prestamo", "cliente", "total"])

    def _render_tab_content(self, parent, data, fields):
        table = ctk.CTkTextbox(parent, width=1, height=220)
        table.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        table.configure(state="normal")
        if isinstance(data, dict):
            rows = [data]
        else:
            rows = data
        if not rows:
            table.insert("end", "No hay datos disponibles.")
        else:
            header_text = " | ".join(field.title().replace("_", " ") for field in fields)
            table.insert("end", header_text + "\n")
            table.insert("end", "-" * len(header_text) + "\n")
            for row in rows[:20]:
                line = " | ".join(str(row.get(field, "")) for field in fields)
                table.insert("end", line + "\n")
        table.configure(state="disabled")

    def _on_export_excel(self):
        save_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Guardar reporte Excel",
        )
        if not save_path:
            return
        try:
            self.service.export_to_excel(save_path)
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
            self.service.export_to_pdf(save_path)
            messagebox.showinfo("Exportado", f"Reporte exportado a PDF en:\n{save_path}")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo exportar a PDF. {exc}")
