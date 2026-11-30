"""Contrato común de los canales de notificación."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Mensaje:
    """Aviso que se envía a las personas, independiente del canal.

    Attributes:
        titulo: Resumen corto, por ejemplo SQL Server sin respuesta.
        detalle: Qué pasó y qué se sabe, sin datos personales ni secretos.
        severidad: SEV1 a SEV4 según el proceso de Gestión de Incidentes.
        trace_id: Traza de la ejecución en Grafana, para ir del aviso al detalle.
    """

    titulo: str
    detalle: str
    severidad: str
    trace_id: str = "-"


class Notificador(Protocol):
    """Interfaz que cumple cualquier canal (patrón Strategy).

    Cualquier clase con un método enviar con esta firma es un Notificador,
    sin necesidad de heredar.
    """

    nombre: str

    def enviar(self, mensaje: Mensaje) -> None:
        """Entrega el mensaje por el canal.

        Args:
            mensaje: Aviso que se va a enviar.

        Raises:
            ErrorDeCanal: Si el canal rechaza o no recibe el mensaje.
        """
        ...


class ErrorDeCanal(Exception):
    """El canal no pudo entregar el mensaje."""
