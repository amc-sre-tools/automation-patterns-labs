"""Punto único para avisar a todos los canales configurados (Facade)."""
from __future__ import annotations

import logging
from collections.abc import Iterable

from automatizacion_servicios.notificacion.canal import ErrorDeCanal, Mensaje, Notificador

log = logging.getLogger("comunicador")


class Comunicador:
    """Reparte un mensaje a varios canales y aísla las fallas de cada uno.

    Quien usa el Comunicador no sabe cuántos canales hay ni cómo funciona
    cada uno: llama a alertar y listo.
    """

    def __init__(self, canales: Iterable[Notificador]) -> None:
        """Crea el comunicador.

        Args:
            canales: Notificadores ya creados por la fábrica.
        """
        self._canales = list(canales)

    def alertar(self, mensaje: Mensaje) -> dict[str, bool]:
        """Envía el mensaje a todos los canales; si uno falla, sigue con los demás.

        Args:
            mensaje: Aviso que se va a enviar.

        Returns:
            Resultado por canal, por ejemplo {teams: True, correo: False}.
        """
        resultado: dict[str, bool] = {}
        for canal in self._canales:
            try:
                canal.enviar(mensaje)
                resultado[canal.nombre] = True
            except ErrorDeCanal as error:
                log.error("No se pudo avisar por %s: %s", canal.nombre, error)
                resultado[canal.nombre] = False
        return resultado
