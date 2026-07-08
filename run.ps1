# Sets up a virtual environment, installs requirements, and runs the encryptor.
# Usage:  right-click > Run with PowerShell, or:  ./run.ps1
$ErrorActionPreference = "Stop"

Set-Location -Path $PSScriptRoot

# Pick a Python launcher
$python = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }

# Create the venv once
if (-not (Test-Path ".venv")) {
    Write-Host ">> Creating virtual environment (.venv)..."
    & $python -m venv .venv
}

# Activate it
& ".venv\Scripts\Activate.ps1"

# Install / update dependencies
Write-Host ">> Installing requirements..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Run the tool
Write-Host ">> Starting encryptor...`n"
python encrypt_secret.py
