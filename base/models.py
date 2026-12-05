from datetime import timedelta
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


class Flight(models.Model):
    flight_number = models.CharField(max_length=10)
    airline = models.CharField(max_length=50)
    source = models.CharField(max_length=50)
    destination = models.CharField(max_length=50)
    departure = models.DateTimeField()
    duration = models.PositiveIntegerField(default=120, help_text='Flight time in minutes')
    price = models.DecimalField(max_digits=8, decimal_places=2)
    seats = models.PositiveIntegerField(help_text='Seats still available')

    def arrival(self):
        return self.departure + timedelta(minutes=self.duration)

    def duration_text(self):
        return str(self.duration // 60) + 'h ' + str(self.duration % 60) + 'm'

    def __str__(self):
        return self.flight_number + ': ' + self.source + ' to ' + self.destination


class Booking(models.Model):
    STATUS_CHOICES = (
        ('Confirmed', 'Confirmed'),
        ('Cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='bookings')
    passenger_name = models.CharField(max_length=100)
    passenger_age = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    passenger_phone = models.CharField(max_length=15)
    seats_booked = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(6)])
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Confirmed')
    booked_on = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        return self.flight.price * self.seats_booked

    def reference(self):
        # booking code shown on the ticket, for example FB00012
        return 'FB' + str(self.pk).zfill(5)

    def __str__(self):
        return self.reference() + ' - ' + self.passenger_name
