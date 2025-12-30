# forms.py
from django import forms
from .models import Vente

class VenteForm(forms.ModelForm):
    class Meta:
        model = Vente
        fields = ['nom_client', 'nombre', 'article', 'prix']
        widgets = {
            'nom_client': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.NumberInput(attrs={'class': 'form-control'}),
            'article': forms.TextInput(attrs={'class': 'form-control'}),
            'prix': forms.NumberInput(attrs={'class': 'form-control'}),
        }
