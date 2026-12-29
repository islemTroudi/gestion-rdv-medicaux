"""Identité visuelle MediRendez."""
import base64
import html
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FEMMES = {"Amira", "Leila"}

CSS = """<style>
.stApp{background:#f4f7fe;color:#0b1f55}
h1,h2,h3{color:#0b1f55}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e3eaf8}
[data-testid="stSidebarNav"] a{padding:.65rem .8rem;border-radius:10px}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:#0b57d0}
[data-testid="stSidebarNav"] a[aria-current="page"] *{color:#fff!important}
.stButton button,.stFormSubmitButton button{border-radius:10px;min-height:2.8rem;font-weight:600}
[data-testid="stForm"],[data-testid="stExpander"]{background:#fff;border-radius:16px}
.banniere{display:flex;justify-content:space-between;align-items:center;gap:16px;border-radius:18px;padding:28px 36px;margin-bottom:18px;background:linear-gradient(110deg,#d5e4ff,#eaf1ff)}
.banniere h2{font-size:2.3rem;margin:0;padding:0}
.banniere p{font-size:1.1rem;margin:.6rem 0 0}
.banniere img{width:170px;height:170px;border-radius:50%;object-fit:cover;background:#fff}
.banniere.bleu{background:linear-gradient(110deg,#0b57d0,#8ab4ff)}
.banniere.bleu h2,.banniere.bleu p{color:#fff}
.grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:16px;margin:8px 0 20px}
.tuile,.carte{background:#fff;border:1px solid #e3eaf8;border-radius:16px;padding:18px;box-shadow:0 4px 14px #0b57d00d}
.tuile{text-align:center}
.tuile i{display:inline-block;width:56px;height:56px;line-height:56px;border-radius:50%;background:#dfeaff;font-style:normal;font-size:1.5rem}
.tuile b{display:block;font-size:1.6rem}
.carte{margin-bottom:12px}
</style>"""


def appliquer():
    st.markdown(CSS, unsafe_allow_html=True)
    st.logo(str(ASSETS / "logo.svg"), size="large")


def avatar(nom):
    """Chemin de l'image ; nom = patient, medecin_h ou medecin_f (patient par défaut)."""
    chemin = ASSETS / f"{nom}.png"
    return str(chemin if chemin.exists() else ASSETS / "patient.png")


def avatar_medecin(prenom):
    return avatar("medecin_f" if prenom in FEMMES else "medecin_h")


def banniere(titre, texte="", image=None, bleu=False):
    img = ""
    if image:
        donnees = base64.b64encode(Path(image).read_bytes()).decode()
        img = f'<img alt="" src="data:image/png;base64,{donnees}">'
    st.markdown(f'<div class="banniere{" bleu" if bleu else ""}"><div><h2>{html.escape(titre)}</h2>'
                f'<p>{html.escape(texte)}</p></div>{img}</div>', unsafe_allow_html=True)


def tuiles(*elements):
    corps = "".join(f'<div class="tuile"><i>{i}</i><b>{html.escape(str(v))}</b>{html.escape(t)}</div>'
                    for i, v, t in elements)
    st.markdown(f'<div class="grille">{corps}</div>', unsafe_allow_html=True)


def carte(titre, texte=""):
    st.markdown(f'<div class="carte"><b>{html.escape(titre)}</b><br>{html.escape(str(texte))}</div>',
                unsafe_allow_html=True)
