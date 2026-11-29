"""Interfaz común para los sistemas operativos.

La lógica principal solo usa esta interfaz; cada adaptador encapsula los
comandos y API propios de su plataforma. Un adaptador no debe asumir que una
función está disponible por el simple hecho de estar en un sistema conocido.
"""

from __future__ import annotations

from pathlib import Path

from core import i18n, paths


class WallpaperBackend:
    """Operaciones de fondo de pantalla que implementa cada plataforma."""

    name = "sistema no compatible"

    def is_supported(self) -> bool:
        """Indica si la plataforma y sus herramientas permiten cambiar el fondo."""
        return False

    def unsupported_reason(self) -> str:
        """Explica por qué la función no está disponible."""
        return i18n.t("platform.unsupported.base_wallpaper", name=self.name)

    def current_image(self) -> Path | None:
        """Devuelve la imagen de fondo actual, o None si no puede identificarla."""
        return None

    def apply(self, image: Path) -> tuple[bool, str | None]:
        """Aplica una imagen como fondo; devuelve éxito y un error legible."""
        return False, self.unsupported_reason()


class UnsupportedWallpaperBackend(WallpaperBackend):
    """Adaptador neutro para sistemas o escritorios sin soporte."""

    def __init__(self, reason: str):
        self._reason = reason
        self.name = "sistema no compatible"

    def unsupported_reason(self) -> str:
        return self._reason


class AutostartManager:
    """Instalación y retirada del inicio automático por plataforma.

    `last_note` permite devolver una advertencia no bloqueante al usuario
    (por ejemplo, un archivo ajeno que se conservó durante la retirada).
    """

    name = "sistema no compatible"

    def __init__(self, project_dir: Path, python_executable: Path):
        self.project_dir = Path(project_dir).expanduser().resolve()
        self.python_executable = (
            Path(python_executable).expanduser().absolute()
        )
        self.last_note: str | None = None

    @property
    def app_script(self) -> Path:
        return self.project_dir / "app.py"

    @property
    def frozen(self) -> bool:
        """Indica si el gestor se ejecuta desde un binario empaquetado."""
        return paths.is_frozen()

    @property
    def launch_target(self) -> Path:
        """Programa que debe ejecutar el sistema al iniciar sesión."""
        if self.frozen:
            return paths.executable_path()
        return self.python_executable

    @property
    def launch_arguments(self) -> list[str]:
        if self.frozen:
            return ["--hidden"]
        return [str(self.app_script), "--hidden"]

    def launch_command(self) -> list[str]:
        """Comando completo, sin comillas, listo para cada plataforma."""
        return [str(self.launch_target), *self.launch_arguments]

    def _check_launch_target(self) -> tuple[bool, str | None]:
        """Comprueba que el programa de arranque y sus argumentos existen."""
        if not self.launch_target.is_file():
            key = (
                "autostart.error.executable_missing"
                if self.frozen
                else "autostart.error.python_missing"
            )
            return False, i18n.t(key, path=self.launch_target)

        if not self.frozen and not self.app_script.is_file():
            return False, i18n.t(
                "autostart.error.app_missing", path=self.app_script
            )

        return True, None

    def is_supported(self) -> bool:
        return False

    def is_installed(self) -> bool:
        return False

    def location(self) -> Path | str | None:
        return None

    def install(self) -> tuple[bool, str | None]:
        return False, self.unsupported_reason()

    def uninstall(self) -> tuple[bool, str | None]:
        return False, self.unsupported_reason()

    def unsupported_reason(self) -> str:
        return i18n.t("platform.unsupported.base_autostart", name=self.name)
