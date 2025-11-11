# scanner.py
import cv2
import requests
import os
import time
from cvzone.FaceDetectionModule import FaceDetector
from deepface import DeepFace

# --- CONFIGURATION ---
URL_API_DJANGO = 'http://127.0.0.1:8000/api/pointer/'
SALLE_ID = 'B101' # <-- !! IMPORTANT: Doit correspondre à la salle dans l'admin Django
CHEMIN_DB_VISAGES = 'media/db_faces' # <-- Le dossier où Django sauvegarde les photos
COOLDOWN_SECONDES = 10 # Attendre 10s avant de repointer le même étudiant
# ---------------------

# Initialisation
cap = cv2.VideoCapture(0)
detector = FaceDetector(minDetectionCon=0.7) # Seuil de confiance de CVzone
etudiants_vus_recemment = {} # Dico pour gérer le cooldown

print("Scanner IA démarré. Connexion à la webcam...")
print(f"Pointage pour la salle : {SALLE_ID}")
print(f"Base de données de visages : {CHEMIN_DB_VISAGES}")

# Vérification : Le dossier db_faces existe-t-il ?
if not os.path.exists(CHEMIN_DB_VISAGES):
    print(f"ERREUR: Le dossier '{CHEMIN_DB_VISAGES}' n'existe pas.")
    print("Veuillez d'abord uploader des photos via l'admin Django.")
    exit()

while True:
    success, img = cap.read()
    if not success:
        break

    # 1. Détection avec CVzone (plus rapide)
    img, bboxes = detector.findFaces(img, draw=False)

    if bboxes:
        for bbox in bboxes:
            x, y, w, h = bbox['bbox']
            
            # 2. Recadrer le visage pour DeepFace
            marge = 20
            face_img = img[max(0, y-marge) : y+h+marge, max(0, x-marge) : x+w+marge]

            student_id_found = None
            display_name = "Inconnu"

            try:
                # 3. Reconnaissance avec DeepFace
                # DeepFace.find va scanner tous les sous-dossiers (nos UUIDs)
                dfs = DeepFace.find(
                    img_path = face_img,
                    db_path = CHEMIN_DB_VISAGES,
                    model_name = 'VGG-Face', # Modèle puissant
                    enforce_detection = False, # On a déjà détecté
                    silent = True # Moins de logs
                )

                if not dfs[0].empty:
                    # On prend le résultat le plus proche
                    identity_path = dfs[0].iloc[0]['identity']
                    
                    # Extraire l'UUID du chemin (ex: media/db_faces/UUID-ETUDIANT/img.jpg)
                    student_id_found = identity_path.split(os.sep)[-2]
                    display_name = f"ID: {student_id_found[:8]}..." # Afficher début UUID

            except ValueError:
                # Erreur fréquente si 'db_path' est vide ou si aucun visage n'est trouvé
                pass
            except Exception as e:
                print(f"Erreur DeepFace: {e}")
                pass

            # 4. Logique de pointage (si reconnu)
            if student_id_found:
                temps_actuel = time.time()
                
                # Vérifier si l'étudiant est dans le cooldown
                if student_id_found not in etudiants_vus_recemment or \
                   (temps_actuel - etudiants_vus_recemment[student_id_found] > COOLDOWN_SECONDES):
                    
                    print(f"Visage {display_name} reconnu. Envoi à l'API...")
                    
                    # Ajouter au cooldown AVANT l'appel API
                    etudiants_vus_recemment[student_id_found] = temps_actuel
                    
                    try:
                        payload = {'student_id': student_id_found, 'salle_id': SALLE_ID}
                        response = requests.post(URL_API_DJANGO, json=payload, timeout=5)
                        print(f"API Réponse: {response.json().get('message')}")
                    
                    except requests.exceptions.RequestException as e:
                        print(f"ERREUR API: Impossible de joindre le serveur Django. {e}")
                        # On retire du cooldown pour réessayer plus tard
                        etudiants_vus_recemment.pop(student_id_found, None)

            # 5. Dessiner sur l'image
            color = (0, 255, 0) if student_id_found else (0, 0, 255)
            cv2.rectangle(img, (x, y), (x+w, y+h), color, 2)
            cv2.putText(img, display_name, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

    # Afficher le flux vidéo
    cv2.imshow("Scanner de Presence IA", img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()