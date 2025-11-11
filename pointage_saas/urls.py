# pointage_saas/urls.py
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from core.views import api_pointer, dashboard_view  # <-- IMPORTEZ dashboard_view

urlpatterns = [
    # AJOUTEZ CETTE LIGNE pour la page d'accueil
    path('', dashboard_view, name='dashboard'), 
    
    path('admin/', admin.site.urls),
    path('api/pointer/', api_pointer, name='api_pointer'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)