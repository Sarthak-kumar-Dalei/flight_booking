from django.contrib import admin
from .models import Flight, Booking


class FlightAdmin(admin.ModelAdmin):
    list_display = ['flight_number', 'airline', 'source', 'destination', 'departure', 'price', 'seats']
    search_fields = ['flight_number', 'source', 'destination']
    list_filter = ['airline']


class BookingAdmin(admin.ModelAdmin):
    list_display = ['id', 'passenger_name', 'user', 'flight', 'seats_booked', 'status']
    list_filter = ['status']


admin.site.register(Flight, FlightAdmin)
admin.site.register(Booking, BookingAdmin)
