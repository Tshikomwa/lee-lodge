from django import forms
from django.core.exceptions import ValidationError
from django.forms import modelformset_factory
from .models import StockBoisson, AchatBoisson, CommandeBoisson, VenteBoisson

# -----------------------------------
# Formulaires unitaires
# -----------------------------------

class StockBoissonForm(forms.ModelForm):
    class Meta:
        model = StockBoisson
        fields = ['produit', 'quantite', 'prix_vip', 'prix_restaurant', 'prix_standard']
        widgets = {
            'produit': forms.TextInput(attrs={'class': 'form-control'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_vip': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_restaurant': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_standard': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class AchatBoissonForm(forms.ModelForm):
    class Meta:
        model = AchatBoisson
        fields = ['produit', 'nombre_casiers', 'nombre_par_casier',
                  'prix_achat_par_casier', 'prix_vip', 'prix_restaurant', 'prix_standard']
        widgets = {
            'produit': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre_casiers': forms.NumberInput(attrs={'class': 'form-control'}),
            'nombre_par_casier': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_achat_par_casier': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_vip': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_restaurant': forms.NumberInput(attrs={'class': 'form-control'}),
            'prix_standard': forms.NumberInput(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('nombre_casiers', 0) <= 0:
            raise ValidationError("Le nombre de casiers doit être supérieur à 0.")
        if cleaned_data.get('nombre_par_casier', 0) <= 0:
            raise ValidationError("Le nombre par casier doit être supérieur à 0.")


class CommandeBoissonForm(forms.ModelForm):
    class Meta:
        model = CommandeBoisson
        fields = ['produit', 'quantite', 'remarque']
        widgets = {
            'produit': forms.Select(attrs={'class': 'form-select'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control'}),
            'remarque': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_quantite(self):
        quantite = self.cleaned_data.get('quantite')
        produit = self.cleaned_data.get('produit')
        if produit and quantite > produit.quantite:
            raise ValidationError(f"Stock insuffisant pour {produit.produit} (disponible : {produit.quantite})")
        return quantite


class VenteBoissonForm(forms.ModelForm):
    class Meta:
        model = VenteBoisson
        fields = ['produit', 'quantite', 'categorie', 'remarque']
        widgets = {
            'produit': forms.Select(attrs={'class': 'form-select'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control'}),
            'categorie': forms.Select(attrs={'class': 'form-select'}),
            'remarque': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_quantite(self):
        quantite = self.cleaned_data.get('quantite')
        produit = self.cleaned_data.get('produit')
        if produit and quantite > produit.quantite:
            raise ValidationError(f"Stock insuffisant pour {produit.produit}")
        return quantite

# -----------------------------------
# Formsets pour plusieurs commandes ou ventes
# -----------------------------------

CommandeBoissonFormSet = modelformset_factory(
    CommandeBoisson,
    form=CommandeBoissonForm,
    extra=1,  # nombre initial de lignes
    can_delete=True  # possibilité de supprimer via AJAX
)

VenteBoissonFormSet = modelformset_factory(
    VenteBoisson,
    form=VenteBoissonForm,
    extra=1,
    can_delete=True
)









