"""Lectura de la configuración desde variables de entorno, una sola vez."""
from __future__ import annotations

import os
from collections.abc import Mapping
from functools import lru_cache


@lru_cache(maxsize=1)
def cargar() -> Mapping[str, str]:
    """Devuelve una copia de las variables de entorno de esta ejecución.

    El resultado se guarda en caché: toda la ejecución usa la misma
    configuración (lo que en otros lenguajes resolvería un Singleton).

    Returns:
        Las variables de entorno como diccionario de solo lectura.
    """
    return dict(os.environ)
