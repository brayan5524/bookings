import logging
from datetime import date, timedelta

from django.test import TestCase, Client
from django.urls import reverse
from django.test.signals import template_rendered
from django.test.client import store_rendered_templates

from .models import RoomType, Room, Customer, Booking
from .forms import CustomerForm, BookingSearchForm, EditBookingDatesForm
from . import services, tasks


# Configure logger for tests
logging.basicConfig(level=logging.DEBUG, format='[TEST] %(message)s')
logger = logging.getLogger(__name__)


def log_test(func):
    def wrapper(self, *a, **kw):
        logger.info(f"Running {self.__class__.__name__}.{func.__name__}")
        return func(self, *a, **kw)
    return wrapper


# Disconnect or noop the template_rendered signal to avoid Context copy errors
try:
    template_rendered.disconnect(store_rendered_templates)
except Exception:
    pass
try:
    _template_rendered_send_backup = template_rendered.send
    template_rendered.send = lambda *a, **k: None
except Exception:
    pass


class ServicesTests(TestCase):
    """Pruebas para las funciones principales de negocio
    
    Verifica que los cálculos y búsquedas de habitaciones funcionan correctamente.
    """
    
    def setUp(self):
        logger.info("=== CONFIGURACIÓN: Creando datos de prueba para ServicesTests ===")
        
        # Crear tipos de habitación para pruebas
        self.rt = RoomType.objects.create(name='Single', price=100.0, max_guests=2)
        logger.info(f"  ✓ Tipo de habitación creado: {self.rt.name} (${self.rt.price}/noche)")  
        
        self.rt2 = RoomType.objects.create(name='Double', price=150.0, max_guests=4)
        logger.info(f"  ✓ Tipo de habitación creado: {self.rt2.name} (${self.rt2.price}/noche)")  
        
        # Crear habitaciones físicas asociadas a tipos
        self.room = Room.objects.create(room_type=self.rt, name='101')
        logger.info(f"  ✓ Habitación creada: #{self.room.name} (tipo: {self.rt.name})")
        
        self.room2 = Room.objects.create(room_type=self.rt2, name='102')
        logger.info(f"  ✓ Habitación creada: #{self.room2.name} (tipo: {self.rt2.name})")
        
        # Crear cliente para pruebas
        self.customer = Customer.objects.create(name='A', email='a@test.com', phone='1')
        logger.info(f"  ✓ Cliente creado: {self.customer.name} ({self.customer.email})")
    @log_test
    def test_calculate_total(self):
        """¿El precio total se calcula bien? (3 noches × precio = total correcto)"""
        checkin = date.today()
        checkout = checkin + timedelta(days=3)
        logger.info(f"  → Fechas: checkin={checkin}, checkout={checkout} (3 días)")
        logger.info(f"  → Habitación: {self.room.name} a ${self.room.room_type.price}/noche")
        
        # Llamar función para calcular total
        total = services.calculate_total(self.room, checkin, checkout)
        logger.info(f"  → Resultado: Precio total = ${total}")
        
        # Verificar que el cálculo es correcto (3 noches × $100 = $300)
        expected = 300.0
        logger.info(f"  → Verificación: ${total} == ${expected}? {total == expected}")
        self.assertEqual(total, expected)
        logger.info("  ✓ EXITOSO: Cálculo de precio correcto")

    @log_test
    def test_get_available_rooms_excludes_overlapping(self):
        """¿Las habitaciones que ya están reservadas no aparecen como disponibles?"""
        # Crear una reserva que ocupa la habitación
        checkin = date.today()
        checkout = date.today() + timedelta(days=2)
        booking = Booking.objects.create(
            customer=self.customer, room=self.room,
            checkin=checkin, checkout=checkout,
            guests=1, total=200.0, code='X1', state=Booking.NEW
        )
        logger.info(f"  → Reserva creada: Habitación {self.room.name} del {checkin} al {checkout}")
        
        # Buscar habitaciones disponibles en esas mismas fechas
        search_checkin = date.today().isoformat()
        search_checkout = (date.today() + timedelta(days=1)).isoformat()
        logger.info(f"  → Buscando habitaciones disponibles para: {search_checkin} a {search_checkout}")
        
        available = services.get_available_rooms(search_checkin, search_checkout, 1)
        logger.info(f"  → Tipos de habitación disponibles encontrados: {[rt.name for rt in available]}")
        
        # Verificar que el tipo de habitación ocupada NO está disponible
        logger.info(f"  → Verificación: ¿{self.rt.name} NO debe estar en lista disponible? {self.rt not in available}")
        self.assertNotIn(self.rt, available)
        logger.info("  ✓ EXITOSO: Tipo de habitación reservada correctamente excluida")


class FormTests(TestCase):
    """Pruebas de validación de formularios
    
    Se asegura que los formularios acepten datos buenos y rechacen los malos.
    """
    
    def test_customer_form_valid(self):
        """¿El formulario del cliente acepta datos válidos?"""
        logger.info("=== CONFIGURACIÓN: Probando CustomerForm con datos válidos ===")
        
        form_data = {
            'first_name': 'John', 
            'last_name': 'Doe', 
            'email': 'john@example.com', 
            'phone': '123'
        }
        logger.info(f"  → Datos del formulario: {form_data}")
        
        form = CustomerForm(data=form_data)
        is_valid = form.is_valid()
        logger.info(f"  → Resultado de validación: {is_valid}")
        
        if not is_valid:
            logger.info(f"  → Errores: {form.errors}")
        
        self.assertTrue(is_valid)
        logger.info("  ✓ EXITOSO: CustomerForm acepta datos válidos")

    def test_booking_search_form_invalid_guests(self):
        """¿El formulario rechaza si ponen 0 huéspedes?"""
        logger.info("=== CONFIGURACIÓN: Probando BookingSearchForm con huéspedes inválidos (0) ===")
        
        today = date.today()
        form_data = {
            'checkin': today.isoformat(),
            'checkout': (today + timedelta(days=1)).isoformat(),
            'guests': 0  # Inválido: no puede haber 0 huéspedes
        }
        logger.info(f"  → Datos del formulario: checkin={form_data['checkin']}, checkout={form_data['checkout']}, guests={form_data['guests']}")
        logger.info(f"  → Propósito: guests=0 debe ser RECHAZADO (inválido)")
        
        form = BookingSearchForm(data=form_data)
        is_valid = form.is_valid()
        logger.info(f"  → Resultado de validación: {is_valid}")
        logger.info(f"  → Verificación: ¿Formulario debe ser INVÁLIDO? {not is_valid}")
        
        if not is_valid:
            logger.info(f"  → Errores de validación: {form.errors}")
        
        self.assertFalse(is_valid)
        logger.info("  ✓ EXITOSO: BookingSearchForm rechaza correctamente huéspedes inválidos")


class ModelTests(TestCase):
    """Pruebas del comportamiento básico de los modelos
    
    Chequea que los objetos en la BD se guarden y se muestren correctamente.
    """
    
    def setUp(self):
        logger.info("=== CONFIGURACIÓN: Creando datos de prueba para ModelTests ===")
        
        self.rt = RoomType.objects.create(name='Premium', price=250.0, max_guests=3)
        logger.info(f"  ✓ Tipo de habitación creado: {self.rt.name}")
        
        self.room = Room.objects.create(room_type=self.rt, name='301')
        logger.info(f"  ✓ Habitación creada: #{self.room.name}")
        
        self.customer = Customer.objects.create(name='Carlos', email='c@test.com', phone='9')
        logger.info(f"  ✓ Cliente creado: {self.customer.name}")

    def test_booking_str(self):
        """¿Una reserva se muestra con su código cuando la conviertes a string?"""
        logger.info("=== PRUEBA: Representación __str__ de Booking ===")
        
        # Crear una reserva
        b = Booking.objects.create(
            customer=self.customer, room=self.room,
            checkin=date.today(), checkout=date.today() + timedelta(days=1),
            guests=1, total=250.0, code='PREM', state=Booking.NEW
        )
        logger.info(f"  → Reserva creada: code={b.code}, room={b.room.name}, customer={b.customer.name}")
        
        # Verificar que str(booking) retorna el código
        booking_str = str(b)
        logger.info(f"  → str(booking) = '{booking_str}'")
        logger.info(f"  → Esperado: 'PREM'")
        logger.info(f"  → Verificación: '{booking_str}' == 'PREM'? {booking_str == 'PREM'}")
        
        self.assertEqual(booking_str, 'PREM')
        logger.info("  ✓ EXITOSO: Método __str__ de Booking retorna código correcto")


class TaskTests(TestCase):
    """Pruebas para las tareas de fondo (Celery)
    
    Verifica que las tareas automáticas existan y estén configuradas.
    """
    
    def test_mark_expired_task_callable(self):
        """¿La tarea de Celery que marca reservas vencidas existe y funciona?"""
        logger.info("=== PRUEBA: Tarea Celery 'marcar_reservas_vencidas' ===")
        
        logger.info(f"  → Buscando tarea: tasks.marcar_reservas_vencidas")
        logger.info(f"  → Objeto de tarea: {tasks.marcar_reservas_vencidas}")
        
        # Verificar que la tarea es ejecutable (es una función)
        is_callable = callable(tasks.marcar_reservas_vencidas)
        logger.info(f"  → ¿Es ejecutable? {is_callable}")
        logger.info(f"  → Propósito: Esta tarea marca reservas vencidas como antiguas en segundo plano")
        
        self.assertTrue(is_callable)
        logger.info("  ✓ EXITOSO: Tarea Celery está correctamente definida")


class ViewHTTPTests(TestCase):
    """Pruebas de flujos completos usando el navegador
    
    Simula usuarios reales: entran a páginas, rellenan formularios, crean reservas.
    Se testea todo desde el cliente hasta la base de datos.
    """

    def setUp(self):
        logger.info("=== CONFIGURACIÓN: Creando datos de prueba para ViewHTTPTests ===")
        
        self.client = Client()
        logger.info("  ✓ Cliente HTTP de prueba creado")
        
        self.rt = RoomType.objects.create(name='Standard', price=100.0, max_guests=2)
        logger.info(f"  ✓ Tipo de habitación creado: {self.rt.name}")
        
        self.room = Room.objects.create(room_type=self.rt, name='401')
        logger.info(f"  ✓ Habitación creada: #{self.room.name}")
        
        self.customer = Customer.objects.create(name='David', email='d@test.com', phone='1')
        logger.info(f"  ✓ Cliente creado: {self.customer.name}")

    @log_test
    def test_home_and_dashboard(self):
        """¿La página de inicio y el dashboard cargan sin errores?"""
        logger.info("=== PRUEBA: Páginas Home y Dashboard (vistas públicas) ===")
        
        # Prueba 1: Acceso a página de inicio
        logger.info("  → [1] GET /home (página de inicio)")
        r = self.client.get(reverse('home'))
        logger.info(f"     Código de respuesta: {r.status_code} (200 = exitoso)")
        self.assertEqual(r.status_code, 200)
        logger.info("     ✓ Página de inicio cargada exitosamente")
        
        # Prueba 2: Acceso a dashboard
        logger.info("  → [2] GET /dashboard (página de dashboard)")
        r2 = self.client.get(reverse('dashboard'))
        logger.info(f"     Código de respuesta: {r2.status_code} (200 = exitoso)")
        self.assertEqual(r2.status_code, 200)
        logger.info("     ✓ Página de dashboard cargada exitosamente")
        logger.info("  ✓ EXITOSO: Ambas páginas accesibles")

    @log_test
    def test_booking_list_and_detail_and_cancel(self):
        """¿Un usuario puede ver sus reservas, mirar detalles y cancelarlas?"""
        logger.info("=== PRUEBA: Flujo de lista, detalle y cancelación de reserva ===")
        
        # Crear una reserva para la prueba
        booking = Booking.objects.create(
            customer=self.customer, room=self.room,
            checkin=date.today(), checkout=date.today() + timedelta(days=1),
            guests=1, total=100.0, code='HTTP1', state=Booking.NEW
        )
        logger.info(f"  → Reserva de prueba creada: code={booking.code}, state={booking.state}")

        # PASO 1: Ver lista de todas las reservas
        logger.info("  → [PASO 1] GET /bookings/ (listar todas las reservas)")
        r = self.client.get(reverse('booking_list'))
        logger.info(f"     Código de respuesta: {r.status_code} (200 = exitoso)")
        self.assertEqual(r.status_code, 200)
        logger.info("     ✓ Página de lista de reservas cargada")

        # PASO 2: Ver detalles de una reserva específica
        logger.info(f"  → [PASO 2] GET /bookings/{booking.pk}/ (ver detalles de reserva)")
        r = self.client.get(reverse('booking_detail', kwargs={'pk': booking.pk}))
        logger.info(f"     Código de respuesta: {r.status_code} (200 = exitoso)")
        self.assertEqual(r.status_code, 200)
        logger.info(f"     ✓ Página de detalles cargada para reserva #{booking.pk}")

        # PASO 3: Cancelar la reserva (petición POST)
        logger.info(f"  → [PASO 3] POST /bookings/{booking.pk}/cancel/ (cancelar reserva)")
        r = self.client.post(reverse('booking_cancel', kwargs={'pk': booking.pk}), follow=True)
        logger.info(f"     Código de respuesta: {r.status_code} (200 = exitoso después de redirección)")
        
        # Verificar que el estado cambió a DELETED en la BD
        booking.refresh_from_db()
        logger.info(f"     Estado de reserva en BD: {booking.state} (debe ser 'DEL')")
        self.assertEqual(booking.state, Booking.DELETED)
        logger.info("     ✓ Reserva cancelada exitosamente (estado cambió a DEL)")
        logger.info("  ✓ EXITOSO: Flujo completo de reserva funciona")

    @log_test
    def test_booking_confirm_flow(self):
        """¿Un usuario puede crear una reserva completamente desde el formulario?"""
        logger.info("=== PRUEBA: Flujo de creación de reserva (vista de confirmación) ===")
        
        # Preparar parámetros de búsqueda
        checkin = date.today().isoformat()
        checkout = (date.today() + timedelta(days=2)).isoformat()
        guests = 1
        logger.info(f"  → Fechas de búsqueda: {checkin} a {checkout} para {guests} huésped(es)")

        url = reverse('booking_confirm', kwargs={'room_id': self.room.pk})
        query_string = f"?checkin={checkin}&checkout={checkout}&guests={guests}"
        full_url = url + query_string
        logger.info(f"  → URL: {full_url}")

        # PASO 1: GET - Mostrar formulario de confirmación
        logger.info("  → [PASO 1] GET página de confirmación (mostrar formulario de reserva)")
        r = self.client.get(full_url)
        logger.info(f"     Código de respuesta: {r.status_code}")
        self.assertEqual(r.status_code, 200)
        logger.info("     ✓ Formulario de confirmación de reserva mostrado")

        # PASO 2: POST - Enviar formulario para crear reserva
        logger.info("  → [PASO 2] POST página de confirmación (enviar datos del cliente y crear reserva)")
        post_data = {
            'first_name': 'Frank', 
            'last_name': 'Smith', 
            'email': 'f@test.com', 
            'phone': '333',
            'checkin': checkin, 
            'checkout': checkout, 
            'guests': str(guests)
        }
        logger.info(f"     Datos del cliente: {post_data['first_name']} {post_data['last_name']} ({post_data['email']})")
        
        r = self.client.post(full_url, data=post_data, follow=True)
        logger.info(f"     Código de respuesta: {r.status_code}")
        self.assertEqual(r.status_code, 200)
        logger.info("     ✓ Formulario enviado exitosamente")

        # Verificar que la reserva fue creada en la BD
        logger.info("  → [VERIFICACIÓN] Comprobando base de datos para nueva reserva")
        booking_exists = Booking.objects.filter(customer__email='f@test.com').exists()
        logger.info(f"     ¿Existe reserva con email 'f@test.com'? {booking_exists}")
        self.assertTrue(booking_exists)
        
        new_booking = Booking.objects.get(customer__email='f@test.com')
        logger.info(f"     Nueva reserva creada: code={new_booking.code}, checkin={new_booking.checkin}, checkout={new_booking.checkout}")
        logger.info("  ✓ EXITOSO: Reserva creada exitosamente a través del formulario web")
