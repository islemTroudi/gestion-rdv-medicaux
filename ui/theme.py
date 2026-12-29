"""Identité visuelle MediRendez."""
import html
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FEMMES = {"Amira", "Leila"}

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700;800&display=swap');
.stApp{background:#f4f7fe;color:#0b1f55;font-family:Figtree,sans-serif}
.stApp p,.stApp label,.stApp input,.stApp button,h1,h2,h3{font-family:Figtree,sans-serif;color:inherit}
h1,h2,h3{color:#0b1f55;font-weight:800}
[data-testid="stMainBlockContainer"]{max-width:1240px;padding-top:4.5rem}
[data-testid="stHeader"]{background:#fffffff2;border-bottom:1px solid #e6ecf8}
[data-testid="stSidebar"]{background:#fff;border-right:1px solid #e3eaf8}
[data-testid="stSidebarNav"] a{padding:.75rem .9rem;border-radius:10px;margin-bottom:4px}
[data-testid="stSidebarNav"] a span{font-weight:600;color:#0b1f55}
[data-testid="stSidebarNav"] a[aria-current="page"]{background:#0b57d0;box-shadow:0 6px 14px #0b57d040}
[data-testid="stSidebarNav"] a[aria-current="page"] span{color:#fff}
.stButton button,.stFormSubmitButton button,[data-testid="stPopover"] button{border-radius:10px;min-height:3rem;font-weight:700;border:1px solid #bcd0f7;color:#0b57d0;background:#fff}
button[kind="primary"],button[kind="primaryFormSubmit"]{background:#0b57d0!important;color:#fff!important;box-shadow:0 8px 18px #0b57d038}
button[kind="primary"] p,button[kind="primaryFormSubmit"] p{color:#fff}
[data-testid="stForm"],[data-testid="stExpander"]{background:#fff;border:1px solid #e3eaf8;border-radius:18px;box-shadow:0 8px 24px #0b57d00f}
[data-baseweb="input"],[data-baseweb="select"]>div{border-radius:10px;background:#f7f9ff}
[class*="st-key-hero"]{background:linear-gradient(105deg,#d6e4ff,#e8f0ff);border-radius:18px;padding:28px 0 28px 36px;overflow:hidden}
.st-key-hero_medecin{background:linear-gradient(105deg,#0b57d0,#3f82ee 55%,#9cc2ff);color:#fff}
.st-key-hero_medecin h1,.st-key-hero_medecin p{color:#fff}
[class*="st-key-hero"] h1{font-size:2.6rem;line-height:1.15;padding:0}
[class*="st-key-hero"] img{-webkit-mask-image:linear-gradient(90deg,#0000,#000 18%);mask-image:linear-gradient(90deg,#0000,#000 18%)}
.grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:20px;margin:14px 0 22px}
.tuile,.carte,.ligne{background:#fff;border:1px solid #e3eaf8;border-radius:16px;box-shadow:0 6px 20px #0b57d00d}
.tuile{text-align:center;padding:18px}
.tuile i,.puce i{display:inline-flex;align-items:center;justify-content:center;width:56px;height:56px;border-radius:50%}
.tuile b{display:block;font-size:1.7rem;font-weight:800}
.bleu{background:#dfeaff;color:#0b57d0}.vert{background:#dcf7ec;color:#059669}.violet{background:#eee4ff;color:#7c3aed}.orange{background:#ffeada;color:#f26a0d}
.carte{padding:16px 18px;margin-bottom:12px}
.ligne{display:flex;gap:18px;align-items:center;padding:12px 16px;margin-bottom:10px;background:#f7f9ff}
.date{background:#e3ecff;border-radius:12px;padding:8px 16px;text-align:center;font-size:1.6rem;font-weight:800;line-height:1.1}
.date small{display:block;font-size:.9rem;color:#0b57d0}
.badge{margin-left:auto;background:#dcf7ec;color:#047857;border-radius:999px;padding:7px 16px;font-weight:700}
.puce{display:flex;gap:14px;align-items:center;margin:12px 0}.puce i{width:44px;height:44px}
.pied{background:#162552;color:#fff;border-radius:16px;padding:24px 32px;margin-top:28px;font-size:1.2rem;font-weight:700}
.pied small{display:block;font-weight:400;opacity:.8}
.profil{display:flex;justify-content:flex-end;align-items:center;gap:10px;font-weight:700}
.profil span{background:#0b57d0;color:#fff;border-radius:50%;width:42px;height:42px;display:flex;align-items:center;justify-content:center}
@media(max-width:700px){[class*="st-key-hero"]{padding:20px}[class*="st-key-hero"] h1{font-size:1.8rem}}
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


def icone(nom):
    return (ASSETS / "icons" / f"{nom}.svg").read_text(encoding="utf-8")


def heros(cle, titre, texte, image):
    """Bannière illustrée ; renvoie la zone de gauche pour y placer des boutons."""
    with st.container(key=cle):
        gauche, droite = st.columns([1.35, 1], vertical_alignment="center")
        gauche.title(titre, anchor=False)
        gauche.write(texte)
        droite.image(str(ASSETS / f"{image}.png"), width="stretch")
    return gauche


def tuiles(*elements):
    corps = "".join(f'<div class="tuile"><i class="{c}">{icone(i)}</i><b>{html.escape(str(v))}</b>{html.escape(t)}</div>'
                    for i, v, t, c in elements)
    st.markdown(f'<div class="grille">{corps}</div>', unsafe_allow_html=True)


def puce(nom, texte, couleur="bleu"):
    st.markdown(f'<div class="puce"><i class="{couleur}">{icone(nom)}</i>{html.escape(texte)}</div>',
                unsafe_allow_html=True)


def ligne_rdv(debut, titre, detail, statut="CONFIRME"):
    mois = "Janv. Févr. Mars Avr. Mai Juin Juil. Août Sept. Oct. Nov. Déc.".split()[int(debut[5:7]) - 1]
    st.markdown(f'<div class="ligne"><div class="date">{debut[8:10]}<small>{mois}</small></div>'
                f'<div><b>{html.escape(titre)}</b><br>{html.escape(detail)} à {debut[11:16].replace(":", "h")}</div>'
                f'<span class="badge">{"Confirmé" if statut == "CONFIRME" else "En attente"}</span></div>', unsafe_allow_html=True)


def profil(nom):
    st.markdown(f'<div class="profil"><span>{html.escape(nom[:2].upper())}</span>{html.escape(nom)}</div>',
                unsafe_allow_html=True)


def carte(titre, texte=""):
    st.markdown(f'<div class="carte"><b>{html.escape(titre)}</b><br>{html.escape(str(texte))}</div>',
                unsafe_allow_html=True)
