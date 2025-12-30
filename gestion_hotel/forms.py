from django import forms
from .models import Chambre, Reservation, Location

class ChambreForm(forms.ModelForm):
    class Meta:
        model = Chambre
        fields = ['numero', 'type_chambre', 'prix_pause', 'prix_24h']

############################################################################################################

class ReservationForm(forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            'chambre',
            'nom_client',
            'telephone',
            'date_entree',
            'date_sortie',
            'remise'
        ]

        widgets = {
            'date_entree': forms.DateInput(attrs={'type': 'date'}),
            'date_sortie': forms.DateInput(attrs={'type': 'date'}),
        }

###########################################################################################################

from django import forms
from .models import Location

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = [
            'chambre',
            'nom_client',
            'type_location',
            'date_sortie',
            'remise',
        ]

        widgets = {
            'chambre': forms.Select(attrs={
                'class': 'form-control'
            }),
            'nom_client': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom du client'
            }),
            'type_location': forms.Select(attrs={
                'class': 'form-control'
            }),
            'date_sortie': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'remise': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0
            }),
        }

    def clean_remise(self):
        remise = self.cleaned_data.get('remise', 0)
        if remise < 0:
            raise forms.ValidationError("La remise ne peut pas être négative.")
        return remise







