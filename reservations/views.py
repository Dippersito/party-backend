from django.conf import settings
from django.db import IntegrityError
# Importamos la clase para enviar emails HTML
from django.core.mail import EmailMultiAlternatives
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Reservation
from .serializers import ReservationSerializer

@api_view(['GET'])
def get_reservation_count(request):
    """
    Vista para obtener el número de cupos restantes.
    Responde a GET /api/reservations/count
    """
    try:
        # 1. Obtiene el total de cupos desde settings.py
        total_spots = settings.LISTENING_PARTY_TOTAL_SPOTS
        
        # 2. Cuenta cuántas reservas ya existen en la base de datos
        reserved_count = Reservation.objects.count()
        
        # 3. Calcula los restantes
        remaining = total_spots - reserved_count
        
        # 4. Asegura que el contador nunca sea negativo
        if remaining < 0:
            remaining = 0
            
        # 5. Devuelve la respuesta en formato JSON
        return Response({"remaining": remaining}, status=status.HTTP_200_OK)
    
    except Exception as e:
        # Manejo de cualquier error inesperado en el servidor
        print(f"Error en get_reservation_count: {e}")
        return Response({"error": "Error interno del servidor"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
def create_reservation(request):
    """
    Vista para crear una nueva reserva.
    Responde a POST /api/reservations/create
    """
    
    # --- 1. Verificación de Cupos ---
    total_spots = settings.LISTENING_PARTY_TOTAL_SPOTS
    reserved_count = Reservation.objects.count()
    
    if reserved_count >= total_spots:
        # Si ya no hay cupos, rechaza la petición inmediatamente
        return Response({"error": "¡Lo sentimos, todas las pulseras se han agotado, comunícate con el organizador! 940183490"}, status=status.HTTP_400_BAD_REQUEST)

    # --- 2. Validación de Datos ---
    serializer = ReservationSerializer(data=request.data)
    
    if serializer.is_valid():
        try:
            # --- 3. Guardar en la Base de Datos ---
            reservation = serializer.save()
            
            # --- 4. Lógica de Enviar Correo de Confirmación (HTML) ---
            try:
                subject = '¡Tu reserva para el Listening Party está confirmada!'
                
                # --- URLs ---
                # ⬇️ ¡DEBES REEMPLAZAR ESTA URL POR LA DE TU IMAGEN SUBIDA! ⬇️
                IMAGE_URL = 'https://i.imgur.com/wrhMggB.jpeg'
                LOCATION_URL = 'https://maps.app.goo.gl/dcHkQ1RAbjMp7p6B8'

                # --- VERSIÓN TEXTO PLANO (para clientes de email antiguos) ---
                text_content = f"""
¡Hola, {reservation.name}!
Tu lugar para el LISTENING PARTY está oficialmente reservado.
Estamos guardando una pulsera para ti.

Detalles:
- Evento: PERDIDO EN EL FINDE - LISTENING PARTY
- Fecha: 5 de Diciembre, 8:00 pm
- Lugar: Residencial los Olmos E1 - JLByR
- Ver ubicación: {LOCATION_URL}

¡Nos vemos ahí!
"""

                # --- VERSIÓN HTML (El correo principal con estilos) ---
                html_content = f"""
<html style="font-family: Arial, sans-serif; background-color: #050508; color: #FAFAFA;">
<body style="margin: 0; padding: 20px;">
    <div style="max-width: 600px; margin: auto; background-color: #111; border-radius: 12px; padding: 30px; border: 1px solid #333;">
        
        <div style="text-align: center;">
            <!-- IMAGEN DEL ÁLBUM -->
            <img src="{IMAGE_URL}" alt="Portada - Perdido en el Finde" style="width: 150px; height: 150px; border-radius: 8px; border: 1px solid #555; margin-bottom: 20px;">
        </div>
        
        <h1 style="font-family: 'Divine', Arial, sans-serif; color: #FAFAFA; text-align: center;">¡Reserva Confirmada!</h1>
        
        <p style="font-size: 16px; line-height: 1.6; color: #B0B0B0;">¡Hola, {reservation.name}!</p>
        <p style="font-size: 16px; line-height: 1.6; color: #B0B0B0;">
            No te vas a quedar 'PERDIDO EN EL FINDE'. Tu lugar para el LISTENING PARTY está oficialmente reservado.
        </p>
        
        <div style="background-color: #050508; padding: 20px; border-radius: 8px; margin-top: 25px; margin-bottom: 30px;">
            <h3 style="color: #FAFAFA; margin-top: 0;">Detalles del Evento:</h3>
            <p style="color: #B0B0B0; margin: 5px 0;"><strong>Evento:</strong> PERDIDO EN EL FINDE - LISTENING PARTY</p>
            <p style="color: #B0B0B0; margin: 5px 0;"><strong>Fecha:</strong> 5 de Diciembre, 8:00 pm</p>
            <p style="color: #B0B0B0; margin: 5px 0;"><strong>Lugar:</strong> Residencial los Olmos E1 - JLByR</p>
            <p style="color: #B0B0B0; margin: 5px 0;"><strong>Registrado como:</strong> {reservation.email}</p>
        </div>
        
        <!-- BOTÓN DE UBICACIÓN -->
        <div style="text-align: center;">
            <a href="{LOCATION_URL}" target="_blank" style="background-color: #F400A1; color: #FFFFFF; padding: 14px 28px; text-decoration: none; border-radius: 8px; font-weight: bold; font-size: 16px; display: inline-block;">
                VER UBICACIÓN EN MAPS
            </a>
        </div>

    </div>
</body>
</html>
"""

                from_email = settings.DEFAULT_FROM_EMAIL
                recipient_list = [reservation.email]
                
                # Usamos EmailMultiAlternatives para enviar ambas versiones
                msg = EmailMultiAlternatives(subject, text_content, from_email, recipient_list)
                msg.attach_alternative(html_content, "text/html")
                msg.send(fail_silently=False)

            
            except Exception as email_error:
                # Si el email falla, la reserva NO se cancela.
                # Solo imprimimos el error en la consola del backend.
                print(f"Error al enviar email a {reservation.email}: {email_error}")
            # --- Fin de la lógica de correo ---

            # --- 5. Respuesta Exitosa al Frontend ---
            # Calcula el nuevo número de cupos restantes
            new_remaining = total_spots - (reserved_count + 1)
            
            # Devuelve los datos al frontend para el modal de éxito
            return Response({
                "name": reservation.name,
                "email": reservation.email,
                "newRemaining": new_remaining
            }, status=status.HTTP_201_CREATED)
            
        except IntegrityError:
            # Esto ocurre si el email ya existe (gracias a 'unique=True' en models.py)
            return Response({"error": "Este correo electrónico ya fue registrado."}, status=status.HTTP_409_CONFLICT)
    
    else:
        # --- 6. Error de Validación ---
        # ¡AÑADE ESTA LÍNEA PARA DEPURAR!
        print("ERROR DE SERIALIZER:", serializer.errors)
        # ------------------------------------
        # Si los datos no son válidos (ej. email vacío o formato incorrecto)
        # Devuelve los errores específicos al frontend
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)