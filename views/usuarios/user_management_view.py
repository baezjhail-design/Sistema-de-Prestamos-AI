import customtkinter as ctk
from tkinter import messagebox


class UserManagementView(ctk.CTkFrame):
    def __init__(self, master, user_controller, current_user, on_back):
        super().__init__(master)
        self.user_controller = user_controller
        self.current_user = current_user
        self.on_back = on_back
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        header_frame = ctk.CTkFrame(self, corner_radius=0)
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(
            header_frame,
            text="Administración de usuarios",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        )
        title.grid(row=0, column=0, sticky="w")

        back_button = ctk.CTkButton(
            header_frame,
            text="Volver",
            command=self.on_back,
            width=120,
        )
        back_button.grid(row=0, column=1, sticky="e")

        content_frame = ctk.CTkFrame(self, corner_radius=15)
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_rowconfigure(2, weight=1)

        form_frame = ctk.CTkFrame(content_frame, corner_radius=12, fg_color="#f2f2f7")
        form_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        form_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form_frame, text="Usuario:", anchor="w").grid(row=0, column=0, padx=16, pady=8, sticky="w")
        self.username_entry = ctk.CTkEntry(form_frame, placeholder_text="Nombre de usuario")
        self.username_entry.grid(row=0, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Contraseña:", anchor="w").grid(row=1, column=0, padx=16, pady=8, sticky="w")
        self.password_entry = ctk.CTkEntry(form_frame, placeholder_text="Contraseña", show="*")
        self.password_entry.grid(row=1, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Rol:", anchor="w").grid(row=2, column=0, padx=16, pady=8, sticky="w")
        self.role_entry = ctk.CTkEntry(form_frame, placeholder_text="Administrador / Empleado")
        self.role_entry.grid(row=2, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Nombre completo:", anchor="w").grid(row=3, column=0, padx=16, pady=8, sticky="w")
        self.full_name_entry = ctk.CTkEntry(form_frame, placeholder_text="Nombre completo")
        self.full_name_entry.grid(row=3, column=1, padx=16, pady=8, sticky="ew")

        ctk.CTkLabel(form_frame, text="Correo electrónico:", anchor="w").grid(row=4, column=0, padx=16, pady=8, sticky="w")
        self.email_entry = ctk.CTkEntry(form_frame, placeholder_text="correo@dominio.com")
        self.email_entry.grid(row=4, column=1, padx=16, pady=8, sticky="ew")

        self.create_user_button = ctk.CTkButton(
            content_frame,
            text="Crear usuario",
            command=self._create_user,
            width=180,
        )
        self.create_user_button.grid(row=1, column=0, pady=(0, 12))

        if self.current_user.role.name != "Administrador":
            self.create_user_button.configure(state="disabled")
            self.message_label = ctk.CTkLabel(
                content_frame,
                text="Solo administradores pueden crear usuarios.",
                font=ctk.CTkFont(size=12),
                text_color="#ff0000",
            )
        else:
            self.message_label = ctk.CTkLabel(content_frame, text="", font=ctk.CTkFont(size=12), text_color="#ff0000")

        self.message_label.grid(row=2, column=0, sticky="w", padx=24)

    def _create_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        role = self.role_entry.get().strip()
        full_name = self.full_name_entry.get().strip()
        email = self.email_entry.get().strip()

        if not username or not password or not role:
            messagebox.showwarning("Validación", "Por favor complete los campos obligatorios.")
            return

        try:
            self.user_controller.create_user(
                self.current_user,
                username,
                password,
                role,
                full_name or None,
                email or None,
            )
            messagebox.showinfo("Usuario creado", "El usuario se ha creado correctamente.")
            self.username_entry.delete(0, "end")
            self.password_entry.delete(0, "end")
            self.role_entry.delete(0, "end")
            self.full_name_entry.delete(0, "end")
            self.email_entry.delete(0, "end")
        except PermissionError as exc:
            messagebox.showerror("Permiso denegado", str(exc))
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
