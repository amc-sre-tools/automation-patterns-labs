"""Creación de notificadores a partir de la configuración (Factory Method)."""
from __future__ import annotations

from collections.abc import Callable, Mapping

from automatizacion_servicios.notificacion.canal import Notificador
from automatizacion_servicios.notificacion.canales.chat import (
    NotificadorGoogleChat,
    NotificadorSlack,
    NotificadorTeams,
)
from automatizacion_servicios.notificacion.canales.correo import NotificadorCorreo

_CONSTRUCTORES: dict[str, Callable[[Mapping[str, str]], Notificador]] = {
    "slack": lambda c: NotificadorSlack(c["SLACK_WEBHOOK_URL"]),
    "google_chat": lambda c: NotificadorGoogleChat(c["GCHAT_WEBHOOK_URL"]),
    "teams": lambda c: NotificadorTeams(c["TEAMS_WORKFLOW_URL"]),
    "correo": lambda c: NotificadorCorreo(
        c["SMTP_SERVIDOR"], int(c.get("SMTP_PUERTO", "587")), c["SMTP_USUARIO"],
        c["SMTP_CLAVE"], c["SMTP_REMITENTE"], c["SMTP_DESTINATARIOS"].split(",")),
}


def crear_notificador(canal: str, config: Mapping[str, str]) -> Notificador:
    """Crea el notificador de un canal con sus valores de configuración.

    Agregar un canal nuevo es escribir su clase y registrarla en
    _CONSTRUCTORES; ningún otro archivo cambia.

    Args:
        canal: Nombre del canal: slack, google_chat, teams o correo.
        config: Variables de configuración, normalmente os.environ.

    Returns:
        Un objeto que cumple la interfaz Notificador.

    Raises:
        ValueError: Si el canal no está registrado.
        KeyError: Si falta una variable de configuración del canal.
    """
    try:
        constructor = _CONSTRUCTORES[canal]
    except KeyError:
        raise ValueError(f"Canal no soportado: {canal}. Use {sorted(_CONSTRUCTORES)}") from None
    return constructor(config)
