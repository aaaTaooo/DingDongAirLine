'''
This piece of python code populate the database to the server
'''
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DDAirlineProject.settings')
import django
django.setup()
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import DDAirline.models as models

#=========Airports information=========
def set_airports():
    airports = [
        #Airport code, Airport name, Airport region
        ('NZNE', 'North Shore Dairy Flat Airport', 'Auckland North Shore'),
        ('NZRO', 'Rotorua Airport', 'Rotorua / Bay of Plenty'),
        ('NZCI', 'Tuuta Airport', 'Chatham Islands'),
        ('NZGB', 'Claris Airport', 'Great Barrier Island'),
        ('NZTL', 'Lake Tekapo Airport', 'Mackenzie District'),
        ('YMML', 'Melbourne Airport', 'Victoria, Australia'),
    ]
    for info in airports:
        print(info)
        a = models.Airport(*info)
        a.save()

#=========Set flight schedules=========
def set_schedules():
    start_date = datetime(2025,5,20)
    #set flight schedules
    flights = [
        #flight schedules are set every week
        #flight-number, from, to, departure, duration, seats, price, operate day
        ('DD101', 'NZNE', 'YMML', '09:45:00', '3:30:00', 6, 998.00, (4,)),
        ('DD102', 'YMML', 'NZNE', '15:30:00', '3:05:00', 6, 998.00,(6,)),
        ('DD201', 'NZNE', 'NZRO', '07:00:00', '0:45:00', 4, 198.00,(0,1,2,3,4,)),
        ('DD202', 'NZRO', 'NZNE', '08:10:00', '0:45:00', 4, 198.00,(0,1,2,3,4,)),
        ('DD203', 'NZNE', 'NZRO', '15:45:00', '0:45:00', 4, 178.00,(0,1,2,3,4,)),
        ('DD204', 'NZRO', 'NZNE', '20:00:00', '0:45:00', 4, 178.00,(0,1,2,3,4,)),
        ('DD301', 'NZNE', 'NZGB', '08:30:00', '0:45:00', 4, 98.00,(0,2,4,)),
        ('DD302', 'NZGB', 'NZNE', '09:30:00', '0:45:00', 4, 128.00,(1,3,5,)),
        ('DD401', 'NZNE', 'NZCI', '13:15:00', '1:35:00', 5, 238.00,(1,4,)),
        ('DD402', 'NZCI', 'NZNE', '11:45:00', '1:35:00', 5, 288.00,(2,5,)),
        ('DD501', 'NZNE', 'NZTL', '14:00:00', '1:15:00', 5, 688.00,(0,)),
        ('DD502', 'NZTL', 'NZNE', '09:30:00', '1:15:00', 5, 788.00,(1,)),
    ]
    #set timezone for each airport
    airport_timezone = {'NZNE':'Pacific/Auckland',
                        'NZRO':'Pacific/Auckland',
                        'NZGB':'Pacific/Auckland',
                        'NZTL':'Pacific/Auckland',
                        'NZCI':'Pacific/Chatham',
                        'YMML':'Australia/Melbourne',}

    schedule_id = 1
    for i in range(100):
        current_date = start_date + timedelta(days=i)
        weekday = current_date.weekday()

        for flight in flights:
            flit_num, ori, dest, dep_time, dura, seats, price, select_days = flight
            if weekday in select_days:
                origin = models.Airport.objects.get(code=ori)
                origin_timezone = ZoneInfo(airport_timezone[ori])
                destination = models.Airport.objects.get(code=dest)
                destination_timezone = ZoneInfo(airport_timezone[dest])

                #departure time with origin time zone
                departure_date = datetime.combine(current_date, datetime.strptime(dep_time, "%H:%M:%S").time()).replace(tzinfo=origin_timezone)

                #flight duration
                hours, minutes, seconds = map(int, dura.split(':'))
                flight_duration = timedelta(hours=hours, minutes=minutes, seconds=seconds)

                #Calculate arrival time with destination time zone
                arrival_date = (departure_date + flight_duration).astimezone(destination_timezone)

                #populate model data
                schedule = models.Schedule(
                    schedule_id=schedule_id,
                    flight_number=flit_num,
                    origin=origin,
                    destination=destination,
                    departure_date=departure_date,
                    arrival_date=arrival_date,
                    flight_duration=flight_duration,
                    seats=seats,
                    price=price
                )
                schedule.save()
                schedule_id += 1
    #total number of flight schedules
    print(schedule_id)

if __name__ == '__main__':
    set_airports()
    set_schedules()






















