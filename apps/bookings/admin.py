from django.contrib import admin
from .models import Customer, RoomType, Room, Booking

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone')
    search_fields = ('name', 'email', 'phone')


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'max_guests')
    search_fields = ('name',)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name', 'room_type', 'description')
    list_filter = ('room_type',)
    search_fields = ('name', 'description')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('code', 'customer', 'room', 'state', 'checkin', 'checkout', 'guests', 'total', 'created')
    list_filter = ('state', 'room', 'checkin', 'checkout')
    search_fields = ('code', 'customer__name', 'room__name')
    date_hierarchy = 'checkin'
