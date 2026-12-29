from unittest.mock import patch

from services.email_service import envoyer


def test_envoi():
    with patch("services.email_service.smtplib.SMTP") as smtp:
        envoyer({"utilisateur": "a@exemple.tn", "mot_de_passe": "x"}, "b@exemple.tn", "Sujet", "Texte")
    connexion = smtp.return_value.__enter__.return_value
    connexion.starttls.assert_called_once()
    assert connexion.send_message.call_args[0][0]["To"] == "b@exemple.tn"
