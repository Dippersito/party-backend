from django.db import models

class Reservation(models.Model):
    # Campo para el nombre, no puede estar vacío
    name = models.CharField(max_length=100, blank=False, null=False)
    
    # Campo para el email, no puede estar vacío y debe ser único
    email = models.EmailField(unique=True, blank=False, null=False)
    
    # Campo para Instagram, es opcional (puede estar vacío)
    instagram = models.CharField(max_length=100, blank=True, null=True)
    
    # Campo de fecha, se añade automáticamente
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.email})"