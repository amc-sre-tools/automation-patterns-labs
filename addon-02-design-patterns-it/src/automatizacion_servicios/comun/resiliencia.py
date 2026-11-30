"""Reintentos para llamadas a sistemas externos (Decorator)."""
from __future__ import annotations

import functools
import logging
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
log = logging.getLogger("resiliencia")


def reintentar(intentos: int = 3, espera_s: float = 2.0,
               errores: tuple[type[Exception], ...] = (OSError,)) -> Callable:
    """Repite la función decorada si falla con uno de los errores indicados.

    La espera se duplica en cada intento (2, 4, 8 segundos) para no saturar
    el sistema externo.

    Args:
        intentos: Número máximo de intentos, incluido el primero.
        espera_s: Segundos de espera antes del segundo intento.
        errores: Excepciones que justifican reintentar.

    Returns:
        El decorador que envuelve la función.

    Example:
        >>> @reintentar(intentos=3, errores=(TimeoutError,))
        ... def crear_ticket(incidente): ...
    """
    def decorador(funcion: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(funcion)
        def envoltura(*args, **kwargs) -> T:
            for intento in range(1, intentos + 1):
                try:
                    return funcion(*args, **kwargs)
                except errores as error:
                    if intento == intentos:
                        raise
                    pausa = espera_s * 2 ** (intento - 1)
                    log.warning("%s falló (%s), intento %s de %s; reintento en %.0f s",
                                funcion.__name__, type(error).__name__, intento, intentos, pausa)
                    time.sleep(pausa)
            raise RuntimeError("inalcanzable")
        return envoltura
    return decorador
