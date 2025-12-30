from django.db import models
from django.conf import settings


class TypeChambre(models.Model):
    VIP = 'VIP'
    ORDINAIRE = 'ORDINAIRE'

    TYPE_CHOICES = [
        (VIP, 'VIP'),
        (ORDINAIRE, 'Ordinaire'),
    ]

    nom = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        unique=True
    )

    def __str__(self):
        return self.nom



class Chambre(models.Model):
    VIP = 'VIP'
    ORDINAIRE = 'ORDINAIRE'

    TYPE_CHOICES = [
        (VIP, 'VIP'),
        (ORDINAIRE, 'Ordinaire'),
    ]

    numero = models.CharField(max_length=20, unique=True)

    type_chambre = models.CharField(
        max_length=15,
        choices=TYPE_CHOICES
    )

    prix_pause = models.IntegerField()
    prix_24h = models.IntegerField()
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"Chambre {self.numero} ({self.type_chambre})"



##########################################################################################################

class Reservation(models.Model):
    chambre = models.ForeignKey(Chambre, on_delete=models.CASCADE)
    nom_client = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20)

    date_reservation = models.DateTimeField(auto_now_add=True)
    date_entree = models.DateField()
    date_sortie = models.DateField()

    # NOUVEAU
    nombre_jours = models.PositiveIntegerField()
    remise = models.IntegerField(default=0)  # montant à réduire
    total = models.IntegerField(default=0)

    def save(self, *args, **kwargs):
        # calcul du nombre de jours automatiquement
        self.nombre_jours = (self.date_sortie - self.date_entree).days
        if self.nombre_jours <= 0:
            self.nombre_jours = 1

        prix_jour = self.chambre.prix_24h
        self.total = (prix_jour * self.nombre_jours) - self.remise

        if self.total < 0:
            self.total = 0

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Réservation {self.nom_client} - {self.chambre}"

#####################################################################################################
    
from django.db import models
from datetime import date

class Location(models.Model):
    chambre = models.ForeignKey(Chambre, on_delete=models.CASCADE)
    nom_client = models.CharField(max_length=100)

    date_entree = models.DateField(auto_now_add=True)
    date_sortie = models.DateField(null=True, blank=True)

    type_location = models.CharField(
        max_length=10,
        choices=[
            ('pause', 'Pause'),
            ('24h', 'Nuitée')
        ]
    )

    nombre_jours = models.PositiveIntegerField(default=1)
    remise = models.IntegerField(default=0)
    total = models.IntegerField(default=0)

    def save(self, *args, **kwargs):

        # 🔐 Sécurité : forcer date_entree si absente
        if not self.date_entree:
            self.date_entree = date.today()

        if self.type_location == 'pause':
            self.nombre_jours = 1
            self.total = self.chambre.prix_pause - self.remise

        else:  # 24H
            if self.date_sortie and self.date_entree:
                self.nombre_jours = (self.date_sortie - self.date_entree).days
                if self.nombre_jours <= 0:
                    self.nombre_jours = 1
            else:
                self.nombre_jours = 1

            self.total = (self.chambre.prix_24h * self.nombre_jours) - self.remise

        # 🔐 Sécurité finale
        if self.total < 0:
            self.total = 0

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Location {self.nom_client} - {self.chambre}"



############################################################################################################

class Facture(models.Model):
    location = models.OneToOneField(Location, on_delete=models.CASCADE)
    montant = models.IntegerField()
    date_facture = models.DateField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.montant = self.location.total
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Facture {self.location.id} - {self.montant}"


###########################################################################################################
