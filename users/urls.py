from django.urls import path
from . import views


app_name = "users"

urlpatterns = [
    path("register/", views.user_register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),

    path("dashboard/", views.dashboard, name="dashboard"),

    path("users/", views.user_list, name="user_list"),
    path("users/<int:user_id>/edit/", views.edit_user, name="edit_user"),
    path("users/<int:user_id>/delete/", views.delete_user, name="delete_user"),
    # Paramètres
    path('settings/', views.settings_view, name='settings'),
    path('settings/update-profile-picture/', views.update_profile_picture, name='update_profile_picture'),
    path('settings/change-password/', views.change_password, name='change_password'),
    path('settings/admin-reset-password/', views.admin_reset_password, name='admin_reset_password'),
]
