# Solvo — Proyecto de reservas

Este repositorio contiene la app `bookings` y la base del proyecto Django usada para el desarrollo y las pruebas.

Resumen rápido:
- Hay un backup de PostgreSQL con datos guardados desde el inicio de las pruebas (archivo: `db_postgres_backup.sql`).
- Puedes arrancar el proyecto con Docker (recomendado para replicar entornos) o con un entorno virtual local.

---

## Backup de PostgreSQL

Se incluye un dump/backup de PostgreSQL con datos iniciales usados durante las pruebas:

- `db_postgres_backup.sql`

Restaurar localmente (si tienes PostgreSQL instalado):

```bash
# ejemplo: restaurar en base de datos SOLVO2
psql -U postgres -h localhost -p 5432 -c "CREATE DATABASE SOLVO2;"
psql -U postgres -h localhost -p 5432 -d SOLVO2 -f db_postgres_backup.sql
```

Si usas Docker (servicio Postgres dentro de docker-compose) ajusta `-h` y credenciales según `docker-compose.yml`.

---

## Iniciar el proyecto con Docker

Construir y levantar servicios:

```bash
docker compose build
docker compose up -d
```

Parar y eliminar contenedores:

```bash
docker compose down
```

Notas:
- Asegúrate de que los servicios requeridos (Postgres, Redis, etc.) estén definidos en `docker-compose.yml`.
- Si vas a usar el backup de PostgreSQL dentro de Docker, restaura el `db_postgres_backup.sql` contra el servicio Postgres que levantes.

---

## Iniciar el proyecto con entorno virtual (local)

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py runserver
```

Windows (CMD):

```cmd
python -m venv .venv
.\.venv\Scripts\activate.bat
pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py runserver
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Para correr la suite de tests (ejemplo):

```bash
.\.venv\Scripts\python manage.py test apps.bookings.tests_booking -v 2
```

---

## Qué es este proyecto

Solvo es una aplicación de ejemplo para gestión básica de reservas (bookings). Incluye:

- Modelos: `Booking`, `Customer`, `RoomType`, `Room`.
- Formularios y vistas para buscar disponibilidad, crear reservas y gestionarlas.
- Tests automatizados en `apps/bookings/tests_booking.py` que cubren servicios, formularios, modelos, tareas y flujos HTTP.

Propósito: servir como base para desarrollar nuevas funcionalidades relacionadas con reservas y como entorno de pruebas reproducible.

---

## Tareas automáticas con Celery (Cron)

El proyecto incluye una tarea **Celery Beat** que se ejecuta **cada minuto** para validar reservas:

- **Tarea:** `marcar_reservas_vencidas` (definida en `apps/bookings/tasks.py`)
- **Frecuencia:** cada minuto (configurable en `solvo/celery.py`)
- **Función:** Busca todas las reservas cuya fecha de `checkout` ya ha pasado y las marca con estado **"Terminado"** (`COMPLETED`).

De esta forma, las reservas que ya terminaron se actualizan automáticamente en la BD sin intervención manual. La tarea se ejecuta en segundo plano gracias a Redis como broker de mensajes.

Para que funcione, asegúrate de que:
- Redis esté corriendo (en Docker o localmente).
- Celery Beat esté activo: `celery -A solvo beat --loglevel=info`
- Celery Worker esté escuchando: `celery -A solvo worker --loglevel=info`

---

## Rutas / URLs principales

Las rutas principales disponibles en el proyecto (según `apps/bookings/urls.py` y `solvo/urls.py`) suelen ser:

- `/` — página principal / home
- `/bookings/` — lista/ búsqueda de reservas
- `/bookings/<id>/` — detalle de una reserva
- `/bookings/create/` — flujo para crear/confirmar una reserva
- `/dashboard/` — panel de administración / usuario

---

## Estructura y convención para añadir módulos

Organización sugerida dentro del repo:

- `apps/` — aquí van las apps Django del proyecto. Cada nueva funcionalidad o módulo debe crearse como una app nueva dentro de `apps/`.
- `templates/` — plantillas globales; además cada app puede tener su carpeta de templates: por ejemplo `templates/bookings/`.
- `static/` — recursos estáticos (js, css, imágenes).

Convención al agregar un nuevo módulo/app:

1. Crear nueva app en `apps/`, por ejemplo `apps/payments`.
2. Dentro de `templates/` crear una carpeta con el mismo nombre (`templates/payments/`) y guardar allí los templates relacionados.
3. Añadir la app a `INSTALLED_APPS` en `solvo/settings.py`.
4. Crear `urls.py` dentro de la app y enlazarlo desde `solvo/urls.py`.

Esta estructura facilita localizar código, plantillas y recursos por dominio funcional.

