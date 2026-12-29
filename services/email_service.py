"""Envoi d'e-mails réels par SMTP, configuré dans .streamlit/secrets.toml."""
import smtplib
import ssl
from email.message import EmailMessage


def envoyer(config, destinataire, sujet, texte):
    message = EmailMessage()
    message["From"] = f"MediRendez <{config['utilisateur']}>"
    message["To"] = destinataire
    message["Subject"] = sujet
    message.set_content(texte)
    with smtplib.SMTP(config.get("serveur", "smtp.gmail.com"), int(config.get("port", 587)), timeout=15) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(config["utilisateur"], config["mot_de_passe"])
        smtp.send_message(message)
