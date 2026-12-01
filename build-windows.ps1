# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
$ErrorActionPreference = 'Stop'
Push-Location $PSScriptRoot
try {
    # Use the selected Python interpreter and fail on native command errors.
    python -m pip install -r requirements-build.txt
    if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed." }
    python -m unittest discover -s tests -v
    if ($LASTEXITCODE -ne 0) { throw "Unit tests failed." }
    python -m PyInstaller --noconfirm --clean --onefile --console --name LexAnalyse --hidden-import matplotlib.backends.backend_tkagg main.py
    if ($LASTEXITCODE -ne 0) { throw "Executable build failed." }
    & .\dist\LexAnalyse.exe --help
    if ($LASTEXITCODE -ne 0) { throw "Executable smoke test failed." }
    & .\dist\LexAnalyse.exe examples/danish.txt --reference examples/english.txt --csv dist/smoke.csv
    if ($LASTEXITCODE -ne 0) { throw "Executable analysis test failed." }
    Remove-Item dist/smoke.csv
    Write-Host "Executable: dist/LexAnalyse.exe"
} finally {
    Pop-Location
}
