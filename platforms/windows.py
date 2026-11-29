"""Adaptador de Windows.

Usa la API nativa SystemParametersInfoW, de modo que no depende de comandos de
KDE ni de una terminal. El soporte está implementado pero no se ha validado en
un equipo Windows real.
"""

from __future__ import annotations

import ctypes
import subprocess
import sys
from pathlib import Path

from core import i18n

from .base import AutostartManager, WallpaperBackend

SPI_GETDESKWALLPAPER = 0x0073
SPI_SETDESKWALLPAPER = 0x0014
SPIF_UPDATEINIFILE = 0x01
SPIF_SENDCHANGE = 0x02
MAX_PATH_CHARS = 32768


def _system_parameters_info(
    action: int,
    parameter: int,
    value,
    flags: int,
) -> bool:
    """Llama a SystemParametersInfoW con tipos explícitos.

    Sin ``argtypes`` ctypes puede convertir mal las rutas largas o los búferes
    en equipos de 64 bits. El valor se pasa como puntero porque la API usa un
    búfer para leer y una cadena para escribir.
    """
    user32 = ctypes.windll.user32
    user32.SystemParametersInfoW.argtypes = [
        ctypes.c_uint,
        ctypes.c_uint,
        ctypes.c_void_p,
        ctypes.c_uint,
    ]
    user32.SystemParametersInfoW.restype = ctypes.c_bool
    return bool(
        user32.SystemParametersInfoW(
            action,
            parameter,
            value,
            flags,
        )
    )


class WindowsWallpaperBackend(WallpaperBackend):
    """Cambia el fondo mediante la API de usuario de Windows."""

    name = "Windows"

    def is_supported(self) -> bool:
        return sys.platform.startswith("win") and hasattr(ctypes, "windll")

    def unsupported_reason(self) -> str:
        if not sys.platform.startswith("win"):
            return i18n.t("platform.windows.only_windows")
        return i18n.t("platform.windows.api_unavailable")

    def current_image(self) -> Path | None:
        """Lee la ruta del fondo actual mediante SPI_GETDESKWALLPAPER."""
        if not self.is_supported():
            return None

        try:
            buffer = ctypes.create_unicode_buffer(MAX_PATH_CHARS)
            ok = _system_parameters_info(
                SPI_GETDESKWALLPAPER,
                len(buffer),
                ctypes.cast(buffer, ctypes.c_void_p),
                0,
            )
        except (AttributeError, OSError):
            return None

        if not ok or not buffer.value:
            return None

        path = Path(buffer.value)
        return path.resolve() if path.is_file() else None

    def apply(self, image: Path) -> tuple[bool, str | None]:
        """Aplica la imagen con SystemParametersInfoW (admite rutas con espacios)."""
        if not self.is_supported():
            return False, self.unsupported_reason()

        path = Path(image).expanduser()

        if not path.is_file():
            return False, i18n.t(
                "platform.windows.image_missing", path=path
            )

        try:
            ok = _system_parameters_info(
                SPI_SETDESKWALLPAPER,
                0,
                ctypes.c_wchar_p(str(path.resolve())),
                SPIF_UPDATEINIFILE | SPIF_SENDCHANGE,
            )
        except (AttributeError, OSError) as exc:
            return False, i18n.t(
                "platform.windows.api_failed",
                detail=f"{type(exc).__name__}: {exc}",
            )

        if not ok:
            try:
                code = ctypes.windll.kernel32.GetLastError()
            except (AttributeError, OSError):
                code = 0
            return False, i18n.t("platform.windows.rejected", code=code)

        return True, None


class WindowsAutostartManager(AutostartManager):
    """Inicio automático mediante la clave Run del usuario en el registro."""

    name = "Windows (HKCU Run)"
    RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
    VALUE_NAME = "ModoDemocracia"

    def is_supported(self) -> bool:
        return sys.platform.startswith("win")

    def unsupported_reason(self) -> str:
        return i18n.t("platform.windows.autostart_only_windows")

    def location(self) -> str:
        return f"HKEY_CURRENT_USER\\{self.RUN_KEY}\\{self.VALUE_NAME}"

    def _command(self) -> str:
        return subprocess.list2cmdline(self.launch_command())

    def is_installed(self) -> bool:
        if not self.is_supported():
            return False

        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.RUN_KEY,
                0,
                winreg.KEY_READ,
            ) as key:
                value, _ = winreg.QueryValueEx(key, self.VALUE_NAME)
        except (FileNotFoundError, OSError):
            return False

        return bool(value)

    def install(self) -> tuple[bool, str | None]:
        self.last_note = None

        if not self.is_supported():
            return False, self.unsupported_reason()

        targets_ok, targets_error = self._check_launch_target()
        if not targets_ok:
            return False, targets_error

        import winreg

        try:
            with winreg.CreateKeyEx(
                winreg.HKEY_CURRENT_USER,
                self.RUN_KEY,
                0,
                winreg.KEY_SET_VALUE,
            ) as key:
                winreg.SetValueEx(
                    key,
                    self.VALUE_NAME,
                    0,
                    winreg.REG_SZ,
                    self._command(),
                )
        except OSError as exc:
            return False, i18n.t("autostart.error.registry_write", error=exc)

        return True, None

    def uninstall(self) -> tuple[bool, str | None]:
        self.last_note = None

        if not self.is_supported():
            return False, self.unsupported_reason()

        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                self.RUN_KEY,
                0,
                winreg.KEY_SET_VALUE,
            ) as key:
                winreg.DeleteValue(key, self.VALUE_NAME)
        except FileNotFoundError:
            self.last_note = i18n.t("autostart.note.not_installed")
            return True, None
        except OSError as exc:
            return False, i18n.t("autostart.error.registry_delete", error=exc)

        return True, None
