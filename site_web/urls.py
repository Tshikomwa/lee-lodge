from django.urls import path
from . import views

app_name = "site_web"   # ✅ namespace ici

urlpatterns = [
    path("", views.home, name="home"),

    path("envoyer_message/", views.envoyer_message, name="envoyer_message"),
    path("messages/", views.liste_messages, name="liste_messages"),
    path("messages/<int:message_id>/", views.lire_message, name="lire_message"),
    path("messages/<int:message_id>/repondre/", views.repondre_message, name="repondre_message"),
    path('messages/delete/<int:message_id>/', views.delete_message, name='delete_message'),
]

