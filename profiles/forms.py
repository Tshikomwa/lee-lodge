from django import forms
from .models import Profile

class ProfileRegisterForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['nom', 'phone_number']  # on n’inclut pas is_active

    def save(self, commit=True):
        profil = super().save(commit=False)
        profil.is_active = False  # toujours désactivé
        if commit:
            profil.save()
        return profil



class ProfileLoginForm(forms.Form):
    phone_number = forms.CharField(label="Numéro de téléphone")







