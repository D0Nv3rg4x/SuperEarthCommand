#!/usr/bin/env bash
# Compatibilidad: delega en el descargador multiplataforma.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-python3}"

exec "$PYTHON" "$PROJECT_DIR/scripts/descargar_modelo_voz.py" "$@"
