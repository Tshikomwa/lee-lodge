from django.shortcuts import redirect
from django.contrib import messages
from .models import Profile

class ProfileActiveMiddleware:
    """
    Vérifie à chaque requête qu’un profil connecté est actif.
    Si non, supprime la session et redirige vers la page de login.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        profile_id = request.session.get('profile_id')
        if profile_id:
            try:
                profil = Profile.objects.get(id=profile_id)
                if not profil.is_active:
                    request.session.flush()
                    messages.error(request, "Votre profil a été désactivé. Vous avez été déconnecté(e).")
                    return redirect('profiles:phone_login')
            except Profile.DoesNotExist:
                request.session.flush()

        response = self.get_response(request)
        return response
