from django.shortcuts import render

def home(request):
    return render(request, "home.html")




#################################VUE "MESSAGE"############################
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.utils import timezone
from .models import Message

def envoyer_message(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        email = request.POST.get("email")
        sujet = request.POST.get("sujet")
        message = request.POST.get("message")

        Message.objects.create(
            nom=nom,
            email=email,
            sujet=sujet,
            contenu=message
        )

        return JsonResponse({"success": True})

    return JsonResponse({"success": False})

############################################################################

def liste_messages(request):
    messages = Message.objects.order_by("-date")
    return render(request, "message/messages.html", {"messages": messages})

############################################################################

def lire_message(request, message_id):
    msg = Message.objects.get(id=message_id)

    # Marque comme lu
    if not msg.lu:
        msg.lu = True
        msg.save()

    return render(request, "message/message_detail.html", {"msg": msg})

############################################################################
from django.core.mail import send_mail
from django.conf import settings

def repondre_message(request, message_id):
    msg = Message.objects.get(id=message_id)

    if request.method == "POST":
        reponse = request.POST.get("reponse")
        msg.reponse = reponse
        msg.date_reponse = timezone.now()
        msg.save()

        # 🔵 ENVOI DE L'EMAIL AU CLIENT
        subject = f"Réponse à votre message - {settings.SITE_NAME}"
        message = (
            f"Bonjour {msg.nom},\n\n"
            f"Vous avez reçu une réponse concernant votre message :\n"
            f"---\n"
            f"{msg.contenu}\n\n"
            f"Réponse :\n"
            f"{reponse}\n\n"
            f"Cordialement,\n"
            f"L'équipe {settings.SITE_NAME}"
        )

        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [msg.email],  # IMPORTANT: email du client
            fail_silently=False,
        )

        return redirect("site_web:lire_message", message_id=msg.id)

    return render(request, "message/repondre.html", {"msg": msg})

############################################################################

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Message  # Assurez-vous que votre modèle s'appelle Message

def delete_message(request, message_id):
    if request.method == 'POST':
        message_obj = get_object_or_404(Message, id=message_id)
        message_obj.delete()
        messages.success(request, "Message supprimé avec succès.")
    return redirect('site_web:liste_messages')  # Remplacez par le nom de votre vue de liste des messages

##################################################################################################