# core/models.py
import uuid
from django.db import models

def get_upload_path(instance, filename):
    """ 
    Crée un chemin unique par étudiant : media/db_faces/UUID-ETUDIANT/image.jpg
    C'est VITAL pour que DeepFace.find() fonctionne.
    """
    return f'db_faces/{instance.etudiant.id_etudiant}/{filename}'

class Etudiant(models.Model):
    id_etudiant = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True, blank=True, null=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

class PhotoEtudiant(models.Model):
    etudiant = models.ForeignKey(Etudiant, related_name='photos', on_delete=models.CASCADE)
    image = models.ImageField(upload_to=get_upload_path) # Utilise notre fonction !

    def __str__(self):
        return f"Photo de {self.etudiant.nom}"

class Cours(models.Model):
    titre = models.CharField(max_length=200)
    salle = models.CharField(max_length=50, help_text="Ex: 'B101' ou 'Amphi A'")

    def __str__(self):
        return f"{self.titre} ({self.salle})"

class EmploiDuTemps(models.Model):
    JOURS_SEMAINE = [ (1, 'Lundi'), (2, 'Mardi'), (3, 'Mercredi'), (4, 'Jeudi'), (5, 'Vendredi'), (6, 'Samedi'), (7, 'Dimanche') ]

    etudiant = models.ForeignKey(Etudiant, on_delete=models.CASCADE)
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE)
    jour_semaine = models.IntegerField(choices=JOURS_SEMAINE)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()

    def __str__(self):
        return f"{self.etudiant} - {self.cours.titre} - {self.get_jour_semaine_display()}"

class Presence(models.Model):
    etudiant = models.ForeignKey(Etudiant, on_delete=models.CASCADE)
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)

    # --- AJOUT ---
    # On ajoute un champ date qui se remplit automatiquement à la création
    date = models.DateField(auto_now_add=True)
    # -----------

    class Meta:
        # --- MODIFICATION ---
        # On utilise notre nouveau champ 'date' pour la contrainte
        unique_together = ('etudiant', 'cours', 'date')
        # --------------------

    def __str__(self):
        # On peut utiliser le nouveau champ date pour un affichage plus propre
        return f"Présence de {self.etudiant} à {self.cours} le {self.date}"