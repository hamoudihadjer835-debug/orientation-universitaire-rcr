"""
Interface Streamlit du système d'orientation universitaire.
Lancer :  python -m streamlit run app.py     (depuis le dossier du projet)

Fonctions : ajouter un étudiant, voir la liste, modifier / supprimer, voir l'orientation.
"""
import json
import os

import streamlit as st

from classic import run_student
from data.rules_classic import RULES, SPECIALITES, profile_to_facts

HERE = os.path.dirname(os.path.abspath(__file__))
PROFILES_PATH = os.path.join(HERE, "data", "profiles.json")

COMPETENCES = ["python", "statistiques", "poo", "web", "git", "projet_equipe",
               "linux", "cryptographie", "reseaux_admin"]
INTERETS = ["ia", "donnees", "dev", "securite"]
NEW = "➕ Nouvel étudiant"

st.set_page_config(page_title="Orientation universitaire", page_icon="🎓", layout="wide")

st.markdown("""
<style>
  .block-container {padding-top: 2rem; max-width: 1200px;}
  h1, h2, h3 {color: #6c5ba7;}
  .badge {display:inline-block; padding:4px 14px; margin:2px 6px 2px 0; border-radius:14px;
          font-weight:600; font-size:0.95rem;}
  .b-acc {background:#ece6fa; color:#5b4b9a;}
  .b-rec {background:#d9cdf7; color:#3f2f7d; border:1px solid #9b87d8;}
  .b-none {background:#f4f0fb; color:#8a82a3;}
  .card {background:#f4f0fb; border-radius:14px; padding:14px 18px; margin-bottom:10px;}
  div.stButton > button {border-radius:10px;}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------------
# Données
# ----------------------------------------------------------------------
def load_profiles():
    with open(PROFILES_PATH, encoding="utf-8") as f:
        profs = json.load(f)
    for p in profs:                       # compatibilité avec d'anciens fichiers
        if "prenom" not in p:
            p["prenom"], p["nom"] = p.get("nom", ""), ""
    return profs


def save_profiles(profs):
    with open(PROFILES_PATH, "w", encoding="utf-8") as f:
        json.dump(profs, f, ensure_ascii=False, indent=2)


def num(v):
    """12.0 -> 12 pour un JSON propre."""
    return int(v) if float(v).is_integer() else round(float(v), 2)


def next_id(profs):
    nums = [int(p["id"][1:]) for p in profs if p["id"][1:].isdigit()]
    return f"P{(max(nums) + 1 if nums else 1):02d}"


def full_name(p):
    return f"{p.get('prenom', '')} {p.get('nom', '')}".strip() or "Sans nom"


def label(p):
    return f"{p['id']} - {full_name(p)}"


DEFAULT_FORM = {"prenom": "", "nom": "", "moyenne": 12.0, "maths": 12.0, "algo": 12.0,
                "prog": 12.0, "reseaux": 12.0,
                "competences": [], "interets": []}


def load_into_form(profile):
    for k in DEFAULT_FORM:
        st.session_state["f_" + k] = profile.get(k, DEFAULT_FORM[k])


def on_select():
    choice = st.session_state["selected"]
    if choice == NEW:
        load_into_form(DEFAULT_FORM)
    else:
        pid_ = choice.split(" - ")[0]
        load_into_form(next(p for p in st.session_state["profiles"] if p["id"] == pid_))


def current_profile(pid_):
    ss = st.session_state
    return {
        "id": pid_,
        "prenom": ss["f_prenom"].strip(),
        "nom": ss["f_nom"].strip(),
        "moyenne": num(ss["f_moyenne"]),
        "maths": num(ss["f_maths"]),
        "algo": num(ss["f_algo"]),
        "prog": num(ss["f_prog"]),
        "reseaux": num(ss["f_reseaux"]),
        "competences": list(ss["f_competences"]),
        "interets": list(ss["f_interets"]),
    }


def save_cb():
    """Callback : s'exécute avant la création des widgets, donc on peut modifier 'selected'."""
    profs = st.session_state["profiles"]
    sel = st.session_state["selected"]
    new = sel == NEW
    pid_ = next_id(profs) if new else sel.split(" - ")[0]
    prof = current_profile(pid_)
    if new:
        profs.append(prof)
    else:
        idx = next(i for i, p in enumerate(profs) if p["id"] == pid_)
        profs[idx] = prof
    save_profiles(profs)
    st.session_state["selected"] = label(prof)


def delete_cb():
    profs = st.session_state["profiles"]
    pid_ = st.session_state["selected"].split(" - ")[0]
    profs[:] = [p for p in profs if p["id"] != pid_]
    save_profiles(profs)
    if profs:
        st.session_state["selected"] = label(profs[0])
        load_into_form(profs[0])
    else:
        st.session_state["selected"] = NEW
        load_into_form(DEFAULT_FORM)


def badges(items, css):
    if not items:
        return '<span class="badge b-none">aucune</span>'
    return "".join(f'<span class="badge {css}">{s}</span>' for s in items)


if "profiles" not in st.session_state:
    st.session_state["profiles"] = load_profiles()
    first = st.session_state["profiles"][0] if st.session_state["profiles"] else None
    if first:
        load_into_form(first)
        st.session_state["selected"] = label(first)
    else:
        load_into_form(DEFAULT_FORM)
        st.session_state["selected"] = NEW

profiles = st.session_state["profiles"]

# ----------------------------------------------------------------------
# En-tête + sélection
# ----------------------------------------------------------------------
st.title("🎓 Orientation universitaire")

st.selectbox("Étudiant", [label(p) for p in profiles] + [NEW], key="selected", on_change=on_select)
is_new = st.session_state["selected"] == NEW
pid = next_id(profiles) if is_new else st.session_state["selected"].split(" - ")[0]

left, right = st.columns([1, 1.4], gap="large")

# ----------------------------------------------------------------------
# Formulaire (ajout / modification)
# ----------------------------------------------------------------------
with left:
    st.subheader("Nouvel étudiant" if is_new else "Modifier l'étudiant")
    n1, n2 = st.columns(2)
    n1.text_input("Prénom", key="f_prenom")
    n2.text_input("Nom", key="f_nom")
    st.number_input("Moyenne générale", 0.0, 20.0, step=0.1, key="f_moyenne")
    c1, c2 = st.columns(2)
    c1.number_input("Maths", 0.0, 20.0, step=0.5, key="f_maths")
    c2.number_input("Algorithmique", 0.0, 20.0, step=0.5, key="f_algo")
    c1.number_input("Programmation", 0.0, 20.0, step=0.5, key="f_prog")
    c2.number_input("Réseaux", 0.0, 20.0, step=0.5, key="f_reseaux")
    known_c = sorted(set(COMPETENCES) | set(st.session_state["f_competences"]))
    known_i = sorted(set(INTERETS) | set(st.session_state["f_interets"]))
    st.multiselect("Compétences", known_c, key="f_competences")
    st.multiselect("Intérêts", known_i, key="f_interets")

    b1, b2 = st.columns(2)
    b1.button("💾 Enregistrer", width="stretch", on_click=save_cb)
    b2.button("🗑️ Supprimer", width="stretch", disabled=is_new, on_click=delete_cb)

# ----------------------------------------------------------------------
# Orientation + liste
# ----------------------------------------------------------------------
with right:
    st.subheader("Orientation")
    profile = current_profile(pid)
    res = run_student(profile, RULES, profile_to_facts, SPECIALITES)
    st.markdown(
        f'<div class="card"><b>{full_name(profile)}</b><br><br>'
        f'<b>Spécialités accessibles</b><br>{badges(res["accessibles"], "b-acc")}<br><br>'
        f'<b>Spécialités recommandées</b><br>{badges(res["recommandees"], "b-rec")}</div>',
        unsafe_allow_html=True)
    st.caption("Le résultat se met à jour à chaque modification du formulaire, "
               "même avant d'enregistrer.")

    st.subheader("Liste des étudiants")
    rows = []
    for p in profiles:
        r = run_student(p, RULES, profile_to_facts, SPECIALITES)
        rows.append({"ID": p["id"], "Prénom": p.get("prenom", ""), "Nom": p.get("nom", ""),
                     "Accessibles": ", ".join(r["accessibles"]) or "-",
                     "Recommandées": ", ".join(r["recommandees"]) or "-"})
    st.dataframe(rows, width="stretch", hide_index=True)
