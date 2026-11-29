#!/usr/bin/env bash
# Genera un AppImage de Modo Democracia para Linux.
# Requiere: linuxdeploy y linuxdeploy-plugin-qt instalados.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

for cmd in linuxdeploy linuxdeploy-plugin-qt; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Falta '$cmd'. Instálalo antes de construir el AppImage." >&2
    exit 1
  fi
done

if [[ ! -x .venv/bin/python ]]; then
  echo "Crea el entorno virtual e instala dependencias primero." >&2
  exit 1
fi

if [[ ! -d models/vosk-model-small-es-0.42 ]]; then
  echo "Descarga el modelo de voz primero:" >&2
  echo "  bash scripts/instalar_modelo_voz.sh es" >&2
  exit 1
fi

VERSION="${1:-1.0.0}"
APPDIR="$PROJECT_DIR/dist/AppDir"
OUTPUT="$PROJECT_DIR/dist/ModoDemocracia-$VERSION-x86_64.AppImage"

rm -rf "$APPDIR" build
mkdir -p dist

# Build en modo directorio (onedir) dentro del AppDir.
.venv/bin/pyinstaller ModoDemocracia.spec --clean --noconfirm \
  --distpath "$APPDIR/usr" --workpath "$PROJECT_DIR/build"

# PyInstaller genera el ejecutable en $APPDIR/usr/ModoDemocracia.
EXECUTABLE="$APPDIR/usr/ModoDemocracia"
if [[ ! -x "$EXECUTABLE" ]]; then
  EXECUTABLE=$(find "$APPDIR/usr" -maxdepth 1 -type f -name 'ModoDemocracia*' | head -n1)
fi

# Escritorio e icono para el AppImage.
mkdir -p "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/256x256/apps"
cp "$PROJECT_DIR/Assets/modo-democracia.png" \
   "$APPDIR/usr/share/icons/hicolor/256x256/apps/com.superearth.mododemocracia.png"

cat > "$APPDIR/usr/share/applications/com.superearth.mododemocracia.desktop" <<EOF
[Desktop Entry]
Name=Modo Democracia
Comment=Protocolo de escritorio inspirado en Helldivers 2
Exec=ModoDemocracia
Icon=com.superearth.mododemocracia
Type=Application
Categories=Game;
EOF

# linuxdeploy empaqueta y genera el AppImage.
linuxdeploy \
  --appdir "$APPDIR" \
  --executable "$EXECUTABLE" \
  --desktop-file "$APPDIR/usr/share/applications/com.superearth.mododemocracia.desktop" \
  --icon-file "$APPDIR/usr/share/icons/hicolor/256x256/apps/com.superearth.mododemocracia.png" \
  --plugin qt \
  --output appimage

mv "$APPDIR"/*.AppImage "$OUTPUT" 2>/dev/null || true
rm -rf "$APPDIR" build

echo "Listo: $OUTPUT"
