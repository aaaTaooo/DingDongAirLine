import json
import random
import string
from datetime import datetime
from zoneinfo import ZoneInfo
from django.http import JsonResponse
from django.shortcuts import render
from django.utils.timezone import make_aware
from django.views.decorators.csrf import csrf_exempt
from DDAirline import models
from DDAirline.models import Schedule, Customer, Booking

#Airport timezone mapping
airport_timezone = {'NZNE': 'Pacific/Auckland',
                    'NZRO': 'Pacific/Auckland',
                    'NZGB': 'Pacific/Auckland',
                    'NZTL': 'Pacific/Auckland',
                    'NZCI': 'Pacific/Chatham',
                    'YMML': 'Australia/Melbourne', }

# Create your views here.
def hello(request):
    return JsonResponse({'status': 'ok', 'message': 'hello'})
#Home page
def index(request):
    return render(request, 'home.html', {})

#back end point to return all the airport information
@csrf_exempt
def airports(request):
    response = {}
    entries = models.Airport.objects.all()
    for entry in entries:
        response[entry.code] = entry.name, entry.region
    return JsonResponse(response)

#back end point to return all the scheduled flights information
@csrf_exempt
def routes(request):
    entries = models.Schedule.objects.all()
    routes_list = []
    for entry in entries:
        routes_list.append({
            'flight_number': entry.flight_number,
            'from': entry.origin.name,
            'to': entry.destination.name,
            'departure': entry.departure_date.strftime('%Y-%m-%d %H:%M'),
            'arrival': entry.arrival_date.strftime('%Y-%m-%d %H:%M'),
            'duration': str(entry.flight_duration),
            'seats': entry.seats,
        })
    return JsonResponse(routes_list)

#back end point to return searched flights information
@csrf_exempt
def search_flights(request):
    flights = Schedule.objects.all()
    #search keys
    departure = request.GET.get('from')
    arrival = request.GET.get('to')
    date = request.GET.get('date')
    #filter flights by departure, arrival and selected date
    if departure:
        flights = flights.filter(origin__code=departure)
    if arrival:
        flights = flights.filter(destination__code=arrival)
    try:
        if date:
            select_date = datetime.strptime(date, '%Y-%m-%d').date()
            flights = flights.filter(departure_date__date=select_date)
    except ValueError:
        return JsonResponse({'success': False, 'error': 'Invalid date format'})

    results = []
    for flight in flights:
        #form the departure and arrival time with timezone
        departure_timezone = flight.departure_date.astimezone(ZoneInfo(airport_timezone[flight.origin.code]))
        arrival_timezone = flight.arrival_date.astimezone(ZoneInfo(airport_timezone[flight.destination.code]))
        results.append({
            'flight_number': flight.flight_number,
            'from': flight.origin.code,
            'from_name': flight.origin.name,
            'to': flight.destination.code,
            'to_name': flight.destination.name,
            'departure': departure_timezone.strftime('%Y-%m-%d %H:%M'),
            'arrival': arrival_timezone.strftime('%Y-%m-%d %H:%M'),
            'duration': str(flight.flight_duration),
            'remaining': flight.seats - flight.booking_set.count(),
            'price': str(flight.price),
        })
    return JsonResponse(results, safe=False)

#back end point to create booking data and return booking information
@csrf_exempt
def book_flight(request):
    #sort all the data sent from front end
    data = json.loads(request.body)
    flight_number = data.get('flight_number')
    title = data.get('title')
    first_name = data.get('first_name')
    last_name = data.get('last_name')
    gender = data.get('gender')
    email = data.get('email')
    departure = data.get('departure_date')

    # create customer information data
    customer, created = Customer.objects.get_or_create(
        email=email,
        defaults={'customer_id': Customer.objects.count() + 1,
                  'first_name': first_name,
                  'last_name': last_name,
                  'gender': gender,
                  'title': title}
    )

    #if the email is already registered, update the user information
    if not created:
        customer.title = title
        customer.first_name = first_name
        customer.last_name = last_name
        customer.gender = gender
        customer.save()

    #find the flight schedule
    departure_date = datetime.strptime(departure, '%Y-%m-%d %H:%M').date()

    schedule = Schedule.objects.filter(
        flight_number=flight_number,
        departure_date__date=departure_date
    ).first()
    # check remaining seats
    if Booking.objects.filter(schedule_id=schedule).count() >= schedule.seats:
        return JsonResponse({'success': False, 'error': 'Flight is not available'})

    #generate unique booking reference
    reference = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    while Booking.objects.filter(booking_reference=reference).exists():
        reference = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

    #create the booking object
    Booking.objects.create(schedule_id=schedule,
                           customer_id=customer,
                           booking_reference=reference)

    #form the departure and arrival time with timezone
    departure_timezone = schedule.departure_date.astimezone(ZoneInfo(airport_timezone[schedule.origin.code]))
    arrival_timezone = schedule.arrival_date.astimezone(ZoneInfo(airport_timezone[schedule.destination.code]))

    #send the booking data to the front end
    return JsonResponse({'success': True, 'reference': reference, 'invoice': {
        'name': f"{customer.title} {customer.first_name} {customer.last_name}",
        'email': customer.email,
        'flight_number': schedule.flight_number,
        'from': schedule.origin.name,
        'to': schedule.destination.name,
        'departure': departure_timezone.strftime('%Y-%m-%d %H:%M'),
        'arrival': arrival_timezone.strftime('%Y-%m-%d %H:%M'),
        'duration': str(schedule.flight_duration),
        'price': str(schedule.price),
    }})

#back end point to search for existing bookings
@csrf_exempt
def view_booking(request):
    # sort the search keys sent from front end
    data = json.loads(request.body)
    email = data.get('email')
    reference = data.get('reference')

    #search key check (at least one key)
    if not email and not reference:
        return JsonResponse({'success': False, 'error': 'Please enter at least one field to search'})
    bookings = Booking.objects.all()

    # searching by the search keys
    if email:
        bookings = bookings.filter(customer_id__email=email)
    if reference:
        bookings = bookings.filter(booking_reference=reference)
    if not bookings.exists():
        return JsonResponse({'success': False, 'error': 'No matched booking found.'})

    results = []
    for booking in bookings:
        #form the departure time with timezone
        code = booking.schedule_id.origin.code
        departure_timezone = booking.schedule_id.departure_date.astimezone(ZoneInfo(airport_timezone[code]))
        results.append({'flight': booking.schedule_id.flight_number,
                        'from': booking.schedule_id.origin.name,
                        'to': booking.schedule_id.destination.name,
                        'departure': departure_timezone.strftime('%Y-%m-%d %H:%M'),
                        'reference': booking.booking_reference,
                        })
    return JsonResponse({'success': True, 'results': results})

#back end point to delete existing booking
@csrf_exempt
def cancel_booking(request):
    #sort the deleting keys sent from front end
    data = json.loads(request.body)
    email = data.get('email')
    reference = data.get('reference')

    #deleting with any of the key
    bookings = Booking.objects.all()
    if email:
        bookings = bookings.filter(customer_id__email=email)
    if reference:
        bookings = bookings.filter(booking_reference=reference)

    try:
        booking = bookings.first()
        booking.delete()
        return JsonResponse({'success': True})
    except Booking.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Booking not found'})
