# MediRendez — gestion des rendez-vous médicaux

## Installation (Windows, PowerShell)
    python -m venv .venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
    .venv\Scripts\activate
    pip install -r requirements.txt
    python -m core.seed
    streamlit run app.py

Tests : `python -m pytest -q`

## Comptes de démonstration (mot de passe `Demo1234!`)
- Patient : alice.test@exemple.tn
- Médecin : sami.benali@exemple.tn
- Administrateur : admin.systeme@exemple.tn

## Mode d'emploi
- **Patient** : choisir un médecin (filtre par spécialité), demander un créneau, suivre, modifier ou annuler ses rendez-vous.
- **Médecin** : accepter ou refuser les demandes, consulter son planning, gérer ses créneaux.
- **Administrateur** : créer et désactiver des comptes.

## E-mail réel (mot de passe oublié)
Créer `.streamlit/secrets.toml` (jamais envoyé sur Git) :

    [email]
    utilisateur = "votre.adresse@gmail.com"
    mot_de_passe = "mot de passe d'application"
    url = "http://localhost:8501"

Les notifications restent dans l'application.
