Write-Host "Setting up AssetVault..." -ForegroundColor Cyan

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example"
}

Write-Host "Setting up Python virtual environment..." -ForegroundColor Yellow
Set-Location backend
if (-not (Test-Path ".venv")) {
    python -m venv .venv
}
& .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Set-Location ..

Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
Set-Location frontend
npm install
Set-Location ..

Write-Host "Setup complete! Run backend with 'uvicorn app.main:app --reload' and frontend with 'npm start'." -ForegroundColor Green
