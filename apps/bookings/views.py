#Django
from django.views.generic import TemplateView, ListView, DetailView, FormView
from django.views.generic.edit import UpdateView
from django.views import View
from django.urls import reverse_lazy
from django.db.models import Q
from datetime import date
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.loader import render_to_string

#Services
from apps.bookings.services import generate_code, dashboard_metrics, get_available_rooms, calculate_total


#Models & Forms
from apps.bookings.models import Room, Booking, Customer
from apps.bookings.forms import CustomerForm, EditBookingDatesForm


class HomeView(TemplateView):
    template_name = 'bookings/home.html'

class DashboardView(TemplateView):
    template_name = 'bookings/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(dashboard_metrics())
        return context


class BookingAvailabilityView(TemplateView):
    template_name = 'bookings/booking_availability.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        checkin = self.request.GET['checkin']
        checkout = self.request.GET['checkout']
        guests = int(self.request.GET['guests'])

        days = (date.fromisoformat(checkout) - date.fromisoformat(checkin)).days

        context.update({
            'checkin': checkin,
            'checkout': checkout,
            'guests': guests,
            'days': days,
            'available_rooms': get_available_rooms(checkin, checkout, guests),
        })
        return context

class BookingConfirmView(FormView):
    template_name = 'bookings/booking_confirm.html'
    form_class = CustomerForm
    success_url = reverse_lazy('booking_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        room = Room.objects.get(id=self.kwargs['room_id'])
        checkin = date.fromisoformat(self.request.GET['checkin'])
        checkout = date.fromisoformat(self.request.GET['checkout'])
        guests = int(self.request.GET['guests'])

        context.update({
            'room': room,
            'checkin': checkin,
            'checkout': checkout,
            'guests': guests,
            'total': calculate_total(room, checkin, checkout),
        })
        print("asdsdsd1")

        return context

    def form_valid(self, form):
        print("asdsdsd2")
        room = Room.objects.get(id=self.kwargs['room_id'])

        checkin = date.fromisoformat(self.request.POST['checkin'])
        checkout = date.fromisoformat(self.request.POST['checkout'])
        guests = int(self.request.POST['guests'])

        customer = Customer.objects.create(
            name=f"{form.cleaned_data['first_name']} {form.cleaned_data['last_name']}",
            email=form.cleaned_data['email'],
            phone=form.cleaned_data['phone'],
        )

        Booking.objects.create(
            customer=customer,
            room=room,
            checkin=checkin,
            checkout=checkout,
            guests=guests,
            total=calculate_total(room, checkin, checkout),
            code=generate_code(),
            state=Booking.NEW,
        )

        return super().form_valid(form)

class BookingListView(ListView):
    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        qs = (
            Booking.objects
            .select_related('room', 'customer', 'room__room_type')
        )

        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(
                Q(code__icontains=q) |
                Q(customer__name__icontains=q) |
                Q(customer__email__icontains=q)
            )

        return qs.order_by('-checkin')
    
class BookingDetailView(DetailView):
    model = Booking
    template_name = 'bookings/booking_detail.html'
    context_object_name = 'booking'


class BookingCreateView(TemplateView):
    template_name = 'bookings/booking_create.html'
    

class EditBookingDatesView(UpdateView):
    model = Booking
    form_class = EditBookingDatesForm
    template_name = 'bookings/booking_edit_dates.html'
    success_url = reverse_lazy('booking_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['booking'] = self.object
        return context

    def form_valid(self, form):
        checkin = form.cleaned_data['checkin']
        checkout = form.cleaned_data['checkout']

        # Validación de disponibilidad
        if Booking.objects.filter(
            room=self.object.room,
            state=Booking.NEW,
            checkin__lt=checkout,
            checkout__gt=checkin
        ).exclude(id=self.object.id).exists():
            form.add_error(None, "No hay disponibilidad para las fechas seleccionadas")
            return self.form_invalid(form)

        return super().form_valid(form)
    

class BookingAvailabilityAjaxView(View):

    def get(self, request):
        checkin = request.GET.get('checkin')
        checkout = request.GET.get('checkout')
        guests = request.GET.get('guests')
        query = request.GET.get('q', '').lower()

        if not (checkin and checkout and guests):
            return JsonResponse({'html': ''})

        days = (date.fromisoformat(checkout) - date.fromisoformat(checkin)).days

        available_rooms = get_available_rooms(checkin, checkout, int(guests))
        if query:
            filtered = {}
            for rt, rooms in available_rooms.items():
                matched_rooms = [
                    room for room in rooms
                    if query in room.name.lower() or query in rt.name.lower()
                ]
                if matched_rooms:
                    filtered[rt] = matched_rooms
            available_rooms = filtered

        is_search = bool(query)

        html = render_to_string(
            'bookings/available_rooms.html',
            {
                'available_rooms': available_rooms,
                'days': days,
                'checkin': checkin,
                'checkout': checkout,
                'guests': guests,
                'is_search': is_search,
            },
            request=request
        )

        return JsonResponse({'html': html})
    



class BookingCancelView(View):

    def post(self, request, pk):
        booking = get_object_or_404(Booking, pk=pk)

        if booking.state != Booking.DELETED:
            booking.state = Booking.DELETED
            booking.save()
            messages.success(request, f"La reserva {booking.code} fue cancelada.")

        return redirect(reverse_lazy('booking_list'))




