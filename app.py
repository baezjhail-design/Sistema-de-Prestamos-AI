import json
from pathlib import Path
import customtkinter as ctk
from tkinter import messagebox
from database.database import SessionLocal
from database.migrations import apply_migrations
from database.seed import seed_data
from Login.login_controller import LoginController
from Login.login_view import LoginView
from Dashboard.dashboard_view import DashboardView
from utils.session_utils import load_remembered_user, save_remembered_user, clear_remembered_user


class PrestaFastApp(ctk.CTk):
    """
    Aplicación principal de PrestaFast - Sistema de gestión de préstamos moderno.
    Basado en CustomTkinter con interfaz moderna y paleta de colores PrestaFast.
    """
    def __init__(self):
        super().__init__()
        self._load_config()
        ctk.set_appearance_mode(self.config.get("theme", "light"))
        ctk.set_default_color_theme("blue")

        self.session = SessionLocal()
        apply_migrations()
        seed_data()

        self.login_controller = LoginController()
        self.current_user = None
        self.current_view = None

        remembered_user = load_remembered_user()
        self.current_view = LoginView(
            self,
            login_callback=self._handle_login,
            register_callback=self.login_controller.register_user,
            confirm_callback=self.login_controller.confirm_email,
            config=self.config,
            remembered_user=remembered_user,
        )

    def _load_config(self):
        config_path = Path(__file__).resolve().parent / "config.json"
        with open(config_path, "r", encoding="utf-8") as config_file:
            self.config = json.load(config_file)

    def _destroy_current_view(self):
        if self.current_view:
            self.current_view.destroy()
            self.current_view = None

    def _handle_login(self, username: str, password: str, remember_user: bool = False):
        try:
            user = self.login_controller.authenticate(username, password)
        except ValueError as exc:
            messagebox.showerror("Error de inicio de sesión", str(exc))
            return

        self.current_user = user
        if remember_user:
            save_remembered_user(username)
        else:
            clear_remembered_user()

        self._show_dashboard()

    def _show_dashboard(self):
        self._destroy_current_view()
        from Dashboard.dashboard_view import DashboardView

        self.current_view = DashboardView(
            self,
            config=self.config,
            navigate_callback=self._navigate_to_section,
            logout_callback=self._logout,
        )

    def _navigate_to_section(self, section_name: str):
        if section_name == "Dashboard":
            self._show_dashboard()
            return

        if section_name == "Usuarios":
            self._show_user_management()
            return

        view_map = {
            "Clientes": [("views.clientes.clientes_view", "ClientesView")],
            "Préstamos": [("views.prestamos.prestamos_view", "PrestamosView")],
            "Pagos": [("views.pagos.pagos_view", "PagosView")],
            "Finanzas": [
                ("Finance.finance_view", "FinanzasView"),
                ("views.finanzas.finanzas_view", "FinanzasView"),
            ],
            "Evaluación": [("views.evaluacion.evaluacion_view", "EvaluacionView")],
            "Calendario": [("views.calendar.calendar_view", "CalendarView")],
            "Chatbot": [("views.chatbot.chatbot_view", "ChatbotView")],
            "Reportes": [("views.reportes.reportes_view", "ReportesView")],
            "Configuración": [("views.configuracion.configuracion_view", "ConfiguracionView")],
        }

        if section_name in view_map:
            view_class = None
            import_error = None
            selected_class_name = None
            for module_name, class_name in view_map[section_name]:
                try:
                    module = __import__(module_name, fromlist=[class_name])
                    view_class = getattr(module, class_name)
                    selected_class_name = class_name
                    break
                except Exception as exc:
                    import_error = exc

            if view_class is None:
                messagebox.showerror(
                    "Error al cargar sección",
                    f"No se pudo cargar la sección '{section_name}'.\n{import_error}",
                )
                return

            self._destroy_current_view()
            init_args = {
                "master": self,
                "on_back": self._show_dashboard,
                "logout_callback": self._logout,
            }
            if selected_class_name in {"ConfiguracionView", "PagosView", "PrestamosView", "ClientesView", "EvaluacionView", "CalendarView"}:
                init_args["current_user"] = self.current_user
            if selected_class_name == "CalendarView":
                init_args["navigate_callback"] = self._navigate_to_section
            if selected_class_name == "ChatbotView":
                init_args["config"] = self.config
            self.current_view = view_class(**init_args)
            return

        messagebox.showinfo("Sección no disponible", f"La sección '{section_name}' aún no está implementada.")

    def _show_user_management(self):
        self._destroy_current_view()
        from views.usuarios.user_management_view import UserManagementView
        from Users.user_controller import UserController

        user_controller = UserController(self.session)
        self.current_view = UserManagementView(
            self,
            user_controller=user_controller,
            current_user=self.current_user,
            on_back=self._show_dashboard,
        )

    def _logout(self):
        self._destroy_current_view()
        self.current_user = None
        self.current_view = LoginView(
            self,
            login_callback=self._handle_login,
            config=self.config,
            remembered_user=load_remembered_user(),
        )

    def run(self):
        self.mainloop()


if __name__ == "__main__":
    app = PrestaFastApp()
    app.run()
