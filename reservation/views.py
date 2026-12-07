from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions,authentication
# Create your views here.
from reservation.serialiazer import BookingSerializer
from datetime import datetime,timedelta,time
from turf_management.models import Turf
from reservation.models import Booking

class BookingView(APIView):

    authentication_classes=[authentication.BasicAuthentication]
    permission_classes=[permissions.IsAuthenticated]

    def post(self,request):
        form_data=request.data
        serializer_instance=BookingSerializer(data=form_data)

        if serializer_instance.is_valid():

            cleaned_data=serializer_instance._validated_data

            match_date=cleaned_data.get("match_date")

            start_time=cleaned_data.get("start_time")

            duration=cleaned_data.get("duration")

            end_date_time=datetime.combine(match_date,start_time)+timedelta(hours=duration)

            end_time=end_date_time.time()

            turf_id=cleaned_data.get("turf")

            turf_object=Turf.objects.get(id=turf_id)

            if start_time >time(18,0):

                amount=turf_object.night_price*duration

            else:    

                amount=turf_object.day_price*duration

            booking_object=Booking.objects.filter(
                turf=cleaned_data.get("turf"),
                match_date=cleaned_data.get("match_date"),
                start_time__lt=end_time,  # old_start time lessthan new end time 
                end_time__gt=start_time  #new end time greater than old start time
            )   
            if booking_object.exists():
                return Response({"message":"slot is unavailable"})
            

            serializer_instance.save(end_time=end_time,amount=amount)

            return Response(serializer_instance.data)
        else:
            return Response(serializer_instance.errors)

class BookingSummaryView(APIView):
    def post(self,request):
        form_data=request.data

        turf=form_data.get("turf")
        match_date=datetime.strptime(form_data.get("match_date"),"%Y-%m-%d")
        bookings=Booking.objects.filter(turf=turf,match_date=match_date)
        serializer_instance=BookingSerializer(bookings,many=True)
        return Response(serializer_instance.data)
    