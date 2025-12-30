from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    ROLE_CHOICES = [
        ("Gestionnaire_terrasse", "Gestionnaire terrasse"),
        ("Gestionnaire_restaurant", "Gestionnaire restaurant"),
        ("Gestionnaire_hotel", "Gestionnaire hôtel"),
        ("Gestionnaire_principal", "Gestionnaire principal"),
        ("Administrateur_IT", "Administrateur IT"),
        ("Directeur", "Directeur"),
    ]

    GENRE_CHOICES = [
        ("M", "Masculin"),
        ("F", "Féminin"),
    ]

    # Informations personnelles (TOUTES obligatoires)
    nom = models.CharField(max_length=50)
    post_nom = models.CharField(max_length=50)  # ✅ obligatoire
    prenom = models.CharField(max_length=50)
    genre = models.CharField(max_length=1, choices=GENRE_CHOICES)

    # Contact
    telephone = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(unique=True)

    # Rôle
    role = models.CharField(
        max_length=50,
        choices=ROLE_CHOICES,
        default="Gestionnaire_hotel"
    )

    # Authentification
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "nom", "post_nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.post_nom} {self.prenom} ({self.get_role_display()})"
