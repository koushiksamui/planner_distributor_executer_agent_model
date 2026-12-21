# Initial environment setup for Windows PowerShell (Miniconda)
$ErrorActionPreference = "Stop"
$CodeRoot = Split-Path $PSScriptRoot -Parent
$RepoRoot = Split-Path $CodeRoot -Parent
Set-Location $RepoRoot

$EnvName = "pde-agents"

if (-not (Get-Command conda -ErrorAction SilentlyContinue)) {
    Write-Error "Miniconda was not found. Install Miniconda, reopen PowerShell, then run this script again."
}

$exists = conda env list | Select-String -Pattern "(^|\s)$EnvName(\s|$)"
if (-not $exists) {
    Write-Host "Creating conda environment '$EnvName'..."
    conda env create -f (Join-Path $CodeRoot "environment.yml")
} else {
    Write-Host "Conda environment '$EnvName' already exists. Installing requirements..."
    conda run -n $EnvName python -m pip install --upgrade pip
    conda run -n $EnvName python -m pip install -r (Join-Path $CodeRoot "requirements.txt")
}

$EnvFile = Join-Path $CodeRoot ".env"
$EnvExample = Join-Path $CodeRoot ".env.example"
if (-not (Test-Path $EnvFile)) {
    Copy-Item $EnvExample $EnvFile
    Write-Host "Created code/.env from code/.env.example."
}

Write-Host "Running unit tests..."
conda run -n $EnvName --cwd $CodeRoot python -m pytest -q

Write-Host ""
Write-Host "Setup complete."
Write-Host "Activate later with:  conda activate $EnvName"
Write-Host "Install HF stack:     pip install -r code\requirements-hf.txt"
Write-Host "Then run:             python code\scripts\run_react_baseline.py"
