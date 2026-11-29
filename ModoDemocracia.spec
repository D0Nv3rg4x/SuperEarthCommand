# -*- mode: python ; coding: utf-8 -*-
"""Spec de PyInstaller para Modo Democracia (Windows .exe)."""

import sys
from pathlib import Path

block_cipher = None

PROJECT_DIR = Path.cwd()

# --- Datos que viajan dentro del paquete -------------------------------
# En ejecutable, los recursos relativos se resuelven primero junto a
# config.toml (carpeta de usuario) y después en el bundle (aquí).
datas = [
    # Recursos estáticos de la aplicación
    (str(PROJECT_DIR / "Assets"), "Assets"),
    (str(PROJECT_DIR / "locales"), "locales"),
    # Plantilla de configuración (se copia a la carpeta del usuario al arrancar)
    (str(PROJECT_DIR / "config.toml"), "."),
]

# Modelo de voz español (incluido por defecto; inglés bajo demanda).
model_es = PROJECT_DIR / "models" / "vosk-model-small-es-0.42"
if model_es.is_dir():
    datas.append((str(model_es), "models/vosk-model-small-es-0.42"))

# --- Binarios ocultos de PortAudio / Vosk -------------------------------
binaries = []

# sounddevice depende de PortAudio; en Windows trae sus propias dll.
try:
    import sounddevice as _sd  # noqa: F401
    from pathlib import Path as _P
except Exception:
    _sd = None

if _sd is not None:
    sd_root = _P(_sd.__file__).resolve().parent.parent / "_sounddevice_data"
    if sd_root.is_dir():
        binaries.append((str(sd_root), "_sounddevice_data"))

# Vosk trae sus propias dll en el paquete.
try:
    import vosk as _vosk  # noqa: F401
except Exception:
    _vosk = None

if _vosk is not None:
    vosk_root = _P(_vosk.__file__).resolve().parent
    binaries.append((str(vosk_root), "vosk"))

a = Analysis(
    ["app.py"],
    pathex=[str(PROJECT_DIR)],
    binaries=binaries,
    datas=datas,
    hiddenimports=[
        "PySide6.QtMultimedia",
        "PySide6.QtSvg",
        "vosk",
        "sounddevice",
        "srt",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["PyQt5", "PyQt6", "tkinter", "matplotlib", "numpy", "scipy", "pandas"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="ModoDemocracia",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # ventana de escritorio sin consola
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=str(PROJECT_DIR / "Assets" / "modo-democracia.ico"),
)

app = BUNDLE(
    exe,
    name="ModoDemocracia.app",
    icon=str(PROJECT_DIR / "Assets" / "modo-democracia.ico"),
    bundle_identifier=None,
)
