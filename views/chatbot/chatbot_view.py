import customtkinter as ctk
from pathlib import Path
from tkinter import messagebox
import webbrowser
import socket
import subprocess
import threading
import time
from urllib.parse import urlparse


class ChatbotView(ctk.CTkFrame):
    def __init__(self, master, config=None, on_back=None, logout_callback=None):
        super().__init__(master)
        self.config = config or {}
        self.on_back = on_back
        self.logout_callback = logout_callback
        self.server_process = None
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
            text="Asistente Financiero",
            font=ctk.CTkFont(size=24, weight="bold"),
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

        content_frame = ctk.CTkFrame(self, corner_radius=16, fg_color="#ffffff")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            content_frame,
            text="Acceso rápido al chatbot financiero de PrestaFast.",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(16, 8), padx=16)

        ctk.CTkLabel(
            content_frame,
            text=(
                "Aquí puedes abrir el asistente financiero para recibir consejos sobre préstamos, "
                "ahorro y manejo de deudas."
            ),
            wraplength=680,
            justify="left",
            text_color="#334155",
        ).grid(row=1, column=0, sticky="w", pady=(0, 16), padx=16)

        chat_url = self._get_chat_url()
        chat_status_text = (
            f"URL configurada: {chat_url}" if chat_url else
            "Falta configurar la URL del chatbot en config.json. Agrega \"chat_url\" con la ruta web de tu chat."
        )
        ctk.CTkLabel(
            content_frame,
            text=chat_status_text,
            wraplength=680,
            justify="left",
            text_color="#475569",
        ).grid(row=2, column=0, sticky="w", pady=(0, 10), padx=16)

        self.status_label = ctk.CTkLabel(
            content_frame,
            text="",
            wraplength=680,
            justify="left",
            text_color="#1d4ed8",
        )
        self.status_label.grid(row=3, column=0, sticky="w", pady=(0, 10), padx=16)

        open_button = ctk.CTkButton(
            content_frame,
            text="Abrir chat financiero",
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            command=self._handle_chat_button,
            width=220,
            state="normal" if chat_url else "disabled",
        )
        open_button.grid(row=4, column=0, sticky="w", padx=16, pady=(0, 18))

        ctk.CTkLabel(
            content_frame,
            text=(
                "Si tienes una versión web del chatbot en Next.js, el botón abrirá esa URL. "
                "Si no, puedes integrar la ruta en la configuración de PrestaFast."
            ),
            wraplength=680,
            justify="left",
            text_color="#475569",
        ).grid(row=5, column=0, sticky="w", pady=(0, 8), padx=16)

    def _get_chat_url(self):
        if not isinstance(self.config, dict):
            return None

        return self.config.get("chat_url") or self.config.get("chatUrl") or self.config.get("chat_url_web")

    def _handle_chat_button(self):
        chat_url = self._get_chat_url()
        if not chat_url:
            self._show_error(
                "La URL del chatbot no está configurada. Agrega una entrada \"chat_url\" en config.json, por ejemplo:\n"
                "{\n  \"chat_url\": \"http://localhost:3000/chat\"\n}.\n"
                "Luego reinicia la aplicación para que se cargue la nueva URL."
            )
            return

        self._update_status("Verificando servidor del chatbot...")
        thread = threading.Thread(target=self._start_and_open_chat, args=(chat_url,), daemon=True)
        thread.start()

    def _start_and_open_chat(self, chat_url):
        if not self._is_chat_server_running(chat_url):
            if not self._start_chat_server(chat_url):
                return

        self._open_browser(chat_url)

    def _is_chat_server_running(self, chat_url):
        parsed = urlparse(chat_url)
        host = parsed.hostname or "localhost"
        port = parsed.port or (443 if parsed.scheme == "https" else 80)
        try:
            with socket.create_connection((host, port), timeout=2):
                return True
        except OSError:
            return False

    def _get_chat_project_path(self):
        configured_path = self.config.get("chat_project_path", "CHATBOT AI")
        project_dir = Path(configured_path)
        if project_dir.is_absolute():
            return project_dir

        current = Path(__file__).resolve().parent
        for _ in range(5):
            candidate = current / configured_path
            if candidate.exists():
                return candidate
            current = current.parent

        return Path(__file__).resolve().parents[3] / configured_path

    def _start_chat_server(self, chat_url):
        project_dir = self._get_chat_project_path()
        if not project_dir.exists():
            self._show_error(f"No se encontró la carpeta del proyecto del chatbot: {project_dir}")
            return False

        start_command = self.config.get("chat_start_command", "npm run dev")
        if isinstance(start_command, (list, tuple)):
            start_command = " ".join(start_command)

        try:
            self.server_process = subprocess.Popen(
                start_command,
                cwd=project_dir,
                shell=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if hasattr(subprocess, "CREATE_NEW_PROCESS_GROUP") else 0,
            )
        except Exception as exc:
            self._show_error(f"No se pudo iniciar el servidor del chatbot: {exc}")
            return False

        timeout = int(self.config.get("chat_start_timeout_seconds", 15))
        for _ in range(timeout):
            if self._is_chat_server_running(chat_url):
                self._update_status("Servidor del chatbot listo. Abriendo en el navegador...")
                return True
            if self.server_process.poll() is not None:
                self._show_error("El servidor del chatbot terminó antes de iniciarse correctamente.")
                return False
            time.sleep(1)

        self._show_error(
            "No se pudo iniciar el servidor del chatbot dentro del tiempo de espera. "
            "Verifica que Node.js y npm estén instalados y que el proyecto exista."
        )
        return False

    def _open_browser(self, chat_url):
        try:
            webbrowser.open(chat_url)
            self._update_status("")
        except Exception as exc:
            self._show_error(f"No se pudo abrir el navegador: {exc}")

    def _show_error(self, message):
        self.after(0, lambda: messagebox.showerror("Error del chatbot", message))
        self._update_status("")

    def _update_status(self, message):
        def update():
            self.status_label.configure(text=message)
        self.after(0, update)
