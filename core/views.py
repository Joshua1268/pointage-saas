# core/views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Etudiant, EmploiDuTemps, Presence
import json
from django.shortcuts import render

@csrf_exempt # Pour autoriser les POST depuis notre script externe
def api_pointer(request):
    if request.method != 'POST':
        return JsonResponse({'erreur': 'Méthode non autorisée'}, status=405)

    try:
        data = json.loads(request.body)
        student_id = data.get('student_id')
        salle_id = data.get('salle_id')

        if not student_id or not salle_id:
            return JsonResponse({'erreur': 'ID étudiant ou salle manquant'}, status=400)

        # 1. Trouver l'étudiant
        etudiant = Etudiant.objects.get(id_etudiant=student_id)

        # 2. Vérifier si l'étudiant a cours MAINTENANT dans cette SALLE
        now = timezone.now()
        cours_planifie = EmploiDuTemps.objects.filter(
            etudiant=etudiant,
            cours__salle=salle_id,
            jour_semaine=now.weekday() + 1, # Lundi=1, Dimanche=7
            heure_debut__lte=now.time(),
            heure_fin__gte=now.time()
        ).first()

        if not cours_planifie:
            return JsonResponse({'status': 'hors_horaire', 'message': 'Pas de cours trouvé pour cet étudiant.'})

        # 3. Enregistrer la présence (une seule fois par jour par cours)
        presence, created = Presence.objects.get_or_create(
            etudiant=etudiant,
            cours=cours_planifie.cours,
            timestamp__date=now.date() # Clé d'unicité = étudiant + cours + date
        )

        if created:
            return JsonResponse({'status': 'ok', 'message': f'Présence de {etudiant} enregistrée.'})
        else:
            return JsonResponse({'status': 'deja_present', 'message': f'{etudiant} déjà marqué présent.'})

    except Etudiant.DoesNotExist:
        return JsonResponse({'erreur': 'Étudiant inconnu'}, status=404)
    except Exception as e:
        return JsonResponse({'erreur': str(e)}, status=500)
    

def dashboard_view(request):
    # --- Configuration ---
    SALLE_ID_A_SURVEILLER = 'B101'
    
    # --- Initialisation de TOUTES les variables ---
    # On donne une valeur par défaut à tout ce qui ira dans le template
    now = timezone.now()
    nom_cours = "Aucun cours programmé"
    etudiants_inscrits = []
    etudiants_presents_ids = []
    total_inscrits_count = 0
    total_presents_count = 0
    total_absents_count = 0
    # ----------------------------------------------

    # 1. Trouver le cours actuel
    cours_actuel_planifie = EmploiDuTemps.objects.filter(
        cours__salle=SALLE_ID_A_SURVEILLER,
        jour_semaine=now.weekday() + 1,
        heure_debut__lte=now.time(),
        heure_fin__gte=now.time()
    ).first()

    # 2. Si un cours est trouvé, on remplit les listes
    if cours_actuel_planifie:
        cours_objet = cours_actuel_planifie.cours
        nom_cours = cours_objet.titre

        # Récupérer les IDs des inscrits
        ids_etudiants_inscrits = EmploiDuTemps.objects.filter(
            cours=cours_objet,
            jour_semaine=now.weekday() + 1,
            heure_debut=cours_actuel_planifie.heure_debut
        ).values_list('etudiant_id', flat=True)
        
        etudiants_inscrits = Etudiant.objects.filter(id_etudiant__in=ids_etudiants_inscrits)

        # Récupérer les IDs des présents
        etudiants_presents_ids = Presence.objects.filter(
            cours=cours_objet,
            date=now.date()
        ).values_list('etudiant_id', flat=True)

    # 3. Calculer les totaux (se fait APRES le 'if')
    # Ces variables existeront toujours, qu'on soit entré dans le 'if' ou non
    total_inscrits_count = len(etudiants_inscrits)
    total_presents_count = len(etudiants_presents_ids) # On compte les IDs, c'est plus simple
    total_absents_count = total_inscrits_count - total_presents_count

    # 4. Préparer le contexte
    context = {
        'nom_cours': nom_cours,
        'salle_id': SALLE_ID_A_SURVEILLER,
        'etudiants_inscrits': etudiants_inscrits,
        'etudiants_presents_ids': list(etudiants_presents_ids),
        'total_inscrits': total_inscrits_count,
        'total_presents': total_presents_count,
        'total_absents': total_absents_count,
    }

    return render(request, 'core/dashboard.html', context)