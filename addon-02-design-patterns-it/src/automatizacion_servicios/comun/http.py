"""Envío de JSON por HTTP con la librería estándar."""
from __future__ import annotations

import json
import urllib.request


def publicar_json(url: str, cuerpo: dict, encabezados: dict | None = None,
                  tiempo_espera_s: float = 10.0) -> dict:
    """Envía un POST con cuerpo JSON y devuelve la respuesta decodificada.

    Args:
        url: Dirección del webhook o de la API.
        cuerpo: Diccionario que se envía como JSON.
        encabezados: Encabezados adicionales, por ejemplo de autorización.
        tiempo_espera_s: Segundos máximos de espera.

    Returns:
        La respuesta como diccionario, o vacío si no trae JSON.

    Raises:
        urllib.error.URLError: Si no hay conexión o la respuesta es un error HTTP.
    """
    datos = json.dumps(cuerpo).encode("utf-8")
    peticion = urllib.request.Request(
        url, data=datos, method="POST",
        headers={"Content-Type": "application/json", **(encabezados or {})})
    with urllib.request.urlopen(peticion, timeout=tiempo_espera_s) as respuesta:
        texto = respuesta.read().decode("utf-8")
    return json.loads(texto) if texto.strip().startswith("{") else {}
