# Pointage SaaS

Pointage des étudiants par reconnaissance faciale. Une webcam à l'entrée de la salle reconnaît l'étudiant, et l'application Django enregistre sa présence s'il a bien cours dans cette salle à cette heure-là.

## Fonctionnement

`scanner.py` lit la webcam, détecte les visages avec cvzone puis les compare aux photos des étudiants avec DeepFace (VGG-Face). Quand un étudiant est reconnu, il envoie son identifiant et la salle à `POST /api/pointer/`. L'API vérifie l'emploi du temps et enregistre la présence une seule fois par jour et par cours. Le tableau de bord (`/`) affiche le cours en cours, les présents et les absents.

Les étudiants, leurs photos, les cours et l'emploi du temps se gèrent dans l'administration Django.

## Lancer

Il faut Python 3.10 ou plus récent, `cmake` et une webcam.

```bash
pip install -r requirements.txt
cp .env.example .env          # mettre DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Puis, dans un second terminal :

```bash
python scanner.py             # q pour quitter
```

La salle surveillée et l'adresse de l'API se règlent en haut de `scanner.py`. L'API n'est pas authentifiée : elle est prévue pour tourner sur un réseau local.
