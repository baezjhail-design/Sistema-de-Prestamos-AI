import customtkinter as ctk
from tkinter import messagebox
from styles.theme import THEME
from components.buttons import PrimaryButton, SecondaryButton


class ModernSegmentedControl(ctk.CTkFrame):
    """
    Control de pestaña estilo "segmented control" moderno con transición animada.
    Similar a iOS SegmentedControl o Material Design Chip Selection.
    """
    def __init__(self, master, values, command=None, **kwargs):
        super().__init__(master, **kwargs)
        self.values = values
        self.command = command
        self.selected_index = 0
        self.buttons = []
        
        # Crear botones para cada valor
        for i, value in enumerate(values):
            btn = ctk.CTkButton(
                self,
                text=value,
                command=lambda idx=i: self._select_tab(idx),
                fg_color=THEME["CARD_BG"],
                text_color=THEME["TEXT_SECONDARY"],
                hover_color=THEME["ACCENT_LIGHT"],
                border_width=0,
                height=38,
            )
            btn.grid(row=0, column=i, padx=2, pady=0, sticky="ew")
            self.buttons.append(btn)
            self.grid_columnconfigure(i, weight=1)
        
        # Barra indicadora debajo del tab activo
        self.indicator = ctk.CTkFrame(
            self,
            height=3,
            fg_color=THEME["PRIMARY"],
            corner_radius=1.5,
        )
        self.indicator.grid(row=1, column=0, sticky="ew", padx=2, pady=(2, 0))
        
        # Establecer estado inicial sin ejecutar callback todavía
        self._apply_selected_state(0)
    
    def _apply_selected_state(self, index):
        """Aplicar el estado visual de la pestaña seleccionada sin ejecutar callback."""
        self.selected_index = index
        
        for i, btn in enumerate(self.buttons):
            if i == index:
                btn.configure(
                    text_color=THEME["PRIMARY"],
                    font=ctk.CTkFont(size=13, weight="bold"),
                )
            else:
                btn.configure(
                    text_color=THEME["TEXT_SECONDARY"],
                    font=ctk.CTkFont(size=13, weight="normal"),
                )
        
        self.grid_columnconfigure(index, weight=1)
        self.indicator.grid(row=1, column=index, sticky="ew", padx=2, pady=(2, 0))

    def _select_tab(self, index):
        """Cambiar la pestaña seleccionada con animación."""
        self._apply_selected_state(index)
        
        if self.command:
            self.command(index)
    
    def get(self):
        """Retornar el valor seleccionado."""
        return self.values[self.selected_index]
    
    def set(self, value):
        """Establecer valor seleccionado."""
        try:
            index = self.values.index(value)
            self._select_tab(index)
        except ValueError:
            pass


class ModernEntry(ctk.CTkEntry):
    """
    Campo de entrada modernizado con:
    - Bordes redondeados (14px)
    - Fondo gris claro
    - Borde sutil gris
    - Brillo azul al enfocar
    """
    def __init__(self, master, placeholder_text="", icon_char="", **kwargs):
        super().__init__(
            master,
            placeholder_text=placeholder_text,
            border_width=1.5,
            border_color=THEME["INPUT_BORDER"],
            fg_color=THEME["INPUT_BG"],
            text_color=THEME["TEXT_PRIMARY"],
            placeholder_text_color=THEME["TEXT_MUTED"],
            corner_radius=THEME["BORDER_RADIUS"],
            height=40,
            **kwargs
        )
        self.icon_char = icon_char
        self._focused = False
        
        # Bind para efectos de foco
        self.bind("<FocusIn>", self._on_focus_in)
        self.bind("<FocusOut>", self._on_focus_out)
    
    def _on_focus_in(self, event=None):
        """Aplicar estilo de foco."""
        if not self._focused:
            self._focused = True
            self.configure(
                border_color=THEME["PRIMARY"],
                border_width=2,
            )
    
    def _on_focus_out(self, event=None):
        """Remover estilo de foco."""
        if self._focused:
            self._focused = False
            self.configure(
                border_color=THEME["INPUT_BORDER"],
                border_width=1.5,
            )


class LoginView(ctk.CTkFrame):
    """
    Panel de login modernizado con:
    - Segmented control para pestañas
    - Campos de entrada con bordes redondeados
    - Botones con gradientes y efectos hover
    - Diseño limpio con espaciado generoso
    - Paleta de colores PrestaFast
    """
    def __init__(self, master, login_callback, register_callback, confirm_callback, config, remembered_user=None):
        super().__init__(master)
        self.login_callback = login_callback
        self.register_callback = register_callback
        self.confirm_callback = confirm_callback
        self.config = config
        self.remembered_user = remembered_user
        self._build_ui()

    def _build_ui(self):
        """Construir la interfaz de login modernizada."""
        self.grid(row=0, column=0, sticky="nsew")
        
        # Configurar ventana principal
        self.master.title(self.config.get("app_name", "PrestaFast"))
        self.master.geometry("1000x620")
        self.master.minsize(1000, 620)
        self.master.grid_rowconfigure(0, weight=1)
        self.master.grid_columnconfigure(0, weight=1)

        # Configurar grid principal (2 columnas)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ==================== PANEL IZQUIERDO ====================
        left_frame = ctk.CTkFrame(
            self,
            corner_radius=THEME["BORDER_RADIUS_LG"],
            fg_color=THEME["PRIMARY"],
        )
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(20, 10), pady=20)
        left_frame.grid_rowconfigure(0, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        # Logo PrestaFast (gran título)
        logo_label = ctk.CTkLabel(
            left_frame,
            text="⚡ PrestaFast",
            text_color="white",
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["title"], weight="bold"),
            anchor="w",
        )
        logo_label.grid(row=0, column=0, sticky="w", pady=(60, 20), padx=32)

        # Subtítulo/Descripción
        subtitle = ctk.CTkLabel(
            left_frame,
            text="Gestión rápida y segura\nde préstamos y finanzas",
            text_color="#e0e7ff",
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["h1"], weight="normal"),
            anchor="w",
            wraplength=300,
        )
        subtitle.grid(row=1, column=0, sticky="w", padx=32, pady=(0, 10))

        # Texto descriptivo adicional
        description = ctk.CTkLabel(
            left_frame,
            text="Acceso seguro a tu cuenta de control de préstamos, clientes y flujo financiero en tiempo real.",
            text_color="#cbd5e1",
            font=ctk.CTkFont(size=THEME["FONT_SIZES"]["small"]),
            anchor="w",
            wraplength=300,
        )
        description.grid(row=2, column=0, sticky="w", padx=32, pady=(0, 40))

        # ==================== PANEL DERECHO ====================
        right_frame = ctk.CTkFrame(
            self,
            corner_radius=THEME["BORDER_RADIUS_LG"],
            fg_color=THEME["CARD_BG"],
        )
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 20), pady=20)
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        # Contenedor para el contenido de las pestañas
        self.content_frame = ctk.CTkFrame(right_frame, fg_color=None)
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=24, pady=20)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        # Crear frames para cada pestaña
        self.login_tab_frame = ctk.CTkFrame(self.content_frame, fg_color=None)
        self.login_tab_frame.grid(row=0, column=0, sticky="nsew")
        self.login_tab_frame.grid_columnconfigure(0, weight=1)

        self.register_tab_frame = ctk.CTkFrame(self.content_frame, fg_color=None)
        self.register_tab_frame.grid(row=0, column=0, sticky="nsew")
        self.register_tab_frame.grid_columnconfigure(0, weight=1)

        self.confirm_tab_frame = ctk.CTkFrame(self.content_frame, fg_color=None)
        self.confirm_tab_frame.grid(row=0, column=0, sticky="nsew")
        self.confirm_tab_frame.grid_columnconfigure(0, weight=1)

        # Construir contenido de cada pestaña
        self._build_login_tab(self.login_tab_frame)
        self._build_register_tab(self.register_tab_frame)
        self._build_confirm_tab(self.confirm_tab_frame)

        # ========== SEGMENTED CONTROL (Pestañas) ==========
        tab_names = ["Iniciar sesión", "Registrarse", "Confirmar correo"]
        self.tab_control = ModernSegmentedControl(
            right_frame,
            values=tab_names,
            command=self._on_tab_changed,
            fg_color=THEME["BG_LIGHT"],
        )
        self.tab_control.grid(row=0, column=0, sticky="ew", padx=24, pady=(20, 0))

        # Mostrar primera pestaña
        self._on_tab_changed(0)

    def _on_tab_changed(self, index):
        """Cambiar la pestaña visible."""
        frames = [
            self.login_tab_frame,
            self.register_tab_frame,
            self.confirm_tab_frame,
        ]
        
        for frame in frames:
            frame.tkraise()
        
        frames[index].tkraise()

    def _build_login_tab(self, parent):
        """Construir pestaña de iniciar sesión."""
        parent.grid_columnconfigure(0, weight=1)

        # Espaciador superior
        ctk.CTkLabel(parent, text="", fg_color=None).grid(row=0, column=0, pady=10)

        # Campo Usuario
        ctk.CTkLabel(
            parent,
            text="Usuario",
            text_color=THEME["TEXT_PRIMARY"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=0, pady=(0, 6))

        self.username_entry = ModernEntry(
            parent,
            placeholder_text="Ingresa tu usuario",
        )
        self.username_entry.grid(row=2, column=0, sticky="ew", pady=(0, 16))

        if self.remembered_user:
            self.username_entry.insert(0, self.remembered_user)

        # Campo Contraseña
        ctk.CTkLabel(
            parent,
            text="Contraseña",
            text_color=THEME["TEXT_PRIMARY"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=3, column=0, sticky="w", padx=0, pady=(0, 6))

        self.password_entry = ModernEntry(
            parent,
            placeholder_text="Ingresa tu contraseña",
            show="*",
        )
        self.password_entry.grid(row=4, column=0, sticky="ew", pady=(0, 12))

        # Checkboxes: Mostrar contraseña y Recordar usuario
        checkbox_frame = ctk.CTkFrame(parent, fg_color=None)
        checkbox_frame.grid(row=5, column=0, sticky="ew", pady=(0, 20))
        checkbox_frame.grid_columnconfigure(0, weight=1)
        checkbox_frame.grid_columnconfigure(1, weight=1)

        self.show_password_var = ctk.BooleanVar(value=False)
        self.show_password_checkbox = ctk.CTkCheckBox(
            checkbox_frame,
            text="Mostrar contraseña",
            variable=self.show_password_var,
            command=self._toggle_password_visibility,
            text_color=THEME["TEXT_SECONDARY"],
            checkmark_color="white",
            border_color=THEME["INPUT_BORDER"],
            fg_color=THEME["PRIMARY"],
        )
        self.show_password_checkbox.grid(row=0, column=0, sticky="w")

        self.remember_var = ctk.BooleanVar(value=False)
        self.remember_checkbox = ctk.CTkCheckBox(
            checkbox_frame,
            text="Recordar usuario",
            variable=self.remember_var,
            text_color=THEME["TEXT_SECONDARY"],
            checkmark_color="white",
            border_color=THEME["INPUT_BORDER"],
            fg_color=THEME["PRIMARY"],
        )
        self.remember_checkbox.grid(row=0, column=1, sticky="e")

        # Botón Iniciar sesión (con efecto degradado)
        self.login_button = ctk.CTkButton(
            parent,
            text="Iniciar sesión",
            command=self._on_login,
            fg_color=THEME["PRIMARY"],
            hover_color=THEME["BUTTON_HOVER"],
            text_color="white",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            corner_radius=THEME["BORDER_RADIUS"],
            border_width=0,
        )
        self.login_button.grid(row=6, column=0, sticky="ew", pady=12)

        # Enlace "¿Olvidaste tu contraseña?" (sin fondo de botón)
        self.forgot_password_button = ctk.CTkButton(
            parent,
            text="¿Olvidaste tu contraseña?",
            command=self._on_forgot_password,
            fg_color=THEME["CARD_BG"],
            text_color=THEME["PRIMARY"],
            hover_color=THEME["ACCENT_LIGHT"],
            font=ctk.CTkFont(size=12),
            height=32,
            border_width=0,
        )
        self.forgot_password_button.grid(row=7, column=0, sticky="e", pady=(4, 0))

    def _build_register_tab(self, parent):
        """Construir pestaña de registro."""
        parent.grid_columnconfigure(0, weight=1)

        # Scroll frame para muchos campos
        scroll_frame = ctk.CTkScrollableFrame(
            parent,
            fg_color=None,
            scrollbar_button_color=THEME["INPUT_BORDER"],
        )
        scroll_frame.grid(row=0, column=0, sticky="nsew")
        scroll_frame.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        labels = [
            ("Usuario", "Usuario"),
            ("Contraseña", "Contraseña"),
            ("Confirmar contraseña", "Confirmar contraseña"),
            ("Correo electrónico", "tu@email.com"),
            ("Teléfono", "+1 (555) 000-0000"),
            ("Edad", "25"),
            ("Empresa", "Mi Empresa"),
            ("Nombre completo", "Juan Pérez"),
        ]

        self.register_entries = {}
        for index, (label, placeholder) in enumerate(labels):
            # Label
            ctk.CTkLabel(
                scroll_frame,
                text=label,
                text_color=THEME["TEXT_PRIMARY"],
                font=ctk.CTkFont(size=12, weight="bold"),
                anchor="w",
            ).grid(row=index * 2, column=0, sticky="w", padx=0, pady=(12, 4))

            # Entry field
            entry = ModernEntry(scroll_frame, placeholder_text=placeholder)
            if "Contraseña" in label:
                entry.configure(show="*")
            entry.grid(row=index * 2 + 1, column=0, sticky="ew", padx=0, pady=(0, 8))
            self.register_entries[label] = entry

        # Botón Registrarse
        register_button = ctk.CTkButton(
            scroll_frame,
            text="Registrarse",
            command=self._on_register,
            fg_color=THEME["PRIMARY"],
            hover_color=THEME["BUTTON_HOVER"],
            text_color="white",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            corner_radius=THEME["BORDER_RADIUS"],
            border_width=0,
        )
        register_button.grid(
            row=len(labels) * 2,
            column=0,
            sticky="ew",
            pady=20,
        )

    def _build_confirm_tab(self, parent):
        """Construir pestaña de confirmación de correo."""
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        # Centrar contenido
        content_frame = ctk.CTkFrame(parent, fg_color=None)
        content_frame.grid(row=0, column=0, sticky="nsew")
        content_frame.grid_columnconfigure(0, weight=1)

        # Espaciador
        ctk.CTkLabel(content_frame, text="", fg_color=None).grid(row=0, column=0, pady=20)

        # Campo Usuario/Email
        ctk.CTkLabel(
            content_frame,
            text="Usuario o correo",
            text_color=THEME["TEXT_PRIMARY"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=1, column=0, sticky="w", padx=0, pady=(0, 6))

        self.confirm_username_entry = ModernEntry(
            content_frame,
            placeholder_text="Ingresa tu usuario o email",
        )
        self.confirm_username_entry.grid(row=2, column=0, sticky="ew", pady=(0, 16))

        # Campo Código
        ctk.CTkLabel(
            content_frame,
            text="Código de confirmación",
            text_color=THEME["TEXT_PRIMARY"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).grid(row=3, column=0, sticky="w", padx=0, pady=(0, 6))

        self.confirm_code_entry = ModernEntry(
            content_frame,
            placeholder_text="Código de 6 dígitos",
        )
        self.confirm_code_entry.grid(row=4, column=0, sticky="ew", pady=(0, 24))

        # Botón Confirmar
        confirm_button = ctk.CTkButton(
            content_frame,
            text="Confirmar correo",
            command=self._on_confirm_email,
            fg_color=THEME["PRIMARY"],
            hover_color=THEME["BUTTON_HOVER"],
            text_color="white",
            font=ctk.CTkFont(size=13, weight="bold"),
            height=42,
            corner_radius=THEME["BORDER_RADIUS"],
            border_width=0,
        )
        confirm_button.grid(row=5, column=0, sticky="ew", pady=12)

        # Texto informativo
        info_label = ctk.CTkLabel(
            content_frame,
            text="Se te ha enviado un código de confirmación al correo durante el registro.",
            text_color=THEME["TEXT_SECONDARY"],
            font=ctk.CTkFont(size=11),
            anchor="w",
            wraplength=300,
        )
        info_label.grid(row=6, column=0, sticky="ew", pady=(20, 0))

    def _toggle_password_visibility(self):
        """Mostrar/ocultar contraseña."""
        self.password_entry.configure(show="" if self.show_password_var.get() else "*")

    def _on_login(self):
        """Manejar evento de login."""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showwarning("Validación", "Por favor ingresa usuario y contraseña.")
            return

        self.login_callback(username, password, remember_user=self.remember_var.get())

    def _on_register(self):
        """Manejar evento de registro."""
        username = self.register_entries["Usuario"].get().strip()
        password = self.register_entries["Contraseña"].get().strip()
        confirm_password = self.register_entries["Confirmar contraseña"].get().strip()
        email = self.register_entries["Correo electrónico"].get().strip()
        phone = self.register_entries["Teléfono"].get().strip()
        age = self.register_entries["Edad"].get().strip()
        company = self.register_entries["Empresa"].get().strip()
        full_name = self.register_entries["Nombre completo"].get().strip()

        if not username or not password or not confirm_password or not email:
            messagebox.showwarning("Validación", "Completa todos los campos obligatorios.")
            return

        if password != confirm_password:
            messagebox.showwarning("Validación", "Las contraseñas no coinciden.")
            return

        try:
            user, message = self.register_callback(
                username,
                password,
                full_name,
                age,
                phone,
                email,
                company,
            )
            messagebox.showinfo("Éxito", message)
            # Limpiar formulario
            for entry in self.register_entries.values():
                entry.delete(0, "end")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _on_confirm_email(self):
        """Manejar evento de confirmación de correo."""
        username = self.confirm_username_entry.get().strip()
        code = self.confirm_code_entry.get().strip()

        if not username or not code:
            messagebox.showwarning("Validación", "Por favor ingresa usuario/correo y código.")
            return

        try:
            user = self.confirm_callback(username, code)
            messagebox.showinfo("Éxito", f"¡Correo confirmado! Bienvenido {user.username}.")
            self.confirm_username_entry.delete(0, "end")
            self.confirm_code_entry.delete(0, "end")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _on_forgot_password(self):
        """Manejar evento de olvido de contraseña."""
        messagebox.showinfo(
            "Recuperar contraseña",
            "Función en desarrollo.\n\nPor favor contacta al administrador.",
        )
