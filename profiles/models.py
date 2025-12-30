from django.db import models
from django.conf import settings

class Profile(models.Model):
    nom = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, unique=True)
    is_active = models.BooleanField(default=False)  # désactivé par défaut

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.nom} - {self.phone_number}"


