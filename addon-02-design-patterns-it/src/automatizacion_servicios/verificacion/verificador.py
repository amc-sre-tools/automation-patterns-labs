"""Pasos de una verificación de servicios (patrón Template Method)."""
from __future__ import annotations

import logging
import socket
from abc import ABC, abstractmethod

from automatizacion_servicios.comun.eventos import Publicador
from automatizacion_servicios.verificacion.modelo import Resultado, Servicio

log = logging.getLogger("verificador")

EVENTO_SERVICIO_CAIDO = "servicio_caido"


class VerificadorBase(ABC):
    """Define los pasos fijos de cualquier verificación.

    ejecutar recorre el inventario, verifica cada servicio con chequear y
    publica servicio_caido por cada falla. Las subclases solo redefinen
    chequear: el orden de los pasos y la publicación no se repiten.
    """

    def __init__(self, publicador: Publicador, trace_id: str = "-") -> None:
        """Crea el verificador.

        Args:
            publicador: Publicador de eventos; el verificador no sabe quién escucha.
            trace_id: Traza de la ejecución en Grafana, si la telemetría está activa.
        """
        self._publicador = publicador
        self._trace_id = trace_id

    def ejecutar(self, inventario: list[Servicio]) -> list[Resultado]:
        """Verifica todo el inventario y publica un evento por cada falla.

        Args:
            inventario: Servicios que se van a verificar.

        Returns:
            El resultado de cada servicio, en el orden del inventario.
        """
        resultados = [self.chequear(servicio) for servicio in inventario]
        for resultado in resultados:
            if resultado.ok:
                log.info("OK %s", resultado.servicio.nombre)
            else:
                log.error("FALLA %s: %s", resultado.servicio.nombre, resultado.detalle)
                self._publicador.publicar(EVENTO_SERVICIO_CAIDO, {
                    "servicio": resultado.servicio.nombre,
                    "detalle": f"{resultado.servicio.host}:{resultado.servicio.puerto} "
                               f"no responde ({resultado.detalle})",
                    "severidad": resultado.servicio.severidad,
                    "trace_id": self._trace_id,
                })
        return resultados

    @abstractmethod
    def chequear(self, servicio: Servicio) -> Resultado:
        """Verifica un servicio. Cada tipo de verificación lo implementa.

        Args:
            servicio: Servicio del inventario.

        Returns:
            El resultado de la verificación.
        """


class VerificadorTcp(VerificadorBase):
    """Verifica que el servicio acepte una conexión TCP en su puerto."""

    TIEMPO_ESPERA_S = 3.0

    def chequear(self, servicio: Servicio) -> Resultado:
        """Intenta abrir y cerrar una conexión TCP.

        Args:
            servicio: Servicio del inventario.

        Returns:
            Resultado ok si aceptó la conexión; si no, con el tipo de error.
        """
        try:
            with socket.create_connection((servicio.host, servicio.puerto), self.TIEMPO_ESPERA_S):
                return Resultado(servicio, True)
        except OSError as error:
            return Resultado(servicio, False, type(error).__name__)
