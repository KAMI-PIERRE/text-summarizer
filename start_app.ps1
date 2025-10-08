param(
    [string]$ModelName = "sshleifer/distilbart-cnn-12-6",
    [switch]$Reinstall
)

# Start script for Windows PowerShell: creates a venv, activates it, installs CPU torch and requirements, sets MODEL_NAME, and runs the app.
try {
    $projRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
    Set-Location $projRoot

    if (-not (Test-Path .venv) -or $Reinstall) {
        Write-Host "Creating virtual environment (.venv)..."
        python -m venv .venv
    } else {
        Write-Host "Virtual environment already exists. Use -Reinstall to recreate."
    }

    Write-Host "Activating virtual environment..."
    # Dot-source the Activate script so the rest of this script runs inside the venv
    . .\.venv\Scripts\Activate.ps1

    Write-Host "Upgrading pip..."
    python -m pip install --upgrade pip

    Write-Host "Installing CPU-only PyTorch wheel (this may take a moment)..."
    pip install --index-url https://download.pytorch.org/whl/cpu --upgrade torch

    Write-Host "Installing other Python dependencies from requirements.txt..."
    pip install -r requirements.txt

    if ($ModelName) {
        Write-Host "Setting MODEL_NAME to $ModelName for this session"
        $env:MODEL_NAME = $ModelName
    }

    Write-Host "Starting Flask app (app.py)..."
    python app.py
}
catch {
    Write-Error "An error occurred: $_"
    exit 1
}
