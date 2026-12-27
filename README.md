# Gestion des rendez-vous médicaux

    python -m venv .venv
    .venv\Scripts\activate        # macOS/Linux : source .venv/bin/activate
    pip install -r requirements.txt
    python -m core.seed
    streamlit run app.py

Comptes fictifs (mot de passe `Demo1234!`) : alice.test@exemple.tn, sami.benali@exemple.tn.

Tester une page sans la connexion : définir `RDV_DEMO=patient` ou `medecin` avant le lancement
(PowerShell : `$env:RDV_DEMO="patient"`).
