"""Gestión del inicio automático por línea de comandos.

Uso en desarrollo:
    python -m core.autostart install
    python -m core.autostart uninstall
    python -m core.autostart status

Uso en el ejecutable empaquetado:
    ModoDemocracia --autostart install
    ModoDemocracia --autostart uninstall
    ModoDemocracia --autostart status

No importa PySide6: puede ejecutarse con el Python del entorno virtual sin
abrir la interfaz. ``run_action`` devuelve el texto listo para consola o para
un cuadro de diálogo.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from core import i18n, paths
from core.config import load_config
from platforms import get_autostart_manager


def _default_project_dir() -> Path:
    """Carpeta de referencia del proyecto o del ejecutable empaquetado."""
    if paths.is_frozen():
        return paths.executable_dir()
    return paths.bundle_dir()


PROJECT_DIR = _default_project_dir()
CONFIG_FILE = paths.config_file()


def configure_language(project_dir: Path | None = None) -> str:
    """Aplica el idioma de `config.toml` a la salida de la herramienta."""
    config_file = (
        Path(project_dir) / "config.toml"
        if project_dir is not None
        else paths.config_file()
    )

    try:
        general = load_config(config_file).get("general", {})
    except (OSError, ValueError):
        general = {}

    return i18n.set_language(general.get("language"))


def default_python_executable(project_dir: Path) -> Path:
    """Prefiere el intérprete del entorno virtual del proyecto."""
    if paths.is_frozen():
        return paths.executable_path()

    if sys.platform.startswith("win"):
        candidates = (
            project_dir / ".venv" / "Scripts" / "pythonw.exe",
            project_dir / ".venv" / "Scripts" / "python.exe",
        )
    else:
        candidates = (project_dir / ".venv" / "bin" / "python",)

    for candidate in candidates:
        if candidate.is_file():
            # No resolver enlaces simbólicos: .venv/bin/python suele apuntar
            # al Python del sistema y resolverlo perdería el entorno virtual.
            return candidate.absolute()

    return Path(sys.executable).absolute()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=i18n.t("autostart.cli.description")
    )
    parser.add_argument(
        "action",
        choices=("install", "uninstall", "status"),
        help=i18n.t("autostart.cli.action_help"),
    )
    return parser


def run_action(
    action: str,
    project_dir: Path | None = None,
    python_executable: Path | None = None,
) -> tuple[bool, str]:
    """Ejecuta una acción y devuelve éxito y un mensaje legible.

    No imprime ni abre ventanas: el llamador decide si el texto va a la
    consola, a un registro o a un ``QMessageBox``.
    """
    configure_language()

    project_dir = Path(project_dir) if project_dir else PROJECT_DIR
    python_executable = (
        Path(python_executable)
        if python_executable
        else default_python_executable(project_dir)
    )
    manager = get_autostart_manager(project_dir, python_executable)

    if action == "status":
        if not manager.is_supported():
            return False, i18n.t(
                "autostart.cli.unsupported",
                reason=manager.unsupported_reason(),
            )

        installed = manager.is_installed()
        state = i18n.t(
            "autostart.cli.state.installed"
            if installed
            else "autostart.cli.state.not_installed"
        )
        lines = [
            i18n.t("autostart.cli.manager", name=manager.name),
            i18n.t("autostart.cli.state", state=state),
            i18n.t("autostart.cli.location", path=manager.location()),
        ]

        if paths.is_frozen():
            lines.append(
                i18n.t(
                    "autostart.cli.executable",
                    path=python_executable,
                )
            )
        else:
            lines.append(
                i18n.t(
                    "autostart.cli.interpreter",
                    path=python_executable,
                )
            )

        return True, "\n".join(lines)

    if not manager.is_supported():
        return False, i18n.t(
            "autostart.cli.unsupported",
            reason=manager.unsupported_reason(),
        )

    if action == "install":
        ok, error = manager.install()
        if not ok:
            return False, i18n.t(
                "autostart.cli.install_failed", error=error
            )

        lines = [
            i18n.t("autostart.cli.installed", name=manager.name),
            i18n.t("autostart.cli.location", path=manager.location()),
        ]

        if paths.is_frozen():
            lines.append(
                i18n.t(
                    "autostart.cli.executable",
                    path=python_executable,
                )
            )
        else:
            lines.append(
                i18n.t(
                    "autostart.cli.interpreter",
                    path=python_executable,
                )
            )

        lines.append(i18n.t("autostart.cli.hidden"))

        if manager.last_note:
            lines.append(manager.last_note)

        return True, "\n".join(lines)

    ok, error = manager.uninstall()
    if not ok:
        return False, i18n.t(
            "autostart.cli.uninstall_failed", error=error
        )

    lines = [
        i18n.t("autostart.cli.uninstalled", name=manager.name),
    ]

    if manager.last_note:
        lines.append(manager.last_note)

    return True, "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    configure_language()
    args = build_parser().parse_args(argv)

    ok, message = run_action(args.action)
    stream = sys.stdout if ok else sys.stderr
    print(message, file=stream)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
