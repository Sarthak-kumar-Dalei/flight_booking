# SkyBook: Flight Booking Web Application (Django)

Search flights, book tickets, view your ticket and manage (cancel) your bookings.

## Run on Windows
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py add_flights          (adds sample flights for the next 10 days)
    python manage.py createsuperuser      (to add your own flights at /admin/)
    python manage.py runserver

Open http://127.0.0.1:8000/

Run `add_flights` again after a few days to get flights for new dates.

## Open on your Android phone / any other device
1. Connect the phone and the computer to the same Wi-Fi.
2. Find the computer IP (Windows: `ipconfig`, look for IPv4, e.g. 192.168.1.5).
3. Run: `python manage.py runserver 0.0.0.0:8000`
4. On the phone browser open: http://192.168.1.5:8000/

## Use MySQL instead of SQLite
Open `myproject/settings.py`, follow the comment above the MySQL block, and run `pip install mysqlclient`.
(The seat lock `select_for_update` works fully on MySQL.)

## Run the tests
    python manage.py test

## Pages
- `/`                      home with search and upcoming flights
- `/search/`               search by source, destination and date
- `/flight/1/book/`        passenger details and booking (login needed)
- `/booking/1/`            ticket (only the owner can open it)
- `/my-bookings/`          your own bookings
- `/admin/`                add or edit flights and see all bookings

## Folder structure
    flight_booking/
      manage.py
      myproject/   settings.py, urls.py
      authen/      forms, views, urls, statics/css (auth.css), templates/authen
      base/        models, views, forms, urls, statics/css (home, flights, book, my_bookings, ticket),
                   templates/base, management/commands/add_flights.py
      static/      css (style.css, nav.css, footer.css), script.js, images/uploads
      templates/   main.html, nav.html
