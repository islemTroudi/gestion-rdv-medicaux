import html

import streamlit as st


def appliquer():
    st.markdown("""<style>
    .banniere{background:#3B71B1;color:#fff;border-radius:12px;padding:24px;margin-bottom:16px}
    .banniere h2{color:#fff;margin:0}
    .carte{background:#fff;color:#2F3640;border:1px solid #D5DCE5;border-radius:12px;padding:16px;margin-bottom:12px}
    </style>""", unsafe_allow_html=True)


def banniere(titre, texte=""):
    st.markdown(f'<div class="banniere"><h2>{html.escape(titre)}</h2>{html.escape(texte)}</div>',
                unsafe_allow_html=True)


def carte(titre, texte=""):
    st.markdown(f'<div class="carte"><b>{html.escape(titre)}</b><br>{html.escape(str(texte))}</div>',
                unsafe_allow_html=True)
