"""Canales de chat por webhook: Microsoft Teams, Slack y Google Chat."""
from __future__ import annotations

import urllib.error

from automatizacion_servicios.comun.http import publicar_json
from automatizacion_servicios.notificacion.canal import ErrorDeCanal, Mensaje


class NotificadorSlack:
    """Publica en un canal de Slack con un webhook entrante.

    Attributes:
        nombre: Identificador del canal en la configuración.
    """

    nombre = "slack"

    def __init__(self, url_webhook: str) -> None:
        """Crea el notificador.

        Args:
            url_webhook: URL del webhook entrante, leída de SLACK_WEBHOOK_URL.
        """
        self._url = url_webhook

    def enviar(self, mensaje: Mensaje) -> None:
        """Envía el mensaje como texto con formato de Slack.

        Args:
            mensaje: Aviso que se va a enviar.

        Raises:
            ErrorDeCanal: Si Slack no recibe el mensaje.
        """
        texto = f"*[{mensaje.severidad}] {mensaje.titulo}*\n{mensaje.detalle}\ntrace_id: {mensaje.trace_id}"
        try:
            publicar_json(self._url, {"text": texto})
        except urllib.error.URLError as error:
            raise ErrorDeCanal(f"slack: {error}") from error


class NotificadorGoogleChat:
    """Publica en un espacio de Google Chat con un webhook entrante.

    Google Meet es para videollamadas; los avisos escritos van a Google Chat.
    """

    nombre = "google_chat"

    def __init__(self, url_webhook: str) -> None:
        """Crea el notificador.

        Args:
            url_webhook: URL del webhook del espacio, leída de GCHAT_WEBHOOK_URL.
        """
        self._url = url_webhook

    def enviar(self, mensaje: Mensaje) -> None:
        """Envía el mensaje como texto al espacio de Google Chat.

        Args:
            mensaje: Aviso que se va a enviar.

        Raises:
            ErrorDeCanal: Si Google Chat no recibe el mensaje.
        """
        texto = f"*[{mensaje.severidad}] {mensaje.titulo}*\n{mensaje.detalle}\ntrace_id: {mensaje.trace_id}"
        try:
            publicar_json(self._url, {"text": texto})
        except urllib.error.URLError as error:
            raise ErrorDeCanal(f"google_chat: {error}") from error


class NotificadorTeams:
    """Publica en un canal de Microsoft Teams con un flujo de Workflows.

    El flujo se crea en Teams con la plantilla de publicar en un canal cuando
    se recibe una solicitud de webhook; recibe una tarjeta adaptable.
    """

    nombre = "teams"

    def __init__(self, url_flujo: str) -> None:
        """Crea el notificador.

        Args:
            url_flujo: URL del flujo de Workflows, leída de TEAMS_WORKFLOW_URL.
        """
        self._url = url_flujo

    def enviar(self, mensaje: Mensaje) -> None:
        """Envía el mensaje como tarjeta adaptable.

        Args:
            mensaje: Aviso que se va a enviar.

        Raises:
            ErrorDeCanal: Si Teams no recibe el mensaje.
        """
        tarjeta = {
            "type": "AdaptiveCard", "version": "1.4",
            "body": [
                {"type": "TextBlock", "weight": "Bolder", "wrap": True,
                 "text": f"[{mensaje.severidad}] {mensaje.titulo}"},
                {"type": "TextBlock", "wrap": True, "text": mensaje.detalle},
                {"type": "TextBlock", "isSubtle": True, "text": f"trace_id: {mensaje.trace_id}"},
            ],
        }
        cuerpo = {"type": "message", "attachments": [
            {"contentType": "application/vnd.microsoft.card.adaptive", "content": tarjeta}]}
        try:
            publicar_json(self._url, cuerpo)
        except urllib.error.URLError as error:
            raise ErrorDeCanal(f"teams: {error}") from error
