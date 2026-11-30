"""Datos de la capacidad de verificación."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Servicio:
    """Servicio que se verifica.

    Attributes:
        nombre: Nombre corto del servicio, por ejemplo listener-oracle.
        host: Nombre o IP del servidor, sin credenciales.
        puerto: Puerto TCP en el que escucha el servicio.
        severidad: SEV con la que se reporta si no responde, de SEV1 a SEV4.
    """

    nombre: str
    host: str
    puerto: int
    severidad: str = "SEV3"


@dataclass(frozen=True)
class Resultado:
    """Resultado de verificar un servicio.

    Attributes:
        servicio: Servicio verificado.
        ok: True si respondió.
        detalle: Explicación corta, por ejemplo el tipo de error de red.
    """

    servicio: Servicio
    ok: bool
    detalle: str = ""
