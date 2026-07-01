param(
    [switch]$SkipNpm,
    [switch]$NoMigrate
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\\Scripts\\python.exe")) {
    python -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt

if (-not $SkipNpm) {
    npm install
    npm run build:css
}

if (-not $NoMigrate) {
    & .\.venv\Scripts\python.exe manage.py migrate
}

Write-Host "Installation terminee." -ForegroundColor Green
