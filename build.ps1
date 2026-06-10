# Build ShrinkPDF.exe — a single-file Windows app.
# Usage (from this folder):  .\build.ps1
# Output:  dist\ShrinkPDF.exe

$ErrorActionPreference = "Stop"

# --collect-all tkinterdnd2 bundles the native tkdnd binaries that the
# drag-and-drop support needs (the usual packaging pitfall).
python -m PyInstaller --onefile --windowed --name ShrinkPDF --collect-all tkinterdnd2 app.py

Write-Host ""
Write-Host "Built: dist\ShrinkPDF.exe" -ForegroundColor Green
