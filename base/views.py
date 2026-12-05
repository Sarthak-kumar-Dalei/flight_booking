from datetime import datetime
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.utils import timezone
from .models import Flight, Booking
from .forms import BookingForm


def get_cities():
    # city names for the suggestion list in the search box
    cities = set(Flight.objects.values_list('source', flat=True))
    cities = cities | set(Flight.objects.values_list('destination', flat=True))
    return sorted(cities)


def home(request):
    upcoming = Flight.objects.filter(departure__gt=timezone.now()).order_by('departure')[:6]
    return render(request, 'base/home.html', {'upcoming': upcoming, 'cities': get_cities()})


def search(request):
    source = request.GET.get('source', '').strip()
    destination = request.GET.get('destination', '').strip()
    date_text = request.GET.get('date', '').strip()

    # only flights that have not left yet
    flights = Flight.objects.filter(departure__gt=timezone.now()).order_by('departure')

    if source:
        flights = flights.filter(source__icontains=source)
    if destination:
        flights = flights.filter(destination__icontains=destination)
    if date_text:
        try:
            date = datetime.strptime(date_text, '%Y-%m-%d').date()
            flights = flights.filter(departure__date=date)
        except ValueError:
            messages.error(request, 'Please enter a valid date.')

    paginator = Paginator(flights, 8)
    page = paginator.get_page(request.GET.get('page'))

    # keep the search when moving to the next page
    params = request.GET.copy()
    params.pop('page', None)

    return render(request, 'base/search.html', {
        'page': page,
        'total': paginator.count,
        'cities': get_cities(),
        'query_string': params.urlencode(),
    })


@login_required
def book_flight(request, pk):
    flight = get_object_or_404(Flight, pk=pk)

    if flight.departure <= timezone.now():
        messages.error(request, 'This flight has already left.')
        return redirect('base:home')

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            seats = form.cleaned_data['seats_booked']
            booking = None

            # Everything inside this block happens together or not at all.
            # select_for_update() locks the flight row, so if two people
            # book the last seat at the same time, the second one waits and
            # then sees that no seats are left.
            with transaction.atomic():
                locked_flight = Flight.objects.select_for_update().get(pk=pk)
                if seats <= locked_flight.seats:
                    booking = form.save(commit=False)
                    booking.user = request.user
                    booking.flight = locked_flight
                    booking.save()
                    locked_flight.seats = locked_flight.seats - seats
                    locked_flight.save()

            if booking is None:
                messages.error(request, 'Sorry, only ' + str(Flight.objects.get(pk=pk).seats) + ' seat(s) are left.')
            else:
                messages.success(request, 'Booking confirmed! Have a nice flight.')
                return redirect('base:booking_detail', pk=booking.pk)
    else:
        form = BookingForm()

    return render(request, 'base/book.html', {'flight': flight, 'form': form})


@login_required
def my_bookings(request):
    # a user sees only his own bookings
    bookings = Booking.objects.filter(user=request.user).select_related('flight').order_by('-booked_on')
    return render(request, 'base/my_bookings.html', {'bookings': bookings})


@login_required
def booking_detail(request, pk):
    # ownership check: the booking must belong to the logged in user
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    return render(request, 'base/booking_detail.html', {'booking': booking})


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    if request.method == 'POST' and booking.status == 'Confirmed':
        with transaction.atomic():
            flight = Flight.objects.select_for_update().get(pk=booking.flight.pk)
            flight.seats = flight.seats + booking.seats_booked
            flight.save()
            booking.status = 'Cancelled'
            booking.save()
        messages.success(request, 'Booking ' + booking.reference() + ' is cancelled.')
    return redirect('base:booking_detail', pk=pk)
