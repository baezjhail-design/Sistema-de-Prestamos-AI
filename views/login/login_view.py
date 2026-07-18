import customtkinter as ctk
from tkinter import messagebox


class LoginView(ctk.CTkFrame):
    def __init__(self, master, login_callback, config):
        super().__init__(master)
        self.login_callback = login_callback
        self.config = config
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.master.title(self.config.get("app_name", "Sistema de Préstamos"))
        self.master.geometry("860x520")
        self.master.minsize(860, 520)
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        left_frame = ctk.CTkFrame(self, corner_radius=0)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=20)
        left_frame.grid_rowconfigure(0, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        right_frame = ctk.CTkFrame(self, corner_radius=0)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        logo_label = ctk.CTkLabel(
            left_frame,
            text=self.config.get("app_name", "Sistema de Préstamos"),
            font=ctk.CTkFont(size=28, weight="bold"),
            anchor="w",
        )
        logo_label.grid(row=0, column=0, sticky="w", pady=(50, 10))

        subtitle = ctk.CTkLabel(
            left_frame,
            text="Bienvenido al panel administrativo",
            font=ctk.CTkFont(size=16),
            anchor="w",
            wraplength=320,
        )
        subtitle.grid(row=1, column=0, sticky="w")

        self.username_entry = ctk.CTkEntry(right_frame, placeholder_text="Usuario")
        self.username_entry.grid(row=0, column=0, sticky="ew", pady=(100, 10), padx=20)

        self.password_entry = ctk.CTkEntry(right_frame, placeholder_text="Contraseña", show="*")
        self.password_entry.grid(row=1, column=0, sticky="ew", pady=10, padx=20)

        self.show_password_var = ctk.BooleanVar(value=False)
        self.show_password_checkbox = ctk.CTkCheckBox(
            right_frame,
            text="Mostrar contraseña",
            variable=self.show_password_var,
            command=self._toggle_password_visibility,
        )
        self.show_password_checkbox.grid(row=2, column=0, sticky="w", padx=20, pady=(0, 15))

        self.remember_var = ctk.BooleanVar(value=False)
        self.remember_checkbox = ctk.CTkCheckBox(
            right_frame,
            text="Recordar usuario",
            variable=self.remember_var,
        )
        self.remember_checkbox.grid(row=3, column=0, sticky="w", padx=20, pady=(0, 25))

        self.login_button = ctk.CTkButton(
            right_frame,
            text="Iniciar sesión",
            command=self._on_login,
            width=220,
        )
        self.login_button.grid(row=4, column=0, pady=10, padx=20)

    def _toggle_password_visibility(self):
        self.password_entry.configure(show="" if self.show_password_var.get() else "*")

    def _on_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Validación", "Por favor ingrese usuario y contraseña.")
            return

        self.login_callback(username, password)
