from django.urls import path

from django.urls import path
from .views import (
    HomeView,
    DashboardView,
    BookingListView,
    BookingCreateView,
    EditBookingDatesView,
    BookingDetailView,
    BookingAvailabilityView,
    BookingConfirmView,
    BookingAvailabilityAjaxView,
    BookingCancelView,
)

urlpatterns = [
    # HOME
    path('', HomeView.as_view(), name='home'),

    # DASHBOARD
    path('dashboard/', DashboardView.as_view(), name='dashboard'),

    # BOOKINGS
    path('bookings/', BookingListView.as_view(), name='booking_list'),
    path('bookings/<int:pk>/', BookingDetailView.as_view(), name='booking_detail'),
    path('bookings/confirm/<int:room_id>/', BookingConfirmView.as_view(), name='booking_confirm'),
    path('bookings/create/', BookingCreateView.as_view(), name='booking_create'),
    path('bookings/availability/', BookingAvailabilityView.as_view(), name='booking_availability'),
    path('bookings/edit/<int:pk>/', EditBookingDatesView.as_view(), name='booking_edit_dates'),
    path('availability/ajax/', BookingAvailabilityAjaxView.as_view(), name='booking_availability_ajax'),
    path('booking/<int:pk>/cancel/', BookingCancelView.as_view(), name='booking_cancel'),
]
