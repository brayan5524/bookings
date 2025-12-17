# Tests de la App Bookings

Este archivo documenta todos los tests del sistema de reservas. Aquí encontrarás qué se prueba, cómo ejecutarlos, y qué significa cada prueba.

## Ejecución Rápida

```bash
.\.venv\Scripts\python manage.py test apps.bookings.tests_booking -v 2
```

en cualquiera de los casos tambien se puede ejecutar los test con docker con este comando

```bash
docker compose run web python manage.py test apps.bookings.tests_booking -v 2
```

**Resultado esperado:** 9 tests pasando ✓

---

## Qué se Prueba

Los tests están organizados en 5 grupos. Cada uno verifica una parte diferente del sistema:

### 1. **ServicesTests** (Lógica de Negocio)
Prueba las funciones principales que hacen los cálculos y búsquedas.

| Test | ¿Qué Verifica? |
|------|---|
| `test_calculate_total` | 3 noches × $100/noche = $300? Que el cálculo de precios sea correcto. |
| `test_get_available_rooms_excludes_overlapping` | Si una habitación ya está reservada, ¿desaparece de la lista de disponibles? |

**Archivos relacionados:** `services.py`

---

### 2. **FormTests** (Validación de Formularios)
Verifica que los formularios acepten datos buenos y rechacen datos inválidos.

| Test | ¿Qué Verifica? |
|------|---|
| `test_customer_form_valid` | ¿El formulario del cliente acepta nombre, email, teléfono? |
| `test_booking_search_form_invalid_guests` | ¿El formulario rechaza si ponen 0 huéspedes (debe ser mínimo 1)? |

**Archivos relacionados:** `forms.py`

---

### 3. **ModelTests** (Modelos de Base de Datos)
Verifica que los objetos se guarden correctamente en la BD y se muestren como se espera.

| Test | ¿Qué Verifica? |
|------|---|
| `test_booking_str` | ¿Una reserva (Booking) se muestra con su código cuando la conviertes a texto? ej: "PREM" |

"""README breve para la carpeta `apps/bookings` (pruebas automatizadas).

Incluye instrucciones básicas para ejecutar y extender los tests.
"""

# Tests de la app `bookings`

Este README explica cómo ejecutar y entender las pruebas automatizadas de la app `bookings`.

## Ejecución rápida

Desde la raíz del proyecto (con el virtualenv activado):

```powershell
.\.venv\Scripts\python manage.py test apps.bookings.tests_booking -v 2
```

Resultado esperado: todos los tests definidos en `apps/bookings/tests_booking.py` pasan.

---

## Resumen de los grupos de tests

- **ServicesTests**: Pruebas de lógica de negocio (cálculos y búsquedas).
- **FormTests**: Validación de formularios (`CustomerForm`, `BookingSearchForm`, etc.).
- **ModelTests**: Comportamiento y representaciones de los modelos (`Booking`, `Customer`, ...).
- **TaskTests**: Tareas de fondo (ej. limpieza/actualización programada).
- **ViewHTTPTests**: Flujos HTTP integrales usando el cliente de pruebas (crear, ver, cancelar reservas).

Cada test está documentado en `apps/bookings/tests_booking.py` con logs que explican cada paso.

---

## Logs y símbolos comunes

- `✓` : operación realizada correctamente (creación/verificación).
- `→` : acción o dato relevante mostrado durante el test.
- `✓ EXITOSO` : el test terminó correctamente.

Ejemplo (fragmento):

```
[TEST] === CONFIGURACIÓN: Creando datos de prueba para ServicesTests ===
[TEST]   ✓ Tipo de habitación creado: Single ($100.0/noche)
[TEST] Running ServicesTests.test_calculate_total
[TEST]   → Resultado: Precio total = $300.0
[TEST]   ✓ EXITOSO: Cálculo de precio correcto
```

---

## Problemas comunes y soluciones rápidas

- Si Django intenta conectarse a PostgreSQL y falla: asegúrate de tener el virtualenv activado y ejecuta los tests usando el comando indicado arriba (la suite de tests crea su propia BD de prueba).
- `ModuleNotFoundError: No module named 'apps'`: activa el virtualenv antes de ejecutar.

---

## Cómo añadir un test nuevo

1. Abre `apps/bookings/tests_booking.py`.
2. Añade un método `test_...` dentro de la clase que corresponda (ServicesTests, FormTests, ...).
3. Usa `logger.info(...)` para dejar mensajes útiles y `self.assert*` para las verificaciones.
4. Ejecuta solo ese test con:

```powershell
.\.venv\Scripts\python manage.py test apps.bookings.tests_booking.YourTestClass.test_name -v 2
```

---

## Estructura relevante

```
apps/bookings/
├── models.py
├── views.py
├── forms.py
├── services.py
├── tasks.py
├── tests_booking.py   ← pruebas consolidadas
└── urls.py
```

---

Si quieres, puedo añadir ejemplos adicionales, una sección de troubleshooting más extensa, o traducir el README al inglés. Dime qué prefieres.
