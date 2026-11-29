# Wrapper de PowerShell para descargar el modelo de voz de Vosk.
param(
    [Parameter(Mandatory=$false)]
    [string]$Language = "es",

    [Parameter(Mandatory=$false)]
    [string]$Dest
)

$args = @($Language)
if ($Dest) { $args += "--dest"; $args += $Dest }

& .\.venv\Scripts\python.exe scripts\descargar_modelo_voz.py @args
