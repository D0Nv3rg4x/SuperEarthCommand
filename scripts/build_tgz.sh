#!/usr/bin/env bash
# Genera un .tar.gz portable de Modo Democracia para Linux (modo --onedir).
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

if [[ ! -x .venv/bin/python ]]; then
  echo "Crea el entorno virtual e instala dependencias primero." >&2
  exit 1
fi

# Asegura el modelo de voz en español (incluido por defecto en el paquete).
if [[ ! -d models/vosk-model-small-es-0.42 ]]; then
  echo "El modelo de voz en español no está. Descárgalo con:" >&2
  echo "  bash scripts/instalar_modelo_voz.sh es" >&2
  exit 1
fi

VERSION="${1:-1.0.0}"
DIST_DIR="$PROJECT_DIR/dist/tmp_build"
OUTPUT="$PROJECT_DIR/dist/ModoDemocracia-linux-x86_64.tar.gz"

rm -rf "$DIST_DIR" build
mkdir -p dist

.venv/bin/pyinstaller ModoDemocracia.spec --clean --noconfirm

# El spec genera un .exe en Windows; en Linux genera el directorio ModoDemocracia.
APP_DIR="$DIST_DIR/ModoDemocracia"
if [[ ! -d "$APP_DIR" ]]; then
  # PyInstaller puede nombrar el directorio como el entry point sin extensión.
  APP_DIR=$(find "$DIST_DIR" -maxdepth 1 -type d -name 'ModoDemocracia*' | head -n1)
fi

tar -czf "$OUTPUT" -C "$DIST_DIR" "$(basename "$APP_DIR")"
rm -rf "$DIST_DIR" build

echo "Listo: $OUTPUT"
