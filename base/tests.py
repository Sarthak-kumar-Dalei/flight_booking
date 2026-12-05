from datetime import timedelta
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth.models import User
from .models import Flight, Booking


def make_flight(number, source, destination, days=3, seats=5):
    return Flight.objects.create(
        flight_number=number, airline='TestAir', source=source, destination=destination,
        departure=timezone.now() + timedelta(days=days), duration=120, price=1000, seats=seats,
    )


class FlightTests(TestCase):

    def setUp(self):
        self.sam = User.objects.create_user('sam', 'sam@test.com', 'pass12345')
        self.ria = User.objects.create_user('ria', 'ria@test.com', 'pass12345')
        self.flight = make_flight('TA100', 'Bhubaneswar', 'Delhi', seats=5)
        self.other = make_flight('TA200', 'Mumbai', 'Pune', days=5)
        self.old = make_flight('TA300', 'Bhubaneswar', 'Delhi', days=-2)

    def login(self, username='sam'):
        self.client.login(username=username, password='pass12345')

    def book(self, seats=1, flight=None):
        flight = flight or self.flight
        return self.client.post(reverse('base:book_flight', args=[flight.pk]), {
            'passenger_name': 'Test Passenger', 'passenger_age': 25,
            'passenger_phone': '9999999999', 'seats_booked': seats,
        })

    # ---- search ----
    def test_search_by_source_and_destination(self):
        response = self.client.get(reverse('base:search'), {'source': 'bhubaneswar', 'destination': 'delhi'})
        self.assertContains(response, 'TA100')
        self.assertNotContains(response, 'TA200')

    def test_search_by_date(self):
        date = timezone.localtime(self.other.departure).date().isoformat()
        response = self.client.get(reverse('base:search'), {'date': date})
        self.assertContains(response, 'TA200')
        self.assertNotContains(response, 'TA100')

    def test_past_flights_are_hidden(self):
        response = self.client.get(reverse('base:search'))
        self.assertNotContains(response, 'TA300')

    # ---- booking ----
    def test_booking_needs_login(self):
        response = self.client.get(reverse('base:book_flight', args=[self.flight.pk]))
        self.assertEqual(response.status_code, 302)

    def test_booking_creates_row_and_reduces_seats(self):
        self.login()
        self.book(seats=2)
        booking = Booking.objects.get(user=self.sam)
        self.assertEqual(booking.flight, self.flight)
        self.flight.refresh_from_db()
        self.assertEqual(self.flight.seats, 3)

    def test_cannot_book_more_than_available_seats(self):
        self.login()
        self.book(seats=6)
        self.assertEqual(Booking.objects.count(), 0)

    def test_last_seat_can_be_booked_only_once(self):
        self.flight.seats = 1
        self.flight.save()
        self.login('sam')
        self.book(seats=1)
        self.login('ria')
        self.book(seats=1)
        self.assertEqual(Booking.objects.count(), 1)
        self.flight.refresh_from_db()
        self.assertEqual(self.flight.seats, 0)

    def test_cannot_book_a_flight_that_has_left(self):
        self.login()
        self.book(flight=self.old)
        self.assertEqual(Booking.objects.count(), 0)

    # ---- privacy ----
    def test_my_bookings_shows_only_own_bookings(self):
        Booking.objects.create(user=self.sam, flight=self.flight, passenger_name='Sam Passenger', passenger_age=30, passenger_phone='1')
        Booking.objects.create(user=self.ria, flight=self.flight, passenger_name='Ria Passenger', passenger_age=28, passenger_phone='2')
        self.login('sam')
        response = self.client.get(reverse('base:my_bookings'))
        self.assertContains(response, 'Sam Passenger')
        self.assertNotContains(response, 'Ria Passenger')

    def test_user_cannot_view_another_users_booking(self):
        booking = Booking.objects.create(user=self.ria, flight=self.flight, passenger_name='Ria', passenger_age=28, passenger_phone='2')
        self.login('sam')
        response = self.client.get(reverse('base:booking_detail', args=[booking.pk]))
        self.assertEqual(response.status_code, 404)

    def test_user_cannot_cancel_another_users_booking(self):
        booking = Booking.objects.create(user=self.ria, flight=self.flight, passenger_name='Ria', passenger_age=28, passenger_phone='2')
        self.login('sam')
        response = self.client.post(reverse('base:cancel_booking', args=[booking.pk]))
        self.assertEqual(response.status_code, 404)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'Confirmed')

    # ---- cancel ----
    def test_cancel_gives_seats_back_only_once(self):
        self.login()
        self.book(seats=2)
        booking = Booking.objects.get(user=self.sam)
        self.client.post(reverse('base:cancel_booking', args=[booking.pk]))
        self.client.post(reverse('base:cancel_booking', args=[booking.pk]))
        booking.refresh_from_db()
        self.flight.refresh_from_db()
        self.assertEqual(booking.status, 'Cancelled')
        self.assertEqual(self.flight.seats, 5)
