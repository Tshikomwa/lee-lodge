from django import forms
from .models import User

class CustomUserCreationForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            "nom",
            "post_nom",
            "prenom",
            "genre",
            "telephone",
            "email",
            "role",
        ]
        error_messages = {
            "email": {
                "required": "L’adresse e-mail est obligatoire.",
                "invalid": "Veuillez saisir une adresse e-mail valide.",
                "unique": "Cette adresse e-mail est déjà utilisée."
            },
            "nom": {"required": "Le nom est obligatoire."},
            "post_nom": {"required": "Le post-nom est obligatoire."},
            "prenom": {"required": "Le prénom est obligatoire."},
            "genre": {"required": "Veuillez sélectionner le genre."},
            "role": {"required": "Veuillez sélectionner un rôle."},
        }

###############################################################################################

from django import forms
from django.contrib.auth.forms import AuthenticationForm

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(
        label="Adresse e-mail",
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

########################################################################################################
