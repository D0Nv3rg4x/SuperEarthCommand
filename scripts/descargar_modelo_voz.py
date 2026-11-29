#!/usr/bin/env python3
"""Descarga un modelo de voz de Vosk para Modo Democracia.

Uso:
    python scripts/descargar_modelo_voz.py es
    python scripts/descargar_modelo_voz.py en --dest ~/.local/share/models

Por defecto instala en ``models/`` junto al proyecto. En una instalación
empaquetada el modelo ya viaja dentro de la aplicación; este script sirve para
el modo desarrollo o para añadir el modelo del otro idioma.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

MODELS = {
    "es": "vosk-model-small-es-0.42",
    "en": "vosk-model-small-en-us-0.15",
}

BASE_URL = "https://alphacephei.com/vosk/models"


def project_models_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "models"


def download(language: str, destination: Path, force: bool = False) -> Path:
    try:
        model_name = MODELS[language]
    except KeyError:
        raise SystemExit(
            f"Idioma no soportado: {language}. Usa: {', '.join(MODELS)}."
        ) from None

    model_dir = destination / model_name

    if model_dir.is_dir() and not force:
        print(f"El modelo ya existe: {model_dir}")
        return model_dir

    url = f"{BASE_URL}/{model_name}.zip"
    destination.mkdir(parents=True, exist_ok=True)

    print(f"Descargando {model_name} (puede ocupar decenas de MB)…")
    print(f"  {url}")

    with tempfile.TemporaryDirectory() as temporary:
        temporary_path = Path(temporary)
        archive = temporary_path / f"{model_name}.zip"

        try:
            urllib.request.urlretrieve(url, archive)
        except (urllib.error.URLError, OSError) as exc:
            raise SystemExit(f"No se pudo descargar el modelo: {exc}") from exc

        try:
            with zipfile.ZipFile(archive) as package:
                package.extractall(temporary_path)
        except (zipfile.BadZipFile, OSError) as exc:
            raise SystemExit(f"El archivo descargado no es válido: {exc}") from exc

        extracted = temporary_path / model_name

        if not extracted.is_dir():
            raise SystemExit(
                "El ZIP descargado no contiene la carpeta esperada del modelo."
            )

        if model_dir.exists():
            shutil.rmtree(model_dir)

        shutil.move(str(extracted), str(model_dir))

    print(f"Modelo instalado en: {model_dir}")
    return model_dir


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Descarga un modelo de voz local de Vosk."
    )
    parser.add_argument(
        "language",
        nargs="?",
        default="es",
        choices=sorted(MODELS),
        help="Idioma del modelo (por defecto: es).",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=None,
        help="Carpeta donde instalar el modelo (por defecto: models/).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Vuelve a descargar aunque el modelo ya exista.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    destination = args.dest or project_models_dir()
    download(args.language, destination.expanduser(), args.force)
    return 0


if __name__ == "__main__":
    sys.exit(main())
