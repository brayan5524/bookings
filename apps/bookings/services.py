# bookings/services.py
from .models import RoomType, Room, Booking
import random
import string
from datetime import date
from django.db.models import Q
from django.db.models import Sum


def calculate_total(room, checkin, checkout):
    nights = (checkout - checkin).days
    return room.room_type.price * nights

def get_available_rooms(checkin, checkout, guests):
    """
    Retorna un diccionario:
    {
        RoomType: [Room, Room, ...]
    }
    """

    checkin = date.fromisoformat(checkin)
    checkout = date.fromisoformat(checkout)

    # Reservas que se solapan
    overlapping_bookings = Booking.objects.filter(
        Q(checkin__lt=checkout) &
        Q(checkout__gt=checkin) &
        Q(state=Booking.NEW)
    ).values_list('room_id', flat=True)

    # Habitaciones libres y que soporten huéspedes
    rooms = (
        Room.objects
        .select_related('room_type')
        .exclude(id__in=overlapping_bookings)
        .filter(room_type__max_guests__gte=guests)
    )

    available = {}
    for room in rooms:
        available.setdefault(room.room_type, []).append(room)

    return available

def dashboard_metrics():
    today = date.today()

    # Total habitaciones
    total_rooms = Room.objects.count()

    # Reservas activas (check-out no vencido)
    total_bookings = Booking.objects.filter(
        state=Booking.NEW,
        checkout__gte=today
    ).count()

    # Próximas reservas (check-in en el futuro)
    upcoming_bookings = Booking.objects.filter(
        state=Booking.NEW,
        checkin__gt=today
    ).count()

    # % Ocupación
    occupancy = 0
    if total_rooms > 0:
        occupancy = round((total_bookings / total_rooms) * 100, 2)

    # Total reservas hechas hasta hoy
    total_reservas_hechas = Booking.objects.filter(
        created__year=today.year
    ).count()

    # Reservas que entran hoy
    reservas_entrada_hoy = Booking.objects.filter(
        state=Booking.NEW,
        checkin=today
    ).count()

    # Reservas que salen hoy
    reservas_salida_hoy = Booking.objects.filter(
        state=Booking.NEW,
        checkout=today
    ).count()

    # Total huéspedes que entran hoy
    total_huespedes_entrada = Booking.objects.filter(
        state=Booking.NEW,
        checkin=today
    ).aggregate(total=Sum('guests'))['total'] or 0

    # Total huéspedes que salen hoy
    total_huespedes_salida = Booking.objects.filter(
        state=Booking.NEW,
        checkout=today
    ).aggregate(total=Sum('guests'))['total'] or 0

    return {
        "total_rooms": total_rooms,
        "total_bookings": total_bookings,
        "upcoming_bookings": upcoming_bookings,
        "occupancy": occupancy,
        "total_reservas_hechas": total_reservas_hechas,
        "reservas_entrada_hoy": reservas_entrada_hoy,
        "reservas_salida_hoy": reservas_salida_hoy,
        "total_huespedes_entrada": total_huespedes_entrada,
        "total_huespedes_salida": total_huespedes_salida,
    }

def generate_code():
    return ''.join(
        random.choices(string.ascii_uppercase + string.digits, k=8)
    )
