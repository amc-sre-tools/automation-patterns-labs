"""Arma todas las piezas y ejecuta: único lugar que conoce las clases concretas.

Uso:
    python -m automatizacion_servicios
"""
from __future__ import annotations

import logging
import sys
from collections.abc import Mapping

from automatizacion_servicios.comun import config
from automatizacion_servicios.comun.eventos import Publicador
from automatizacion_servicios.incidentes.registro import Incidente
from automatizacion_servicios.incidentes.servicenow import RegistroServiceNow
from automatizacion_servicios.notificacion.canal import Mensaje
from automatizacion_servicios.notificacion.comunicador import Comunicador
from automatizacion_servicios.notificacion.fabrica import crear_notificador
from automatizacion_servicios.verificacion.modelo import Servicio
from automatizacion_servicios.verificacion.verificador import EVENTO_SERVICIO_CAIDO, VerificadorTcp

log = logging.getLogger("incidentes")

INVENTARIO = [
    Servicio("listener-oracle", "db-prd-01", 1521, "SEV2"),
    Servicio("weblogic-admin", "wls-prd-01", 7001, "SEV3"),
    Servicio("sqlserver", "sql-prd-01", 1433, "SEV2"),
]


def armar(cfg: Mapping[str, str]) -> Publicador:
    """Crea los canales y el adaptador ITSM y los suscribe a servicio_caido.

    Args:
        cfg: Variables de configuración, normalmente las de entorno.

    Returns:
        El publicador listo para que el verificador publique eventos.
    """
    publicador = Publicador()

    canales = [crear_notificador(c.strip(), cfg) for c in cfg.get("CANALES", "").split(",") if c.strip()]
    if canales:
        comunicador = Comunicador(canales)

        def avisar(datos: dict) -> None:
            comunicador.alertar(Mensaje(f"{datos['servicio']} sin respuesta", datos["detalle"],
                                        datos["severidad"], datos["trace_id"]))

        publicador.suscribir(EVENTO_SERVICIO_CAIDO, avisar)

    if cfg.get("SN_INSTANCIA"):
        itsm = RegistroServiceNow(cfg["SN_INSTANCIA"], cfg["SN_USUARIO"], cfg["SN_CLAVE"])

        def registrar(datos: dict) -> None:
            numero = itsm.registrar(Incidente(f"{datos['servicio']} sin respuesta", datos["detalle"],
                                              datos["severidad"], datos["servicio"], cfg["SN_GRUPO"]))
            log.info("Incidente %s creado para %s (%s, grupo %s)", numero, datos["servicio"],
                     datos["severidad"], cfg["SN_GRUPO"])

        publicador.suscribir(EVENTO_SERVICIO_CAIDO, registrar)

    return publicador


def main() -> int:
    """Ejecuta la verificación del inventario.

    Returns:
        Código de salida: 0 si todos los servicios responden, 1 si alguno falla.
    """
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)-5s %(name)s %(message)s",
                        datefmt="%H:%M:%S")
    resultados = VerificadorTcp(armar(config.cargar())).ejecutar(INVENTARIO)
    return 0 if all(r.ok for r in resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
