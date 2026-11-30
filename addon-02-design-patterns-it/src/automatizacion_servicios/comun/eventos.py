"""Publicación de eventos de la automatización (Observer)."""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from typing import Any

Suscriptor = Callable[[dict[str, Any]], None]


class Publicador:
    """Avisa a los suscriptores cuando ocurre un evento.

    El verificador solo publica servicio_caido; no sabe quién escucha.
    Agregar una reacción nueva (abrir ticket, escribir en un tablero) es
    suscribir una función, sin tocar el verificador.
    """

    def __init__(self) -> None:
        """Crea un publicador sin suscriptores."""
        self._suscriptores: dict[str, list[Suscriptor]] = defaultdict(list)

    def suscribir(self, evento: str, suscriptor: Suscriptor) -> None:
        """Registra una función que reacciona a un evento.

        Args:
            evento: Nombre del evento, por ejemplo servicio_caido.
            suscriptor: Función que recibe los datos del evento.
        """
        self._suscriptores[evento].append(suscriptor)

    def publicar(self, evento: str, datos: dict[str, Any]) -> None:
        """Entrega los datos del evento a cada suscriptor, en orden.

        Args:
            evento: Nombre del evento.
            datos: Información del evento, sin datos personales ni secretos.
        """
        for suscriptor in self._suscriptores[evento]:
            suscriptor(datos)
