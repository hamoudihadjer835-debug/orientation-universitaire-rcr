"""
Base de connaissances de l'étape 1 + règles de l'étape 2 (logique des prédicats).

Convention : un fait est un tuple (predicat, arg1, arg2, ...).
Dans une règle, un argument qui commence par '?' est une variable (ex. '?x').
Tout le reste est une constante (ex. 'P01', 'IA', 'maths').
"""

# ----------------------------------------------------------------------
# 1. Spécialités et critères
# ----------------------------------------------------------------------
SPECIALITES = {
    "IA": "Intelligence artificielle",
    "GL": "Génie logiciel",
    "CS": "Cybersécurité",
}

MATIERES = ["maths", "algo", "prog", "reseaux"]

# Seuils utilisés pour transformer les notes /20 en faits symboliques.
SEUIL_VALIDE = 10       # valide_en(X, m) <=>  note_m >= 10  (module validé)
SEUIL_FORT = 14         # fort_en(X, m)  <=>  note_m >= 14
SEUILS_MOYENNE = [10, 11, 12]   # moyenne_ge(X, s) <=> moyenne >= s (10 = année validée)


# ----------------------------------------------------------------------
# 2. Profil (données brutes) -> faits (logique)
# ----------------------------------------------------------------------
def profile_to_facts(p):
    """Règles d'abstraction : transforme un profil numérique en faits."""
    x = p["id"]
    facts = set()
    for s in SEUILS_MOYENNE:
        if p["moyenne"] >= s:
            facts.add(("moyenne_ge", x, s))
    for m in MATIERES:
        if p[m] >= SEUIL_VALIDE:
            facts.add(("valide_en", x, m))
        if p[m] >= SEUIL_FORT:
            facts.add(("fort_en", x, m))
    for c in p["competences"]:
        facts.add(("competence", x, c))
    for i in p["interets"]:
        facts.add(("interet", x, i))
    return facts


# ----------------------------------------------------------------------
# 3. Règles de déduction (clauses de Horn)
#    (nom, [prémisses], conclusion, description en français)
# ----------------------------------------------------------------------
RULES = [
    # ---- Conditions d'accès --------------------------------------------
    ("A_IA",
     [("moyenne_ge", "?x", 12),
      ("valide_en", "?x", "maths"), ("valide_en", "?x", "algo")],
     ("accessible", "?x", "IA"),
     "moyenne >= 12, maths et algo validés (>= 10)"),

    ("A_GL",
     [("moyenne_ge", "?x", 10),
      ("valide_en", "?x", "algo"), ("valide_en", "?x", "prog")],
     ("accessible", "?x", "GL"),
     "moyenne >= 10, algo et programmation validés (>= 10)"),

    ("A_CS",
     [("moyenne_ge", "?x", 11),
      ("valide_en", "?x", "reseaux"), ("valide_en", "?x", "prog")],
     ("accessible", "?x", "CS"),
     "moyenne >= 11, réseaux et programmation validés (>= 10)"),

    # ---- Recommandations (deux règles par spécialité) -----------------
    ("R_IA_1",
     [("accessible", "?x", "IA"), ("interet", "?x", "ia"),
      ("fort_en", "?x", "maths"), ("competence", "?x", "python")],
     ("recommande", "?x", "IA"),
     "IA accessible + intérêt pour l'IA + fort en maths + sait programmer en Python"),

    ("R_IA_2",
     [("accessible", "?x", "IA"), ("interet", "?x", "donnees"),
      ("fort_en", "?x", "maths"), ("fort_en", "?x", "algo")],
     ("recommande", "?x", "IA"),
     "IA accessible + intérêt pour les données + fort en maths et en algo"),

    ("R_GL_1",
     [("accessible", "?x", "GL"), ("interet", "?x", "dev"),
      ("fort_en", "?x", "prog")],
     ("recommande", "?x", "GL"),
     "GL accessible + intérêt pour le développement + fort en programmation"),

    ("R_GL_2",
     [("accessible", "?x", "GL"), ("competence", "?x", "poo"),
      ("competence", "?x", "projet_equipe")],
     ("recommande", "?x", "GL"),
     "GL accessible + maîtrise la POO + expérience de projet en équipe"),

    ("R_CS_1",
     [("accessible", "?x", "CS"), ("interet", "?x", "securite"),
      ("fort_en", "?x", "reseaux")],
     ("recommande", "?x", "CS"),
     "CS accessible + intérêt pour la sécurité + fort en réseaux"),

    ("R_CS_2",
     [("accessible", "?x", "CS"), ("competence", "?x", "linux"),
      ("competence", "?x", "cryptographie")],
     ("recommande", "?x", "CS"),
     "CS accessible + compétences Linux et cryptographie"),

    # ---- Règle générale avec deux variables ----------------------------
    ("R_ORIENTABLE",
     [("accessible", "?x", "?s")],
     ("orientable", "?x"),
     "Un étudiant ayant au moins une spécialité accessible est orientable"),
]
