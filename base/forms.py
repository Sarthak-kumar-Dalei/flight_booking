from django import forms
from .models import Booking


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['passenger_name', 'passenger_age', 'passenger_phone', 'seats_booked']
        labels = {
            'passenger_name': 'Passenger name',
            'passenger_age': 'Age',
            'passenger_phone': 'Phone number',
            'seats_booked': 'Number of seats',
        }
