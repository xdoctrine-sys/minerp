param(
    [Parameter(Mandatory = $true)][string]$Username,
    [Parameter(Mandatory = $true)][string]$Email,
    [Parameter(Mandatory = $true)][string]$Password
)

$ErrorActionPreference = "Stop"

$env:DJANGO_SUPERUSER_USERNAME = $Username
$env:DJANGO_SUPERUSER_EMAIL = $Email
$env:DJANGO_SUPERUSER_PASSWORD = $Password

if (Test-Path ".venv\\Scripts\\python.exe") {
    & .\.venv\Scripts\python.exe manage.py bootstrap_admin
} else {
    python manage.py bootstrap_admin
}

Write-Host "Initialisation admin terminee." -ForegroundColor Green
