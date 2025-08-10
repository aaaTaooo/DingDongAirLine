window.onload = function () {
    loadAirportOptions();
};

//Update the origin airport options for FROM selector
function loadAirportOptions() {
    //fetch data from server through '/api/airports/'
    fetch('/api/airports/')
        .then(res => res.json())
        .then(data => {
            const fromSelect = document.getElementById('from_selector');
            for (let code in data) {
                const option = document.createElement('option');
                option.value = code;
                option.textContent = data[code][0];   //only display airport's name
                fromSelect.appendChild(option);
            }
        });
}

//if user select any origin airport then update the available airport options for TO selector
document.getElementById('from_selector').addEventListener('change', updateToOptions);

function updateToOptions() {
    const from = document.getElementById('from_selector').value;
    const to = document.getElementById('to_selector');
    //reset the TO selector
    to.innerHTML = '<option value="">-- Select --</option>';

    //fetch all the airlines that departure from the selected origin
    fetch(`/api/search_flights/?from=${from}`)
        .then(res => res.json())
        .then(data => {
            const destinations = new Set();
            const destination_names = {};

            //filter all the possible destination
            data.forEach(flight => {
                destinations.add(flight.to);
                destination_names[flight.to] = flight.to_name;
            });
            destinations.forEach(code => {
                const option = document.createElement('option');
                option.value = code;
                option.textContent = destination_names[code];    //only display airport's name
                to.appendChild(option);
            })
        })
}

//date selector
flatpickr("#date_selector", {
    minDate: "today",
    //allowing user to book flights for 100 days from today
    maxDate: new Date().fp_incr(100),
    dateFormat: "Y-m-d",
    disableMobile: true
});

//Search flight function for Search button on the webpage
function searchFlights() {
    document.getElementById('invoice_section').style.display = 'none';
    //fetch the value from selectors
    const from = document.getElementById('from_selector').value;
    const to = document.getElementById('to_selector').value;
    const date = document.getElementById('date_selector').value;

    //fetch all the airlines that meet the selected origin, destination, or date
    fetch(`/api/search_flights/?from=${from}&to=${to}&date=${date}`)
        .then(res => res.json())
        .then(data => {
            //select html elements and clean previous html display
            const tbody = document.querySelector('#flight_table tbody');
            const table = document.getElementById('flight_table');
            const note = document.getElementById('limit_note');
            //keep the website clean
            tbody.innerHTML = '';
            note.textContent = '';
            note.style.display = 'none';
            table.style.display = 'none';

            //display limits. if nothing found, display no results, if more than 15 flights found omit the rest.
            if (data.length === 0) {
                note.textContent = 'No flights found';
                note.style.display ='block';
                return;
            } else if (data.length > 15) {
                note.textContent = 'ATTENTION: More results omitted. Narrow your search to see more detailed flights information';
                note.style.display ='block';
            }
            const display_flights = data.slice(0, 15);

            ////display all the results with a book button
            display_flights.forEach(f => {
                const btn = f.remaining > 0
                    ? `<button onclick="bookFlight('${f.flight_number}', '${f.price}', '${f.from_name}', '${f.to_name}', '${f.departure}', '${f.arrival}')">Book</button>`
                    : `<button disabled>Full</button>`;
                const row = `
                        <tr>
                            <td>${f.flight_number}</td>
                            <td>${f.from_name}</td>
                            <td>${f.to_name}</td>
                            <td>${f.departure}</td>
                            <td>${f.arrival}</td>
                            <td>${f.duration}</td>
                            <td>${f.remaining}</td>
                            <td>$${f.price} (NZD)</td>
                            <td>${btn}</td>
                        </tr>`;
                tbody.insertAdjacentHTML('beforeend', row);
            });
            table.style.display = 'table';
        });
}

let current_flight = null;
//this bookFlight function serve the button after each flight displayed on the search table
function bookFlight(flight_number, price, from_name, to_name, dep, arr) {
    //it triggers the booking form on the webpage
    document.getElementById('booking_form').style.display = 'block';
    document.getElementById('invoice_section').style.display = 'none';
    //display select flight information on the booking form
    current_flight = flight_number;
    document.getElementById('selected_flight').textContent = `${flight_number} (${from_name} → ${to_name})`;
    document.getElementById('booking_message').textContent = '';
    //pass the information for invoice display
    document.getElementById('invoice_flight').textContent = flight_number;
    document.getElementById('invoice_from').textContent = from_name;
    document.getElementById('invoice_to').textContent = to_name;
    document.getElementById('invoice_departure').textContent = dep;
    document.getElementById('invoice_arrival').textContent = arr;
    document.getElementById('invoice_price').textContent = price;
}

//this function serves the booking button after the booking form
function confirmBooking() {
    const msg = document.getElementById('booking_message');
    //get these three user inputs for validation check
    const first_name = document.getElementById('first_input').value.trim();
    const last_name = document.getElementById('last_input').value.trim();
    const email = document.getElementById('email_input').value.trim();
    //reset error message section
    msg.textContent = '';
    //input validation
    if (!first_name) {
        msg.textContent = 'First name is required';
        return;
    }
    if (!last_name) {
        msg.textContent = 'Last name is required';
        return;
    }
    const email_format = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!email_format.test(email)) {
        msg.textContent = 'Invalid email address';
        return;
    }
    //send checked data to back end
    const data = {
        flight_number: current_flight,
        title: document.getElementById('title_input').value,
        first_name: first_name,
        last_name: last_name,
        gender: document.getElementById('gender_input').value,
        email: email,
        departure_date: document.getElementById('invoice_departure').textContent
    };

    //send the booking data and update the invoice information
    fetch('/api/book_flight/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(data)
    })
        .then(res => res.json())
        .then(result => {
            const msg = document.getElementById('success_message');
            if (result.success) {
                document.getElementById('booking_message').textContent = '';
                document.getElementById('invoice_reference').textContent = result.reference;
                document.getElementById('invoice_name').textContent = result.invoice.name;
                document.getElementById('invoice_email').textContent = result.invoice.email;
                document.getElementById('invoice_duration').textContent = result.invoice.duration;
                msg.textContent = 'Your flight has been booked successfully!';
                //close the booking form
                closeBookingForm()
                //update the search flights table (mainly for the remaining seats and book button)
                searchFlights();
                //display the invoice
                document.getElementById('invoice_section').style.display = 'block';
            } else {
                msg.textContent = 'ERROR:' + result.error;
            }
        });
}

//remove the booking form, serves the cancel button after the booking form
function closeBookingForm() {
    document.getElementById('booking_form').style.display = 'none';
    current_flight = null;
}

//this function serves the search button in the manage booking section
function manageBooking() {
    //keep the invoice display off
    document.getElementById('invoice_section').style.display = 'none'
    //read user input
    const email = document.getElementById('manage_email').value.trim();
    const reference = document.getElementById('manage_reference').value.trim();
    //check validation, user needs to enter at least one section
    if (!email && !reference) {
        document.getElementById('manage_message').textContent = 'Please enter email or reference.';
        return;
    }

    //send the search keys to back end
    fetch('/api/view_booking/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email: email, reference: reference})
    })
        //the back will send a response with success or error
        .then(res => res.json())
        .then(data => {
            const msg = document.getElementById('manage_message');
            //if success true
            if (data.success) {
                const bookings = data.results;
                msg.innerHTML = '';
                //display all the results with a cancel button
                bookings.forEach(booking => {
                    msg.innerHTML += `Booking found: <strong>${booking.flight}</strong> (${booking.from} → ${booking.to})<br>
                                    Departure: ${booking.departure}<br>
                                    <button onclick="cancelBooking('${booking.reference}')">Cancel</button><br><br>`;
                })
            } else {  //if success false
                msg.textContent = data.error;
            }
        });
}

//serves the cancel booking button (not the close booking form button)
function cancelBooking(reference) {
    //keep the invoice display off
    document.getElementById('invoice_section').style.display = 'none'
    //use email and reference as the keys send to the back end
    const email = document.getElementById('manage_email').value;
    fetch('/api/cancel/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({email: email, reference: reference})
    })
        .then(res => res.json())
        .then(data => {
            //display the delete result
            const msg = document.getElementById('manage_message');
            msg.textContent = data.success ? 'Booking cancelled!' : 'Error:' + data.error;
        });
}

