# models.py
from django.db import models

class Vente(models.Model):
    date = models.DateField(auto_now_add=True)
    nom_client = models.CharField(max_length=150)
    nombre = models.PositiveIntegerField(null=True, blank=True)  # facultatif
    article = models.CharField(max_length=150)
    prix = models.PositiveIntegerField()  # PAS de décimal

    def __str__(self):
        return f"{self.nom_client} - {self.article} ({self.prix})"

