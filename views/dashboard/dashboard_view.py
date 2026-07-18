import customtkinter as ctk
from tkinter import messagebox


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, config, navigate_callback=None, logout_callback=None):
        super().__init__(master)
        self.config = config
        self.navigate_callback = navigate_callback
        self.logout_callback = logout_callback
        self._build_ui()

    def _navigate(self, section_name: str):
        if self.navigate_callback:
            self.navigate_callback(section_name)
        else:
            messagebox.showinfo("Navegar a sección", f"Navegando a {section_name}...")

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(self, corner_radius=0, fg_color="#1f2937")
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(0, weight=0)
        sidebar.grid_rowconfigure(1, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        logo_label = ctk.CTkLabel(
            sidebar,
            text=self.config.get("app_name", "Sistema de Préstamos"),
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="white",
            anchor="w",
            padx=20,
        )
        logo_label.grid(row=0, column=0, sticky="ew", pady=(20, 20), padx=10)

        menu_frame = ctk.CTkFrame(sidebar, fg_color="#111827", corner_radius=12)
        menu_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        menu_frame.grid_columnconfigure(0, weight=1)

        sections = [
            "Dashboard",
            "Clientes",
            "Préstamos",
            "Pagos",
            "Usuarios",
            "Finanzas",
            "Reportes",
            "Configuración",
        ]

        for index, section in enumerate(sections):
            button = ctk.CTkButton(
                menu_frame,
                text=section,
                fg_color="#1f2937",
                hover_color="#374151",
                text_color="white",
                command=lambda s=section: self._navigate(s),
                anchor="w",
                width=200,
            )
            button.grid(row=index, column=0, sticky="ew", padx=10, pady=6)

        main_area = ctk.CTkFrame(self, corner_radius=15)
        main_area.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        main_area.grid_rowconfigure(0, weight=0)
        main_area.grid_rowconfigure(1, weight=1)
        main_area.grid_columnconfigure(0, weight=1)

        top_bar = ctk.CTkFrame(main_area, corner_radius=10)
        top_bar.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        top_bar.grid_columnconfigure(0, weight=1)
        top_bar.grid_columnconfigure(1, weight=0)
        top_bar.grid_columnconfigure(2, weight=0)

        title = ctk.CTkLabel(
            top_bar,
            text="Dashboard",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        if self.navigate_callback:
            manage_users_button = ctk.CTkButton(
                top_bar,
                text="Usuarios",
                command=lambda: self.navigate_callback("Usuarios"),
                width=120,
            )
            manage_users_button.grid(row=0, column=1, padx=8)

        if self.logout_callback:
            logout_button = ctk.CTkButton(
                top_bar,
                text="Cerrar sesión",
                command=self.logout_callback,
                width=120,
            )
            logout_button.grid(row=0, column=2, padx=8)

        summary_frame = ctk.CTkFrame(main_area, corner_radius=12)
        summary_frame.grid(row=1, column=0, sticky="nsew")
        summary_frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="col")

        for index, label_text in enumerate([
            "Clientes registrados",
            "Préstamos activos",
            "Pagos pendientes",
            "Monto total prestado",
        ]):
            card = ctk.CTkFrame(summary_frame, corner_radius=12, fg_color="#f2f2f7")
            card.grid(row=0, column=index, padx=8, pady=8, sticky="nsew")
            card.grid_rowconfigure(0, weight=1)
            card.grid_rowconfigure(1, weight=1)

            title_label = ctk.CTkLabel(card, text=label_text, font=ctk.CTkFont(size=14))
            title_label.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="w")
            value_label = ctk.CTkLabel(card, text="0", font=ctk.CTkFont(size=32, weight="bold"))
            value_label.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="w")
