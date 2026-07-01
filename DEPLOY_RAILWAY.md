# Deploy Railway

## Variables Railway a definir

- `SECRET_KEY`
- `DEBUG=False`
- `DATABASE_URL`
- `DJANGO_SUPERUSER_USERNAME`
- `DJANGO_SUPERUSER_EMAIL`
- `DJANGO_SUPERUSER_PASSWORD`

Variables optionnelles :

- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `GUNICORN_WORKERS`
- `GUNICORN_TIMEOUT`

## Ce que fait le deployment

- installe les dependances Python et Node
- compile Tailwind CSS
- lance `migrate`
- lance `collectstatic`
- cree ou met a jour le superuser admin avec `bootstrap_admin`
- demarre Gunicorn

## Fichiers utilises

- `nixpacks.toml`
- `Procfile`
- `scripts/railway-start.sh`
- `apps/core/management/commands/bootstrap_admin.py`

## Commandes locales utiles

```powershell
.\scripts\install_local.ps1
.\scripts\init_admin_local.ps1 -Username admin -Email admin@example.com -Password "ChangeMe123!"
python manage.py runserver
```
