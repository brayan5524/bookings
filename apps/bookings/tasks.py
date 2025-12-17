from celery import shared_task
from datetime import date
from .models import Booking

@shared_task
def marcar_reservas_vencidas():
    print("cambiando reservas")
    today = date.today()
    reservas_vencidas = Booking.objects.filter(
        state=Booking.NEW,
        checkout__lt=today
    )
    updated_count = reservas_vencidas.update(state=Booking.FINISHED)
    print("reservas actualizadas: ",updated_count)
    return f"{updated_count} reservas marcadas como terminadas."