from django.urls import path
from . import views

urlpatterns = [
    # Conecta 'GET /api/reservations/count' a la vista get_reservation_count
    path('reservations/count', views.get_reservation_count, name='get_count'),
    
    # Conecta 'POST /api/reservations/create' a la vista create_reservation
    path('reservations/create', views.create_reservation, name='create_reservation'),
]