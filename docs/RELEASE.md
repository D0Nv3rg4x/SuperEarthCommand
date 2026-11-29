# Release de Modo Democracia

Esta guía explica cómo generar los paquetes de distribución:

- **Windows**: `.exe` de un solo archivo (PyInstaller).
- **Linux**: `AppImage` y `.tar.gz` (PyInstaller + linuxdeploy o portable).

> La aplicación está escrita en Python/PySide6 y el código ya contiene
> adaptadores para Windows, Linux y macOS. Esta página solo cubre el
> **empaquetado y publicación** de las versiones para release.

---

## Requisitos comunes

Python 3.11+ y las dependencias del proyecto:

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt -r requirements-voice.txt
python -m pip install pyinstaller pillow
```

Para la voz opcional se necesita también el modelo de Vosk:

```bash
# Linux/macOS:
bash scripts/instalar_modelo_voz.sh es
# Windows PowerShell:
.\scripts\instalar_modelo_voz.ps1 es   # o el .sh con Git Bash
```

---

## Windows: `.exe`

Desde la raíz del proyecto, en Windows:

```powershell
.\.venv\Scripts\pyinstaller.exe ModoDemocracia.spec --clean --noconfirm
```

Resultado: `dist/ModoDemocracia.exe` (un solo archivo, ~120 MB).

### Qué incluye el `.exe`

- `app.py` y todo el código de `core/`, `platforms/`, `ui/`.
- Recursos en `Assets/` (logo, fondo, iconos, audio).
- Catálogos de idioma en `locales/`.
- Plantilla de `config.toml` (se copia a la carpeta de datos del usuario al
  primer arranque).
- Modelo de voz en español (`models/vosk-model-small-es-0.42`).
- Icono de la aplicación y de la barra de tareas.

### Firmado del ejecutable (recomendado para release)

Windows puede bloquear ejecutables no firmados con SmartScreen o con directivas
de control de aplicaciones (Device Guard/WDAC) en entornos gestionados. Para
una release pública se recomienda firmar el `.exe` con un certificado de code
signing:

```powershell
signtool sign /f certificado.pfx /p <contraseña> /t http://timestamp.digicert.com dist\ModoDemocracia.exe
```

Sin firmar, el usuario verá una advertencia la primera vez y podrá ejecutarlo
a través de "Más información → Ejecutar de todas formas".

### Autostart en Windows

Desde el ejecutable empaquetado:

```powershell
.\ModoDemocracia.exe --autostart install
.\ModoDemocracia.exe --autostart status
.\ModoDemocracia.exe --autostart uninstall
```

Instala el valor `ModoDemocracia` en
`HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`.

---

## Linux: AppImage y `.tar.gz`

Desde la raíz del proyecto, en Linux:

```bash
# AppImage (requiere linuxdeploy y linuxdeploy-plugin-qt)
bash scripts/build_appimage.sh

# Portable .tar.gz
bash scripts/build_tgz.sh
```

### AppImage

Resultado: `dist/ModoDemocracia.AppImage`.

El AppImage es autónomo: incluye Python, PySide6, Vosk y los recursos. Se
ejecuta sin instalar nada. El modelo de voz en español va incluido; el de
inglés se puede añadir con `scripts/descargar_modelo_voz.py en`.

Al arrancar por primera vez, copia `config.toml` a
`~/.config/modo-democracia/config.toml` (editable por el usuario).

### `.tar.gz` portable

Resultado: `dist/ModoDemocracia-linux-x86_64.tar.gz`.

Contiene el ejecutable PyInstaller en modo directorio (`--onedir`) junto a sus
recursos. Para distribuir, desempaquetar y ejecutar
`ModoDemocracia/ModoDemocracia`.

---

## Verificación antes de publicar

En cada plataforma:

1. Arranque sin micrófono: `ModoDemocracia --smoke-test` (no debe cerrarse).
2. Configuración en español e inglés (`language = "es"` / `"en"`).
3. Bandeja del sistema: X oculta, menú muestra/sale.
4. Cambio y restauración del fondo de escritorio.
5. Voz (micrófono real): frase «Modo Democracia» / «democracy mode».
6. Steam: apertura de Helldivers 2 cuando ambos interruptores están activos.

Las pruebas automatizadas:

```bash
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v
```

---

## Publicación en GitHub

1. Sube los artefactos a la release:
   - Windows: `dist/ModoDemocracia.exe`
   - Linux: `dist/ModoDemocracia.AppImage` y `dist/ModoDemocracia-linux-x86_64.tar.gz`
2. Crea el tag `v1.0.0` y asíócialo a la release.
3. Añade notas de release con los checksums (SHA-256) de cada archivo.
