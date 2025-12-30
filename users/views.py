from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm
from .models import User
from django.core.mail import send_mail
from django.conf import settings
from django.utils.crypto import get_random_string
from .forms import CustomUserCreationForm


def user_register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():

            # 🔐 Génération automatique d'un mot de passe sécurisé
            generated_password = get_random_string(10)

            user = form.save(commit=False)

            # Utilisation de l'email comme identifiant
            user.username = user.email
            user.set_password(generated_password)
            user.is_active = True
            user.save()

            # 📧 Envoi de l’email au nouvel utilisateur
            subject = f"Création de votre compte – {settings.SITE_NAME}"
            message = (
                f"Bonjour {user.prenom},\n\n"
                f"Votre compte a été créé avec succès sur la plateforme "
                f"{settings.SITE_NAME}.\n\n"
                f"Voici vos identifiants de connexion :\n"
                f"Adresse e-mail : {user.email}\n"
                f"Mot de passe : {generated_password}\n\n"
                f"Veuillez vous connecter et changer votre mot de passe "
                f"dès votre première connexion.\n\n"
                f"Accéder à la plateforme : {settings.SITE_URL}/login/\n\n"
                f"Cordialement,\n"
                f"L’équipe {settings.SITE_NAME}"
            )

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

            messages.success(
                request,
                "Utilisateur créé avec succès. Les identifiants ont été envoyés par e-mail."
            )
            return redirect("users:user_list")

        else:
            messages.error(
                request,
                "Erreur lors de la création du compte. Veuillez vérifier les informations saisies."
            )
    else:
        form = CustomUserCreationForm()

    return render(request, "users/register.html", {"form": form})


##################################################################################################
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .forms import CustomAuthenticationForm


def user_login(request):
    # 🔒 Empêcher l'accès à la page login si déjà connecté
    if request.user.is_authenticated:
        return redirect("users:dashboard")  # ou "site_web:home"

    if request.method == "POST":
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                "Connexion réussie. Bienvenue sur votre espace de travail."
            )
            return redirect("users:dashboard")
        else:
            messages.error(
                request,
                "Adresse e-mail ou mot de passe incorrect."
            )
    else:
        form = CustomAuthenticationForm()

    return render(request, "users/login.html", {"form": form})




##########################################################################################
@login_required
def dashboard(request):
    return render(request, "users/dashboard.html")

##########################################################################################
@login_required
def user_logout(request):
    logout(request)
    return redirect("users:login")


@login_required
def user_list(request):
    users = User.objects.all()
    return render(request, "users/user_list.html", {"users": users})


@login_required
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "Utilisateur modifié avec succès.")
            return redirect("users:user_list")
    else:
        form = CustomUserCreationForm(instance=user)

    return render(request, "users/edit_user.html", {"form": form})


@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    messages.success(request, "Utilisateur supprimé.")
    return redirect("users:user_list")
#############################################################################################
# views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.core.files.storage import FileSystemStorage
import os
from .models import User  # Assurez-vous d'importer votre modèle User

@login_required
def settings_view(request):
    """Vue pour afficher la page des paramètres"""
    context = {
        'user': request.user,
    }
    return render(request, 'users/settings.html', context)

@login_required
def update_profile_picture(request):
    """Vue pour mettre à jour la photo de profil"""
    if request.method == 'POST' and request.FILES.get('photo'):
        try:
            user = request.user
            photo = request.FILES['photo']
            
            # Validation de l'image
            if photo.size > 5 * 1024 * 1024:  # 5MB max
                messages.error(request, "L'image est trop volumineuse (max 5MB)")
                return redirect('users:settings')
            
            # Supprimer l'ancienne photo si elle existe
            if user.photo:
                old_photo_path = user.photo.path
                if os.path.exists(old_photo_path):
                    os.remove(old_photo_path)
            
            # Sauvegarder la nouvelle photo
            user.photo = photo
            user.save()
            
            messages.success(request, "Photo de profil mise à jour avec succès!")
            
        except Exception as e:
            messages.error(request, f"Erreur lors du téléchargement: {str(e)}")
    
    return redirect('users:settings')

@login_required
def change_password(request):
    """Vue pour changer le mot de passe"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        
        if form.is_valid():
            user = form.save()
            # Mettre à jour la session pour éviter la déconnexion
            update_session_auth_hash(request, user)
            messages.success(request, "Votre mot de passe a été modifié avec succès!")
            return redirect('users:settings')
        else:
            # Afficher les erreurs
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = PasswordChangeForm(request.user)
    
    return redirect('users:settings')

@login_required
def admin_reset_password(request):
    """Vue pour réinitialiser le mot de passe d'un utilisateur (admin seulement)"""
    if request.method == 'POST':
        # Vérifier si l'utilisateur a les droits d'admin
        if not request.user.role in ['admin', 'General_Manager']:
            messages.error(request, "Vous n'avez pas les permissions nécessaires.")
            return redirect('users:settings')
        
        email = request.POST.get('email')
        
        try:
            user = User.objects.get(email=email)
            
            # Générer un nouveau mot de passe aléatoire
            import random
            import string
            new_password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
            
            # Mettre à jour le mot de passe
            user.set_password(new_password)
            user.save()
            
            # Ici vous pouvez envoyer un email avec le nouveau mot de passe
            # (nécessite la configuration d'email dans Django)
            
            messages.success(request, f"Mot de passe réinitialisé pour {email}. Le nouveau mot de passe a été défini.")
            
        except User.DoesNotExist:
            messages.error(request, "Utilisateur non trouvé.")
        except Exception as e:
            messages.error(request, f"Erreur lors de la réinitialisation: {str(e)}")
    
    return redirect('users:settings')