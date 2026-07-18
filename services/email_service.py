import smtplib
from email.message import EmailMessage


class EmailService:
    """
    Servicio para enviar correos de confirmación usando SMTP.

    ⚠️ ADVERTENCIA DE SEGURIDAD:
    ============================
    Este archivo tiene las credenciales SMTP escritas directamente en el código
    (hardcodeadas), a pedido explícito. Esto es más simple pero más riesgoso que
    usar un archivo .env:

      - Si subes este archivo a GitHub (aunque el repo sea privado y luego lo
        hagas público, o si alguien clona el repo), la contraseña queda expuesta
        permanentemente en el historial de commits.
      - Cualquiera que abra este .py puede ver y usar tu contraseña de aplicación
        para enviar correos como si fuera tu cuenta.

    Si en algún momento subes este proyecto a un repositorio, considera migrar
    de nuevo a variables de entorno (.env + .gitignore).

    CONFIGURACIÓN:
    ==============
    Reemplaza los valores de SMTP_USER y SMTP_PASSWORD abajo con tus propias
    credenciales. Para Gmail, SMTP_PASSWORD debe ser una "Contraseña de
    aplicación" de 16 caracteres (no tu contraseña normal de Google):

      1. Ve a myaccount.google.com → Seguridad → Verificación en dos pasos
         (actívala si no la tienes)
      2. Busca "Contraseñas de aplicación"
      3. Selecciona App = Mail, Device = el que uses
      4. Copia la contraseña de 16 caracteres y pégala abajo en SMTP_PASSWORD
    """

    # ============================================================
    # CREDENCIALES — reemplaza estos valores con los tuyos
    # ============================================================
    SMTP_HOST = "smtp.gmail.com"
    SMTP_PORT = 587
    SMTP_USER = "baezjhail@gmail.com"          # <-- pon aquí tu email real
    SMTP_PASSWORD = "npnjhvtapjzeckhr"  # <-- pon aquí tu contraseña de aplicación
    SMTP_FROM = ""  # opcional; si lo dejas vacío, se usa SMTP_USER

    def __init__(self):
        self.smtp_host = self.SMTP_HOST.strip()
        self.smtp_port = int(self.SMTP_PORT)
        self.smtp_user = self.SMTP_USER.strip()
        self.smtp_password = self.SMTP_PASSWORD.strip()
        self.from_address = (self.SMTP_FROM or self.smtp_user or "noreply@prestafast.local").strip()

    def send_confirmation_email(self, to_email: str, username: str, confirmation_code: str) -> None:
        """
        Envía un correo de confirmación con el código de verificación.

        Args:
            to_email: Email del usuario a confirmar
            username: Nombre de usuario (para saludar en el email)
            confirmation_code: Código de 6 dígitos para confirmar

        Raises:
            RuntimeError: Si las variables SMTP_USER y SMTP_PASSWORD no están configuradas,
                          o si ocurre un error de conexión/autenticación con el servidor SMTP.

        Ejemplos de Errores y Soluciones:
        ================================

        Error: "No se ha configurado SMTP"
        → Solución: Verifica que tu archivo .env exista y tenga SMTP_USER y SMTP_PASSWORD

        Error: "authentication failed" o "Invalid credentials"
        → Solución: Verifica que la contraseña sea correcta.
                   Para Gmail, debe ser una contraseña de aplicación (16 caracteres),
                   no tu contraseña normal de Google.

        Error: "Connection refused" o "Connection timed out"
        → Solución: Verifica que SMTP_HOST y SMTP_PORT sean correctos.
                   Gmail: smtp.gmail.com, puerto 587

        Error: "starttls: server didn't respond"
        → Solución: Intenta cambiar SMTP_PORT a 465 (SSL en lugar de TLS)
        """
        # Verifica que las credenciales de SMTP estén configuradas
        if not self.smtp_user or not self.smtp_password:
            raise RuntimeError(
                "No se ha configurado SMTP. Verifica que tu archivo .env tenga "
                "SMTP_USER y SMTP_PASSWORD con valores válidos."
            )

        # Asunto del email
        subject = "Confirma tu correo en PrestaFast"

        # Cuerpo del email con el código de confirmación
        body = (
            f"Hola {username},\n\n"
            f"Gracias por registrarte en PrestaFast. Tu código de verificación es:\n\n"
            f"{confirmation_code}\n\n"
            "Ingresa este código en la pantalla de confirmación para activar tu cuenta.\n\n"
            "Si no solicitaste este registro, ignora este correo.\n\n"
            "Saludos,\n"
            "Equipo de soporte de PrestaFast"
        )

        # Crea el mensaje de email
        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = self.from_address
        message["To"] = to_email
        message.set_content(body)

        # Conecta al servidor SMTP y envía el correo
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as smtp:
                # Inicia encriptación TLS (recomendado para puerto 587)
                smtp.starttls()

                # Autentica con las credenciales
                smtp.login(self.smtp_user, self.smtp_password)

                # Envía el correo
                smtp.send_message(message)

        except smtplib.SMTPAuthenticationError:
            raise RuntimeError(
                "Error de autenticación SMTP. Verifica SMTP_USER y SMTP_PASSWORD. "
                "Para Gmail, usa una contraseña de aplicación (no la contraseña normal)."
            )
        except smtplib.SMTPConnectError:
            raise RuntimeError(
                f"No se pudo conectar a {self.smtp_host}:{self.smtp_port}. "
                "Verifica SMTP_HOST y SMTP_PORT, y tu conexión a internet."
            )
        except smtplib.SMTPException as e:
            raise RuntimeError(f"Error SMTP: {e}")
        except Exception as e:
            raise RuntimeError(f"Error al enviar correo: {e}")