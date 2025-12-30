from django.db import models, transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
import uuid

CATEGORIES_PRIX = (
    ("VIP", "VIP"),
    ("RESTAURANT", "RESTAURANT"),
    ("STANDARD", "STANDARD"),
)

# =====================================================
# STOCK
# =====================================================
class StockBoisson(models.Model):
    date = models.DateField(null=True, blank=True)
    produit = models.CharField(max_length=100, unique=True)
    quantite = models.IntegerField(default=0)

    prix_vip = models.PositiveIntegerField()
    prix_restaurant = models.PositiveIntegerField()
    prix_standard = models.PositiveIntegerField()

    def save(self, *args, **kwargs):
        self.produit = self.produit.upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.produit} ({self.quantite})"


# =====================================================
# ACHATS
# =====================================================
class AchatBoisson(models.Model):
    date = models.DateTimeField(default=timezone.now)
    produit = models.CharField(max_length=100)

    nombre_casiers = models.PositiveIntegerField()
    nombre_par_casier = models.PositiveIntegerField()
    quantite = models.PositiveIntegerField(editable=False)

    prix_achat_par_casier = models.PositiveIntegerField()
    prix_achat_unitaire = models.PositiveIntegerField(editable=False)

    prix_vip = models.PositiveIntegerField()
    prix_restaurant = models.PositiveIntegerField()
    prix_standard = models.PositiveIntegerField()

    def clean(self):
        """Bloquer modification après 2 jours"""
        if self.pk and self.date:
            delta = timezone.now() - self.date
            if delta.days > 2:
                raise ValidationError("Modification interdite après 2 jours.")

    def save(self, *args, **kwargs):
        self.produit = self.produit.upper()
        self.quantite = self.nombre_casiers * self.nombre_par_casier
        self.prix_achat_unitaire = self.prix_achat_par_casier // self.nombre_par_casier

        ancienne_quantite = 0
        if self.pk:
            ancien = AchatBoisson.objects.get(pk=self.pk)
            ancienne_quantite = ancien.quantite

        super().save(*args, **kwargs)

        stock, created = StockBoisson.objects.get_or_create(
            produit=self.produit,
            defaults={
                "quantite": self.quantite,
                "prix_vip": self.prix_vip,
                "prix_restaurant": self.prix_restaurant,
                "prix_standard": self.prix_standard,
            }
        )

        if not created:
            difference = self.quantite - ancienne_quantite
            stock.quantite += difference
            stock.prix_vip = self.prix_vip
            stock.prix_restaurant = self.prix_restaurant
            stock.prix_standard = self.prix_standard
            stock.save()


from django.conf import settings

# =====================================================
# COMMANDES
# =====================================================
class CommandeBoisson(models.Model):
    date = models.DateTimeField(default=timezone.now)
    produit = models.ForeignKey(StockBoisson, on_delete=models.CASCADE)
    quantite = models.PositiveIntegerField()
    remarque = models.CharField(max_length=200, blank=True)
    archived = models.BooleanField(default=False)
    ticket_id = models.UUIDField(default=uuid.uuid4, editable=False)
    
    # ✅ Nouveaux champs
    user = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    profile = models.ForeignKey(
        'profiles.Profile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def clean(self):
        if self.produit and self.quantite:
            if self.quantite > self.produit.quantite:
                raise ValidationError(
                    f"Stock insuffisant pour {self.produit.produit} "
                    f"(disponible : {self.produit.quantite})"
                )

    def __str__(self):
        status = "archivée" if self.archived else "active"
        return f"{self.produit.produit} ({self.quantite}) - {status}"


# =====================================================
# VENTES
# =====================================================
class VenteBoisson(models.Model):
    date = models.DateTimeField(default=timezone.now)
    produit = models.ForeignKey(
        StockBoisson,
        on_delete=models.CASCADE,
        related_name="ventes"
    )
    quantite = models.PositiveIntegerField()
    categorie = models.CharField(
        max_length=50,
        choices=CATEGORIES_PRIX,
        default="STANDARD"
    )
    remarque = models.CharField(max_length=200, blank=True)
    ticket_id = models.UUIDField(default=uuid.uuid4, editable=False)

    # ✅ Nouveaux champs
    user = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    profile = models.ForeignKey(
        'profiles.Profile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def clean(self):
        if self.quantite > self.produit.quantite:
            raise ValidationError(f"Stock insuffisant pour {self.produit.produit}")

    def save(self, *args, **kwargs):
        self.clean()
        with transaction.atomic():
            stock = StockBoisson.objects.select_for_update().get(pk=self.produit.pk)
            if self.quantite > stock.quantite:
                raise ValidationError("Stock insuffisant")
            stock.quantite -= self.quantite
            stock.save()
            super().save(*args, **kwargs)

    @property
    def prix(self):
        if self.categorie == "VIP":
            return self.quantite * self.produit.prix_vip
        elif self.categorie == "RESTAURANT":
            return self.quantite * self.produit.prix_restaurant
        return self.quantite * self.produit.prix_standard

    def __str__(self):
        return f"{self.produit.produit} ({self.quantite}) - {self.categorie}"


