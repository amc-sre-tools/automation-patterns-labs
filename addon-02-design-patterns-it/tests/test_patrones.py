"""Pruebas de los patrones del AddOn 2 contra servicios simulados."""
from __future__ import annotations

import socket

import pytest

from automatizacion_servicios.__main__ import armar
from automatizacion_servicios.comun.eventos import Publicador
from automatizacion_servicios.comun.resiliencia import reintentar
from automatizacion_servicios.notificacion.canal import Mensaje
from automatizacion_servicios.notificacion.comunicador import Comunicador
from automatizacion_servicios.notificacion.fabrica import crear_notificador
from automatizacion_servicios.verificacion.modelo import Servicio
from automatizacion_servicios.verificacion.verificador import VerificadorTcp

MENSAJE = Mensaje("sqlserver sin respuesta", "sql-prd-01:1433 no responde", "SEV2", "abc123")


def _config(base: str) -> dict[str, str]:
    return {
        "CANALES": "teams,slack,google_chat",
        "TEAMS_WORKFLOW_URL": f"{base}/teams",
        "SLACK_WEBHOOK_URL": f"{base}/slack",
        "GCHAT_WEBHOOK_URL": f"{base}/gchat",
        "SN_INSTANCIA": base, "SN_USUARIO": "u", "SN_CLAVE": "c", "SN_GRUPO": "DBA SQL Server",
    }


def test_fabrica_rechaza_canal_desconocido():
    with pytest.raises(ValueError, match="Canal no soportado: whatsapp"):
        crear_notificador("whatsapp", {})


def test_teams_recibe_tarjeta_adaptable(servidor):
    base, manejador = servidor
    crear_notificador("teams", {"TEAMS_WORKFLOW_URL": f"{base}/teams"}).enviar(MENSAJE)
    ruta, cuerpo, _ = manejador.recibidos[0]
    assert ruta == "/teams"
    assert cuerpo["attachments"][0]["contentType"] == "application/vnd.microsoft.card.adaptive"


def test_comunicador_aisla_el_canal_que_falla(servidor):
    base, manejador = servidor
    manejador.fallar_en = {"/slack"}
    canales = [crear_notificador(c, _config(base)) for c in ("teams", "slack", "google_chat")]
    resultado = Comunicador(canales).alertar(MENSAJE)
    assert resultado == {"teams": True, "slack": False, "google_chat": True}


def test_evento_avisa_y_registra_incidente(servidor):
    base, manejador = servidor
    armar(_config(base)).publicar("servicio_caido", {
        "servicio": "sqlserver", "detalle": "sql-prd-01:1433 no responde",
        "severidad": "SEV2", "trace_id": "abc123"})
    rutas = [r for r, _, _ in manejador.recibidos]
    assert rutas == ["/teams", "/slack", "/gchat", "/api/now/table/incident"]
    incidente = manejador.recibidos[-1][1]
    assert (incidente["impact"], incidente["urgency"]) == ("2", "1")
    assert incidente["assignment_group"] == "DBA SQL Server"


def test_reintentar_repite_y_luego_tiene_exito():
    llamadas = []

    @reintentar(intentos=3, espera_s=0, errores=(TimeoutError,))
    def inestable():
        llamadas.append(1)
        if len(llamadas) < 3:
            raise TimeoutError
        return "ok"

    assert inestable() == "ok"
    assert len(llamadas) == 3


def test_verificador_publica_solo_las_fallas():
    abierto = socket.socket()
    abierto.bind(("127.0.0.1", 0))
    abierto.listen()
    cerrado = socket.socket()
    cerrado.bind(("127.0.0.1", 0))
    puerto_cerrado = cerrado.getsockname()[1]
    cerrado.close()

    eventos = []
    publicador = Publicador()
    publicador.suscribir("servicio_caido", eventos.append)
    resultados = VerificadorTcp(publicador).ejecutar([
        Servicio("ok", "127.0.0.1", abierto.getsockname()[1]),
        Servicio("caido", "127.0.0.1", puerto_cerrado, "SEV2")])
    abierto.close()

    assert [r.ok for r in resultados] == [True, False]
    assert len(eventos) == 1 and eventos[0]["servicio"] == "caido"
    assert eventos[0]["severidad"] == "SEV2"
