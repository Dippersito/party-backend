from rest_framework import serializers
from .models import Reservation

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        # Asegúrate de que 'email' e 'instagram' están aquí
        # y 'phone' NO está.
        fields = ['id', 'name', 'email', 'instagram']