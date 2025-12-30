from django.urls import path
from . import views

app_name = "profiles"

urlpatterns = [
    path('register/', views.register_profil, name='create_profile'),
    path('login/', views.login_profil, name='phone_login'),
    path("logout/", views.logout_profil, name="logout_profil"),

    path('profiles/', views.profile_list, name='profile_list'),
    path('toggle/<int:pk>/', views.profile_toggle_status, name='profile_toggle'),

    path('actives/', views.profiles_actives, name='profiles_actives'),
    path('desactives/', views.profiles_desactives, name='profiles_desactives'),
]


