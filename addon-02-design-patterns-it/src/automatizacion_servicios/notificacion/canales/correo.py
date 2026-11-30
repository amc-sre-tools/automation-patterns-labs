"""Canal de correo electrónico por SMTP."""
from __future__ import annotations

import smtplib
from email.message import EmailMessage

from automatizacion_servicios.notificacion.canal import ErrorDeCanal, Mensaje


class NotificadorCorreo:
    """Envía el aviso por correo a una lista de distribución del equipo.

    Usa SMTP con STARTTLS. Servidor, usuario y contraseña vienen de la
    configuración (variables SMTP_*), nunca del código.
    """

    nombre = "correo"

    def __init__(self, servidor: str, puerto: int, usuario: str, clave: str,
                 remitente: str, destinatarios: list[str]) -> None:
        """Crea el notificador.

        Args:
            servidor: Servidor SMTP corporativo.
            puerto: Puerto SMTP, normalmente 587.
            usuario: Cuenta de servicio para autenticarse.
            clave: Contraseña o token de la cuenta de servicio.
            remitente: Dirección que aparece como remitente.
            destinatarios: Listas de distribución del equipo, no personas sueltas.
        """
        self._servidor, self._puerto = servidor, puerto
        self._usuario, self._clave = usuario, clave
        self._remitente, self._destinatarios = remitente, destinatarios

    def enviar(self, mensaje: Mensaje) -> None:
        """Envía el aviso como correo de texto.

        Args:
            mensaje: Aviso que se va a enviar.

        Raises:
            ErrorDeCanal: Si el servidor SMTP rechaza o no recibe el correo.
        """
        correo = EmailMessage()
        correo["Subject"] = f"[{mensaje.severidad}] {mensaje.titulo}"
        correo["From"] = self._remitente
        correo["To"] = ", ".join(self._destinatarios)
        correo.set_content(f"{mensaje.detalle}\n\ntrace_id: {mensaje.trace_id}")
        try:
            with smtplib.SMTP(self._servidor, self._puerto, timeout=15) as smtp:
                smtp.starttls()
                smtp.login(self._usuario, self._clave)
                smtp.send_message(correo)
        except (smtplib.SMTPException, OSError) as error:
            raise ErrorDeCanal(f"correo: {error}") from error
