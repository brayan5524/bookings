from __future__ import absolute_import, unicode_literals
import os
from celery import Celery
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'solvo.settings')

app = Celery('solvo')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()

# ======= Tareas periódicas =======
app.conf.beat_schedule = {
    'actualizar-reservas-vencidas': {
        'task': 'apps.bookings.tasks.marcar_reservas_vencidas',
        'schedule': crontab(minute='*'),
    },
}
