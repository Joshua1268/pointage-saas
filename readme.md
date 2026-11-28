# Pointage SaaS

Pointage automatique des étudiants par reconnaissance faciale. Une webcam placée à l'entrée d'une salle reconnaît les étudiants, et l'application Django vérifie qu'ils ont bien cours dans cette salle à ce moment-là avant d'enregistrer leur présence.

## Fonctionnement

```
Webcam ──> scanner.py ──────────────> API Django ──────────> Base de données
           1. détecte le visage       3. vérifie l'emploi     présences
              (cvzone)                   du temps de la salle
           2. reconnaît l'étudiant    4. enregistre la présence
              (DeepFace, VGG-Face)       une fois par jour et par cours
```

1. **Inscription** : depuis l'administration Django, on crée l'étudiant et on ajoute quelques photos de lui. Elles sont rangées dans `media/db_faces/<id de l'étudiant>/`.
2. **Détection** : `scanner.py` lit le flux de la webcam et repère les visages avec cvzone, plus rapide que DeepFace pour cette étape.
3. **Reconnaissance** : chaque visage est comparé aux photos enregistrées avec DeepFace (modèle VGG-Face). Le nom du dossier trouvé donne l'identifiant de l'étudiant.
4. **Pointage** : le scanner envoie l'identifiant et la salle à `POST /api/pointer/`. L'API cherche dans l'emploi du temps un cours de cet étudiant, dans cette salle, à l'heure actuelle. Si elle en trouve un, la présence est enregistrée, une seule fois par jour et par cours.
5. **Suivi** : le tableau de bord (`/`) affiche le cours en cours dans la salle, les inscrits, les présents et les absents.

Un délai de 10 secondes évite d'envoyer plusieurs fois le même étudiant à l'API.

## Modèle de données

| Table | Rôle |
|---|---|
| `Etudiant` | Nom, prénom, email, identifiant UUID |
| `PhotoEtudiant` | Photos de référence pour la reconnaissance |
| `Cours` | Intitulé et salle |
| `EmploiDuTemps` | Quel étudiant suit quel cours, quel jour, à quelle heure |
| `Presence` | Présence enregistrée (étudiant, cours, horodatage) |

## Stack

Python, Django 5.2, OpenCV, cvzone, DeepFace (VGG-Face), TensorFlow, SQLite.

## Installation

Prérequis : Python 3.10 ou plus récent, [uv](https://github.com/astral-sh/uv), `cmake` (nécessaire à certaines dépendances de vision) et une webcam.

```bash
uv venv && source .venv/bin/activate
uv pip install -r requirements.txt

cp .env.example .env          # puis renseigner DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Dans l'administration (`http://127.0.0.1:8000/admin/`), créer un cours dans la salle `B101`, des étudiants avec leurs photos, puis leur emploi du temps.

Dans un second terminal, lancer le scanner :

```bash
python scanner.py             # touche q pour quitter
```

La salle surveillée et l'adresse de l'API se règlent en haut de `scanner.py` (`SALLE_ID`, `URL_API_DJANGO`).

## API

`POST /api/pointer/`

```json
{ "student_id": "<uuid>", "salle_id": "B101" }
```

| Réponse | Signification |
|---|---|
| `ok` | Présence enregistrée |
| `deja_present` | Déjà pointé pour ce cours aujourd'hui |
| `hors_horaire` | Pas de cours pour cet étudiant dans cette salle maintenant |
| `404` | Étudiant inconnu |

## Limites actuelles

- Une seule salle par scanner, réglée dans le code.
- L'API n'est pas authentifiée : elle est prévue pour un réseau local.
- La reconnaissance tourne sur le processeur, image par image, sans file d'attente.

## Auteur

**Josué Kouassi**, ML Engineer et AI Engineer

Email : josue.kouassi.ds@gmail.com
