from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from base.models import Flight


class Command(BaseCommand):
    help = 'Adds sample flights for the next 10 days'

    def handle(self, *args, **kwargs):
        # source, destination, airline, code, hour, minute, minutes of flight, price, seats
        routes = [
            ('Bhubaneswar', 'Delhi', 'IndiGo', '6E201', 6, 30, 140, 5200, 40),
            ('Bhubaneswar', 'Mumbai', 'Air India', 'AI340', 9, 15, 155, 5800, 35),
            ('Bhubaneswar', 'Bengaluru', 'Vistara', 'UK822', 13, 0, 130, 4900, 30),
            ('Delhi', 'Mumbai', 'IndiGo', '6E512', 7, 45, 125, 4100, 45),
            ('Delhi', 'Bengaluru', 'Air India', 'AI805', 11, 20, 170, 5600, 38),
            ('Mumbai', 'Bengaluru', 'Akasa Air', 'QP118', 15, 10, 100, 3200, 42),
            ('Kolkata', 'Hyderabad', 'IndiGo', '6E673', 17, 35, 135, 4500, 36),
            ('Chennai', 'Pune', 'SpiceJet', 'SG421', 19, 50, 110, 3600, 28),
        ]
        now = timezone.localtime()
        added = 0

        for day in range(1, 11):
            for src, dst, airline, code, hour, minute, mins, price, seats in routes:
                time = now.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=day)

                # forward flight and return flight (return flies 3 hours later)
                pairs = [
                    (src, dst, code, time),
                    (dst, src, code[:2] + str(int(code[2:]) + 1), time + timedelta(hours=3)),
                ]
                for a, b, number, when in pairs:
                    flight, created = Flight.objects.get_or_create(
                        flight_number=number,
                        departure=when,
                        defaults={
                            'airline': airline, 'source': a, 'destination': b,
                            'duration': mins, 'price': price, 'seats': seats,
                        },
                    )
                    if created:
                        added = added + 1
        self.stdout.write(self.style.SUCCESS(str(added) + ' flights added.'))
