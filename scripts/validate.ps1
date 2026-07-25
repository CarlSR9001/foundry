$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH = Join-Path $root "src"

python -m compileall -q (Join-Path $root "src")
python -m pytest -q (Join-Path $root "tests")

Push-Location (Join-Path $root "app")
try {
    npm.cmd run build
}
finally {
    Pop-Location
}

Write-Host "Foundry validation passed."
