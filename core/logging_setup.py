"""Compatibilidad de salida para ejecutables sin consola.

PyInstaller en modo ``--windowed`` deja ``sys.stdout`` y ``sys.stderr`` en
``None``. La aplicación escribe avisos en ambos, así que en ese caso se
redirigen a un archivo de registro dentro de la carpeta de datos del usuario.
En desarrollo (o en Linux con consola) no se toca nada.
"""

from __future__ import annotations

import sys
from pathlib import Path

from core import paths

_stream = None


def setup_streams() -> Path | None:
    """Redirige stdout/stderr a un registro si el ejecutable no tiene consola.

    Devuelve la ruta del registro usado o ``None`` si no fue necesario.
    """
    global _stream

    if sys.stdout is not None and sys.stderr is not None:
        return None

    target = paths.log_file()

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        _stream = target.open("a", encoding="utf-8", buffering=1)
    except OSError:
        return None

    if sys.stdout is None:
        sys.stdout = _stream
    if sys.stderr is None:
        sys.stderr = _stream

    return target
