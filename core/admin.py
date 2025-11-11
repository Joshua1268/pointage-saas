# core/admin.py
from django.contrib import admin
from .models import Etudiant, PhotoEtudiant, Cours, EmploiDuTemps, Presence

class PhotoEtudiantInline(admin.StackedInline):
    model = PhotoEtudiant
    extra = 3 # Propose 3 champs d'upload par défaut

@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('prenom', 'nom', 'id_etudiant')
    inlines = [PhotoEtudiantInline] # Permet d'uploader les photos depuis la page de l'étudiant

@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ('titre', 'salle')

@admin.register(EmploiDuTemps)
class EmploiDuTempsAdmin(admin.ModelAdmin):
    list_display = ('etudiant', 'cours', 'jour_semaine', 'heure_debut', 'heure_fin')
    list_filter = ('cours', 'jour_semaine')

@admin.register(Presence)
class PresenceAdmin(admin.ModelAdmin):
    list_display = ('etudiant', 'cours', 'timestamp')
    list_filter = ('cours', 'timestamp')