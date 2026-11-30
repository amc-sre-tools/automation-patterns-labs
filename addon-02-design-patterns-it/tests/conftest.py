"""Servidor HTTP simulado para probar canales y la API ITSM sin red externa."""
from __future__ import annotations

import http.server
import json
import threading

import pytest


class _Manejador(http.server.BaseHTTPRequestHandler):
    recibidos: list = []
    fallar_en: set = set()

    def do_POST(self):  # noqa: N802 (nombre exigido por http.server)
        largo = int(self.headers["Content-Length"])
        cuerpo = json.loads(self.rfile.read(largo))
        self.recibidos.append((self.path, cuerpo, dict(self.headers)))
        if self.path in self.fallar_en:
            self.send_response(500)
            self.end_headers()
            return
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        respuesta = {"result": {"number": "INC0012345"}} if "incident" in self.path else {}
        self.wfile.write(json.dumps(respuesta).encode())

    def log_message(self, *args):
        pass


@pytest.fixture
def servidor():
    """Levanta el servidor simulado y devuelve su URL base y lo recibido."""
    _Manejador.recibidos = []
    _Manejador.fallar_en = set()
    srv = http.server.HTTPServer(("127.0.0.1", 0), _Manejador)
    hilo = threading.Thread(target=srv.serve_forever, daemon=True)
    hilo.start()
    yield f"http://127.0.0.1:{srv.server_port}", _Manejador
    srv.shutdown()
