"""Contrato para registrar incidentes en la herramienta ITSM."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Incidente:
    """Incidente con los datos que exige el proceso de Gestión de Incidentes.

    Attributes:
        titulo: Descripción corta del síntoma.
        detalle: Qué se observó, cuándo y el trace_id de la ejecución.
        severidad: SEV1 a SEV4.
        servicio: Servicio o CI afectado, como figura en la CMDB.
        grupo: Grupo resolutor que recibe el incidente.
    """

    titulo: str
    detalle: str
    severidad: str
    servicio: str
    grupo: str


class RegistroIncidentes(Protocol):
    """Interfaz del equipo para cualquier herramienta ITSM (destino del Adapter)."""

    def registrar(self, incidente: Incidente) -> str:
        """Crea el incidente en la herramienta.

        Args:
            incidente: Datos del incidente.

        Returns:
            El número del incidente en la herramienta, por ejemplo INC0012345.
        """
        ...
