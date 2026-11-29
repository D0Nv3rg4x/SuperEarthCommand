#!/usr/bin/env python3
"""Genera los iconos PNG/ICO de release a partir del SVG del proyecto."""

from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PIL import Image

PROJECT_DIR = Path(__file__).resolve().parents[1]
SOURCE = PROJECT_DIR / "Assets" / "Helldivers_2_(Icon).svg"
PNG_TARGET = PROJECT_DIR / "Assets" / "modo-democracia.png"
ICO_TARGET = PROJECT_DIR / "Assets" / "modo-democracia.ico"

PNG_SIZE = 512
ICO_SIZES = (16, 24, 32, 48, 64, 128, 256)


def render_png(size: int, target: Path) -> None:
    renderer = QSvgRenderer(str(SOURCE))

    if not renderer.isValid():
        raise SystemExit(f"No se pudo leer el SVG: {SOURCE}")

    image = QImage(
        size,
        size,
        QImage.Format.Format_ARGB32_Premultiplied,
    )
    image.fill(Qt.GlobalColor.transparent)

    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()

    if not image.save(str(target), "PNG"):
        raise SystemExit(f"No se pudo guardar el PNG: {target}")


def main() -> int:
    if not SOURCE.is_file():
        raise SystemExit(f"No se encontró el SVG de origen: {SOURCE}")

    app = QGuiApplication.instance() or QGuiApplication([])

    render_png(PNG_SIZE, PNG_TARGET)

    with Image.open(PNG_TARGET) as image:
        image.save(
            ICO_TARGET,
            format="ICO",
            sizes=[(size, size) for size in ICO_SIZES],
        )

    print(f"PNG: {PNG_TARGET}")
    print(f"ICO: {ICO_TARGET}")

    del app
    return 0


if __name__ == "__main__":
    sys.exit(main())
