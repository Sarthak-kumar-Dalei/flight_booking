// open and close the menu on phones
var menuBtn = document.getElementById('menuBtn');
var navLinks = document.getElementById('navLinks');

if (menuBtn) {
    menuBtn.addEventListener('click', function () {
        navLinks.classList.toggle('open');
    });
}

// hide the messages after 4 seconds
var messages = document.querySelectorAll('.message');
setTimeout(function () {
    for (var i = 0; i < messages.length; i++) {
        messages[i].style.display = 'none';
    }
}, 4000);

// search date: do not allow past dates
var searchDate = document.getElementById('searchDate');
if (searchDate) {
    var today = new Date();
    var month = String(today.getMonth() + 1).padStart(2, '0');
    var day = String(today.getDate()).padStart(2, '0');
    searchDate.min = today.getFullYear() + '-' + month + '-' + day;
}

// booking page: show the total price when seats change
var bookForm = document.getElementById('bookForm');
if (bookForm) {
    var seatsInput = document.getElementById('id_seats_booked');
    var totalPrice = document.getElementById('totalPrice');
    var price = parseFloat(bookForm.dataset.price);

    seatsInput.max = Math.min(6, parseInt(bookForm.dataset.seats));

    seatsInput.addEventListener('input', function () {
        var seats = parseInt(seatsInput.value);
        if (isNaN(seats) || seats < 1) {
            seats = 1;
        }
        totalPrice.textContent = (price * seats).toFixed(2).replace('.00', '');
    });
}

// ticket page: print and cancel confirmation
var printBtn = document.getElementById('printBtn');
if (printBtn) {
    printBtn.addEventListener('click', function () {
        window.print();
    });
}

var cancelForm = document.getElementById('cancelForm');
if (cancelForm) {
    cancelForm.addEventListener('submit', function (event) {
        if (!confirm('Do you really want to cancel this booking?')) {
            event.preventDefault();
        }
    });
}
