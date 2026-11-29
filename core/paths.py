"""Rutas de la aplicación en desarrollo y en ejecutables empaquetados.

En desarrollo los recursos, el catálogo de idiomas y ``config.toml`` viven en la
raíz del proyecto. En un ejecutable de PyInstaller los recursos viajan dentro
del paquete (``sys._MEIPASS``), mientras que la configuración debe ser editable
por el usuario y, por tanto, se copia a su carpeta de datos la primera vez.

La aplicación admite tres modos:

- **Desarrollo**: se usa ``config.toml`` de la raíz del proyecto.
- **Portable**: si hay un ``config.toml`` junto al ejecutable, se usa ese.
- **Instalado**: se usa ``config.toml`` en la carpeta de datos del usuario.

La variable ``MODO_DEMOCRACIA_HOME`` permite redirigir toda la carpeta de datos
(útil para pruebas y para instalaciones portables). ``MODO_DEMOCRACIA_CONFIG``
permite indicar un archivo de configuración concreto.
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

APP_SLUG = "modo-democracia"
APP_DATA_NAME = "ModoDemocracia"
CONFIG_NAME = "config.toml"

HOME_ENV = "MODO_DEMOCRACIA_HOME"
CONFIG_ENV = "MODO_DEMOCRACIA_CONFIG"
APPIMAGE_ENV = "APPIMAGE"


def is_frozen() -> bool:
    """Indica si se ejecuta desde un binario empaquetado con PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def bundle_dir() -> Path:
    """Carpeta donde están los recursos empaquetados (o el proyecto)."""
    if is_frozen():
        return Path(
            getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent)
        )
    return Path(__file__).resolve().parents[1]


def executable_path() -> Path:
    """Ruta real del ejecutable, incluido el AppImage cuando corresponde.

    Dentro de un AppImage ``sys.executable`` apunta al binario extraído en una
    carpeta temporal; la variable ``APPIMAGE`` conserva la ruta del archivo que
    el usuario ejecutó y es la que debe usarse para el inicio automático.
    """
    if is_frozen():
        appimage = os.environ.get(APPIMAGE_ENV)
        if appimage:
            return Path(appimage).expanduser().resolve()
        return Path(sys.executable).resolve()
    return Path(sys.executable).resolve()


def executable_dir() -> Path:
    return executable_path().parent


def user_data_dir() -> Path:
    """Carpeta de datos del usuario, editable y persistente."""
    override = os.environ.get(HOME_ENV)
    if override:
        return Path(override).expanduser().resolve()

    if sys.platform.startswith("win"):
        base = Path(
            os.environ.get("APPDATA")
            or Path.home() / "AppData" / "Roaming"
        )
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(
            os.environ.get("XDG_CONFIG_HOME")
            or Path.home() / ".config"
        )

    return base / APP_SLUG


def default_config_path() -> Path:
    """Plantilla de configuración incluida en el paquete."""
    return bundle_dir() / CONFIG_NAME


def _copy_default_config(target: Path) -> bool:
    source = default_config_path()
    if not source.is_file():
        return False

    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        return True
    except OSError:
        return False


def config_file() -> Path:
    """Devuelve el ``config.toml`` que debe usar la aplicación.

    En un ejecutable, si no existe todavía en la carpeta del usuario se copia
    la plantilla incluida. Si la copia falla (por ejemplo, un directorio de
    solo lectura), se usa la plantilla empaquetada para no impedir el arranque.
    """
    override = os.environ.get(CONFIG_ENV)
    if override:
        return Path(override).expanduser().resolve()

    if is_frozen():
        portable = executable_dir() / CONFIG_NAME
        if portable.is_file():
            return portable

        target = user_data_dir() / CONFIG_NAME
        if not target.is_file() and not _copy_default_config(target):
            return default_config_path()
        return target

    return bundle_dir() / CONFIG_NAME


def config_base_dirs() -> list[Path]:
    """Carpetas donde buscar recursos relativos, en orden de prioridad.

    Primero la carpeta de configuración (permite reemplazar recursos sin tocar
    el paquete) y después la carpeta de recursos empaquetados.
    """
    directories = [config_file().parent]
    resources = bundle_dir()

    if resources not in directories:
        directories.append(resources)

    return directories


def user_models_dir() -> Path:
    """Carpeta recomendada para descargar modelos de voz."""
    return user_data_dir() / "models"


def log_file() -> Path:
    return user_data_dir() / "modo-democracia.log"
