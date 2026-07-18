import os
import customtkinter as ctk
from pathlib import Path
from tkinter import filedialog, messagebox
from components.navbar import Navbar
from controllers.configuration_controller import ConfigurationController
from services.extended_auth_service import ExtendedAuthService
from database.database import SessionLocal


class ConfiguracionView(ctk.CTkFrame):
    def __init__(self, master, on_back, logout_callback, current_user):
        super().__init__(master)
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.current_user = current_user
        self.session = SessionLocal()
        self.controller = ConfigurationController(self.session)
        self.auth_service = ExtendedAuthService(self.session)
        self.project_root = Path(__file__).resolve().parents[2]
        self._build_ui()

    def _build_ui(self):
        self.grid(row=0, column=0, sticky="nsew")
        self.grid_rowconfigure(3, weight=1)
        self.grid_columnconfigure(0, weight=1)

        navbar = Navbar(
            self,
            title="Configuración",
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
            text="Gestión de cuenta y empresa",
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="w",
        )
        header.grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))

        self._build_company_section(content)
        self._build_password_section(content)
        self._build_history_section(content)
        self._build_backup_section(content)
        self._build_delete_section(content)
        self._load_configuration()

    def _build_company_section(self, parent):
        company_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        company_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=16, pady=12)
        company_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(company_frame, text="Configuración de empresa", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(company_frame, text="Nombre de la empresa:").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.company_name_entry = ctk.CTkEntry(company_frame)
        self.company_name_entry.grid(row=1, column=1, sticky="ew", padx=16, pady=6)

        ctk.CTkLabel(company_frame, text="Correo de la empresa:").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.company_email_entry = ctk.CTkEntry(company_frame)
        self.company_email_entry.grid(row=2, column=1, sticky="ew", padx=16, pady=6)

        ctk.CTkLabel(company_frame, text="Moneda:").grid(row=3, column=0, sticky="w", padx=16, pady=6)
        self.company_currency_option = ctk.CTkOptionMenu(company_frame, values=["USD", "EUR"], dynamic_resizing=False)
        self.company_currency_option.set("USD")
        self.company_currency_option.grid(row=3, column=1, sticky="ew", padx=16, pady=6)

        save_button = ctk.CTkButton(company_frame, text="Guardar configuración de empresa", command=self._on_save_company_configuration)
        save_button.grid(row=4, column=0, columnspan=2, pady=16, padx=16, sticky="ew")

    def _build_password_section(self, parent):
        password_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        password_frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=12)
        password_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(password_frame, text="Cambiar contraseña", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(password_frame, text="Contraseña actual:").grid(row=1, column=0, sticky="w", padx=16, pady=6)
        self.current_password_entry = ctk.CTkEntry(password_frame, show="*")
        self.current_password_entry.grid(row=1, column=1, sticky="ew", padx=16, pady=6)

        ctk.CTkLabel(password_frame, text="Nueva contraseña:").grid(row=2, column=0, sticky="w", padx=16, pady=6)
        self.new_password_entry = ctk.CTkEntry(password_frame, show="*")
        self.new_password_entry.grid(row=2, column=1, sticky="ew", padx=16, pady=6)

        ctk.CTkLabel(password_frame, text="Confirmar contraseña:").grid(row=3, column=0, sticky="w", padx=16, pady=6)
        self.confirm_password_entry = ctk.CTkEntry(password_frame, show="*")
        self.confirm_password_entry.grid(row=3, column=1, sticky="ew", padx=16, pady=6)

        change_button = ctk.CTkButton(password_frame, text="Actualizar contraseña", command=self._on_change_password)
        change_button.grid(row=4, column=0, columnspan=2, pady=16, padx=16)

    def _build_history_section(self, parent):
        history_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        history_frame.grid(row=1, column=1, sticky="nsew", padx=16, pady=12)
        history_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(history_frame, text="Historial personal", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        self.history_list = ctk.CTkTextbox(history_frame, width=1, height=220)
        self.history_list.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 16))
        self.history_list.configure(state="disabled")

        self._load_history()

    def _build_backup_section(self, parent):
        backup_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#ffffff")
        backup_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", padx=16, pady=12)
        backup_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(backup_frame, text="Copias de seguridad", font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(backup_frame, text="Guarda un archivo de respaldo de la base de datos en tu equipo.").grid(row=1, column=0, sticky="w", padx=16, pady=(0, 12))

        buttons_row = ctk.CTkFrame(backup_frame, fg_color="#f8fafc", corner_radius=12)
        buttons_row.grid(row=2, column=0, pady=(0, 16), padx=16, sticky="ew")
        buttons_row.grid_columnconfigure((0, 1, 2), weight=1)

        local_button = ctk.CTkButton(buttons_row, text="Backup local", command=self._on_create_backup_local)
        local_button.grid(row=0, column=0, padx=8, pady=8, sticky="ew")
        onedrive_button = ctk.CTkButton(buttons_row, text="Backup OneDrive", command=self._on_create_backup_onedrive)
        onedrive_button.grid(row=0, column=1, padx=8, pady=8, sticky="ew")
        usb_button = ctk.CTkButton(buttons_row, text="Backup USB", command=self._on_create_backup_usb)
        usb_button.grid(row=0, column=2, padx=8, pady=8, sticky="ew")

    def _build_delete_section(self, parent):
        delete_frame = ctk.CTkFrame(parent, corner_radius=12, fg_color="#fee2e2")
        delete_frame.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=16, pady=12)
        delete_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(delete_frame, text="Eliminar cuenta", font=ctk.CTkFont(size=18, weight="bold"), text_color="#b91c1c").grid(row=0, column=0, sticky="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(delete_frame, text="Eliminar tu cuenta eliminará todos tus datos de acceso.", text_color="#991b1b").grid(row=1, column=0, sticky="w", padx=16, pady=(0, 12))
        delete_button = ctk.CTkButton(delete_frame, text="Eliminar cuenta", fg_color="#b91c1c", hover_color="#991b1b", command=self._on_delete_account)
        delete_button.grid(row=2, column=0, pady=(0, 16), padx=16, sticky="w")

    def _load_configuration(self):
        configuration = self.controller.get_configuration()
        if not configuration:
            return

        self.company_name_entry.delete(0, "end")
        self.company_name_entry.insert(0, configuration.company_name or "")
        self.company_email_entry.delete(0, "end")
        self.company_email_entry.insert(0, configuration.email or "")
        self.company_currency_option.set(configuration.currency or "USD")

    def _load_history(self):
        history = self.controller.get_user_history(self.current_user.id)
        self.history_list.configure(state="normal")
        self.history_list.delete("1.0", "end")
        for item in history:
            self.history_list.insert("end", f"{item['fecha']} - {item['evento']}\n")
        self.history_list.configure(state="disabled")

    def _on_save_company_configuration(self):
        company_name = self.company_name_entry.get().strip()
        company_email = self.company_email_entry.get().strip()
        currency = self.company_currency_option.get().strip().upper()

        if company_email and "@" not in company_email:
            messagebox.showwarning("Validación", "Ingresa un correo válido para la empresa.")
            return

        if currency not in {"USD", "EUR"}:
            messagebox.showwarning("Validación", "Selecciona una moneda válida: USD o EUR.")
            return

        try:
            self.controller.update_configuration({
                "company_name": company_name,
                "email": company_email,
                "currency": currency,
            })
            messagebox.showinfo("Guardado", "La configuración de empresa se ha actualizado correctamente.")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo guardar la configuración. {exc}")

    def _on_change_password(self):
        current_password = self.current_password_entry.get().strip()
        new_password = self.new_password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()

        if new_password != confirm_password:
            messagebox.showwarning("Validación", "Las contraseñas nuevas no coinciden.")
            return

        try:
            self.controller.change_password(self.current_user.id, current_password, new_password, self.auth_service)
            messagebox.showinfo("Éxito", "Contraseña actualizada correctamente.")
            self.current_password_entry.delete(0, "end")
            self.new_password_entry.delete(0, "end")
            self.confirm_password_entry.delete(0, "end")
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))

    def _create_backup(self, destination_folder):
        db_path = self.project_root / "database" / "sistema_prestamos.db"
        try:
            backup_path = self.controller.create_backup(str(destination_folder), str(db_path))
            messagebox.showinfo("Backup creado", f"Copia de seguridad guardada en:\n{backup_path}")
        except Exception as exc:
            messagebox.showerror("Error", f"No se pudo crear la copia de seguridad. {exc}")

    def _on_create_backup_local(self):
        destination = filedialog.askdirectory(title="Selecciona carpeta para backup local")
        if not destination:
            return
        self._create_backup(destination)

    def _on_create_backup_onedrive(self):
        onedrive_folder = self._find_onedrive_folder()
        if not onedrive_folder:
            messagebox.showwarning(
                "OneDrive no encontrado",
                "No se pudo detectar OneDrive automáticamente. Selecciona la carpeta manualmente."
            )
            destination = filedialog.askdirectory(title="Selecciona la carpeta de OneDrive")
            if not destination:
                return
            onedrive_folder = destination

        self._create_backup(onedrive_folder)

    def _on_create_backup_usb(self):
        destination = filedialog.askdirectory(title="Selecciona la carpeta del dispositivo USB")
        if not destination:
            return
        self._create_backup(destination)

    def _find_onedrive_folder(self):
        onedrive_path = os.environ.get("OneDrive") or os.environ.get("ONEDRIVE")
        if onedrive_path and Path(onedrive_path).exists():
            return onedrive_path

        fallback = Path.home() / "OneDrive"
        if fallback.exists():
            return str(fallback)

        return None

    def _on_delete_account(self):
        answer = messagebox.askyesno("Confirmar eliminación", "¿Estás seguro de que deseas eliminar tu cuenta? Esta acción es irreversible.")
        if not answer:
            return

        try:
            self.controller.delete_account(self.current_user.id)
            messagebox.showinfo("Cuenta eliminada", "Tu cuenta ha sido eliminada correctamente.")
            self.logout_callback()
        except ValueError as exc:
            messagebox.showerror("Error", str(exc))
