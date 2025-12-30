############GESTION DES MESSAGES##############
from django.db import models

class Message(models.Model):
    nom = models.CharField(max_length=255)
    email = models.EmailField()
    sujet = models.CharField(max_length=255)
    contenu = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)   # message lu ou non

    reponse = models.TextField(blank=True, null=True)  # permet d’envoyer une réponse
    date_reponse = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"{self.nom} - {self.sujet}"

