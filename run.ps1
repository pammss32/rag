<#
    Pamir Ali Koc - calistirma yardimcisi
    Kullanim:
        .\run.ps1 ingest   # dokumanlari indeksle
        .\run.ps1 cli      # konsol sohbeti
        .\run.ps1 ui       # streamlit arayuzu
        .\run.ps1 test     # toplu test + rapor
#>
param(
    [ValidateSet('ingest', 'cli', 'ui', 'test')]
    [string]$Mode = 'cli'
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$python = Join-Path $root '.venv\Scripts\python.exe'

if (-not (Test-Path $python)) {
    throw "Sanal ortam bulunamadi. Once kurulum scriptini calistirin."
}

# Foundry servisi ayakta mi?
$foundry = Get-Command foundry -ErrorAction SilentlyContinue
if ($foundry) {
    try { & foundry service start | Out-Null } catch { }
}

switch ($Mode) {
    'ingest' { & $python (Join-Path $root 'src\ingest.py') }
    'cli' { & $python (Join-Path $root 'src\cli.py') }
    'test' { & $python (Join-Path $root 'src\evaluate.py') }
    'ui' { & $python -m streamlit run (Join-Path $root 'src\app_streamlit.py') }
}