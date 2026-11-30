"""Adaptador de la API de tablas de ServiceNow (patrón Adapter)."""
from __future__ import annotations

import base64

from automatizacion_servicios.comun.http import publicar_json
from automatizacion_servicios.comun.resiliencia import reintentar
from automatizacion_servicios.incidentes.registro import Incidente

# SEV del proceso PRIME Ops a impacto y urgencia de ServiceNow (1 alto, 3 bajo).
_SEV_A_SERVICENOW = {"SEV1": ("1", "1"), "SEV2": ("2", "1"), "SEV3": ("2", "2"), "SEV4": ("3", "3")}


class RegistroServiceNow:
    """Traduce un Incidente del equipo al formato de ServiceNow.

    El resto del código usa la interfaz RegistroIncidentes; si mañana la
    herramienta cambia (Jira Service Management, GLPI), se escribe otro
    adaptador y nada más cambia.
    """

    def __init__(self, instancia: str, usuario: str, clave: str) -> None:
        """Crea el adaptador.

        Args:
            instancia: URL base, por ejemplo https://empresa.service-now.com.
            usuario: Cuenta de integración con permisos para crear incidentes.
            clave: Contraseña de la cuenta, leída de SN_CLAVE.
        """
        self._url = f"{instancia.rstrip('/')}/api/now/table/incident"
        credenciales = base64.b64encode(f"{usuario}:{clave}".encode()).decode()
        self._encabezados = {"Authorization": f"Basic {credenciales}", "Accept": "application/json"}

    @reintentar(intentos=3, espera_s=2.0)
    def registrar(self, incidente: Incidente) -> str:
        """Crea el incidente y devuelve su número.

        Args:
            incidente: Datos del incidente en el formato del equipo.

        Returns:
            El número asignado por ServiceNow, por ejemplo INC0012345.

        Raises:
            urllib.error.URLError: Si la API no responde después de 3 intentos.
        """
        impacto, urgencia = _SEV_A_SERVICENOW[incidente.severidad]
        cuerpo = {
            "short_description": incidente.titulo,
            "description": incidente.detalle,
            "impact": impacto,
            "urgency": urgencia,
            "cmdb_ci": incidente.servicio,
            "assignment_group": incidente.grupo,
        }
        respuesta = publicar_json(self._url, cuerpo, self._encabezados)
        return respuesta["result"]["number"]
