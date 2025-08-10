from django.db import models

# Create your models here.
#=========Airport Model=========
#Hold airport code, airport name, and airport region (for timezone purpose)
class Airport(models.Model):
    code = models.CharField(max_length=4, primary_key=True)
    name = models.CharField(max_length=55)
    region = models.CharField(max_length=55)
    class Meta:
        db_table = 'Airport'

#=========Schedule Model=========
#Hold details for each airline schedule
class Schedule(models.Model):
    schedule_id = models.IntegerField(primary_key=True)
    flight_number = models.CharField(max_length=5)
    origin = models.ForeignKey('Airport',
                               related_name='origin',
                               on_delete=models.CASCADE)
    destination = models.ForeignKey('Airport',
                                    related_name='destination',
                                    on_delete=models.CASCADE)
    departure_date = models.DateTimeField()
    arrival_date = models.DateTimeField()
    flight_duration = models.DurationField()
    seats = models.IntegerField(default=0)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=99.00)
    class Meta:
        db_table = 'Schedule'

#=========Customer Model=========
#Hold customer details, I decided not to populate random customer information
#I choose to save the customer's details when they book the flight
class Customer(models.Model):
    customer_id = models.IntegerField(primary_key=True)
    title = models.CharField(max_length=10)
    first_name = models.CharField(max_length=25)
    last_name = models.CharField(max_length=25)
    gender = models.CharField(max_length=1, choices=[('m', 'Male'), ('f', 'Female')])
    email = models.EmailField(unique=True)
    class Meta:
        db_table = 'Customer'

#=========Booking Model=========
#The booking model holds the schedule id, customer id, booking time and reference
#for the convenience of searching and deleting
class Booking(models.Model):
    #booking_id = models.IntegerField(primary_key=True)
    schedule_id = models.ForeignKey('Schedule',on_delete=models.CASCADE)
    customer_id = models.ForeignKey('Customer',on_delete=models.CASCADE)
    booking_time = models.DateTimeField(default='2000-01-01 00:00:00.0')
    booking_reference = models.CharField(max_length=12, unique=True)
    class Meta:
        db_table = 'Booking'