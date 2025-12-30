from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.sessions.models import Session
from .forms import ProfileRegisterForm
from .models import Profile

# ------------------ Création de profil ------------------
def register_profil(request):
    if request.method == 'POST':
        form = ProfileRegisterForm(request.POST)
        if form.is_valid():
            profil = form.save(commit=False)
            profil.is_active = False  # profil désactivé par défaut
            profil.save()
            messages.success(request, "Profil créé. En attente d’activation.")
            return redirect('profiles:phone_login')
    else:
        form = ProfileRegisterForm()
    return render(request, 'profiles/create_profile.html', {'form': form})

# ------------------ Connexion par téléphone ------------------
def login_profil(request):
    # Vérifie si l’utilisateur est déjà connecté et désactivé
    profile_id = request.session.get('profile_id')
    if profile_id:
        try:
            profil_session = Profile.objects.get(id=profile_id)
            if not profil_session.is_active:
                # Profil désactivé → supprimer session
                request.session.flush()
                messages.error(request, "Votre profil a été désactivé. Vous avez été déconnecté(e).")
                return redirect('profiles:phone_login')
        except Profile.DoesNotExist:
            request.session.flush()

    if request.method == "POST":
        phone_number = request.POST.get("phone_number")
        try:
            profil = Profile.objects.get(phone_number=phone_number, is_active=True)
            # Connexion par session
            request.session['profile_id'] = profil.id
            request.session['profile_name'] = profil.nom
            return redirect('gestion_terrasse:commande_list')
        except Profile.DoesNotExist:
            messages.error(request, "Numéro incorrect ou profil désactivé.")
    return render(request, "profiles/phone_login.html")

# ------------------ Liste de tous les profils ------------------
def profile_list(request):
    profiles = Profile.objects.all().order_by('-id')
    return render(request, 'profiles/profile_list.html', {'profiles': profiles})

# ------------------ Activation / désactivation d’un profil ------------------
def profile_toggle_status(request, pk):
    profile = get_object_or_404(Profile, pk=pk)
    profile.is_active = not profile.is_active
    profile.save()

    # Si profil désactivé → supprimer toutes les sessions associées
    if not profile.is_active:
        sessions = Session.objects.all()
        for session in sessions:
            data = session.get_decoded()
            if data.get('profile_id') == profile.id:
                session.delete()

    return redirect('profiles:profile_list')

# ------------------ Profils actifs ------------------
def profiles_actives(request):
    profiles = Profile.objects.filter(is_active=True)
    return render(request, 'profiles/profiles_actives.html', {'profiles': profiles})

# ------------------ Profils désactivés ------------------
def profiles_desactives(request):
    profiles = Profile.objects.filter(is_active=False)
    return render(request, 'profiles/profiles_desactives.html', {'profiles': profiles})

# ------------------ Déconnexion ------------------
def logout_profil(request):
    request.session.flush()  # supprime toutes les infos de session
    messages.success(request, "Vous avez été déconnecté(e).")
    return redirect('profiles:phone_login')




