from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", include("site_web.urls")),
    path("users", include("users.urls")),
    path('profiles/', include('profiles.urls')),
    path('hotel/', include('gestion_hotel.urls')),
    path('terrasse/', include('gestion_terrasse.urls')),
    path('restaurant/', include('gestion_restaurant.urls')),


]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)