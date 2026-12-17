# Initial environment setup for Windows PowerShell
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

Write-Host "Creating virtual environment..."
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

Write-Host "Activating venv and installing requirements..."
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example (still using mock LLM until you add a key)."
}

Write-Host "Running smoke test..."
& .\.venv\Scripts\python.exe scripts\smoke_test.py
& .\.venv\Scripts\python.exe -m pytest -q

Write-Host ""
Write-Host "Setup complete."
Write-Host "Activate later with:  .\.venv\Scripts\Activate.ps1"
Write-Host "Then run:             python scripts\smoke_test.py"
