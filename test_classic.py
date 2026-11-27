"""
Tests du raisonnement classique (étapes 1 et 2).   Usage :  python test_classic.py

Trois blocs :
  A. PROFILS DE RÉFÉRENCE (P01..P12 de data/profiles.json) : résultats attendus,
     calculés À LA MAIN à partir des règles de data/rules_classic.py.
     Un profil absent de ATTENDU (ex. un profil ajouté depuis l'interface) est
     IGNORÉ avec un avertissement : il ne fait plus planter le test.
  B. CAS LIMITES SUR DES PROFILS SYNTHÉTIQUES : vérifient chaque seuil (9.9 / 10 / 14 ...)
     sans dépendre de profiles.json, donc insensibles aux modifications faites dans l'interface.
  C. JUSTIFICATION : chaque conclusion doit avoir une preuve qui cite la bonne règle.

Code de sortie : 0 si tout passe, sinon le nombre d'erreurs.
"""
import json
import os

from classic import explain, run_student
from data.rules_classic import RULES, SPECIALITES, profile_to_facts

HERE = os.path.dirname(os.path.abspath(__file__))
erreurs = 0


def verifier(nom, condition, detail=""):
    """Affiche OK / ERREUR et compte les erreurs."""
    global erreurs
    if not condition:
        erreurs += 1
    print(f"  {'OK    ' if condition else 'ERREUR'} {nom}" + (f"   {detail}" if detail else ""))


def lancer(profil):
    return run_student(profil, RULES, profile_to_facts, SPECIALITES)


# ======================================================================
# A. Profils de référence : id -> (accessibles, recommandées)
#    Calcul à la main avec les règles actuelles :
#      A_IA : moyenne>=12, maths>=10, algo>=10
#      A_GL : moyenne>=10, algo>=10, prog>=10
#      A_CS : moyenne>=11, reseaux>=10, prog>=10
# ======================================================================
ATTENDU = {
    "P01": ({"IA", "GL", "CS"}, {"IA"}),
    "P02": ({"IA", "GL", "CS"}, {"GL"}),
    "P03": ({"IA", "GL", "CS"}, {"CS"}),
    "P04": (set(),              set()),
    "P05": ({"IA", "GL", "CS"}, {"IA", "GL", "CS"}),
    "P06": ({"IA", "GL", "CS"}, set()),
    "P07": ({"IA"},             {"IA"}),
    "P08": ({"IA", "GL", "CS"}, {"IA", "CS"}),
    "P09": ({"IA", "GL", "CS"}, {"GL"}),
    "P10": ({"IA", "GL", "CS"}, {"IA"}),
    "P11": ({"IA", "GL", "CS"}, {"GL"}),
    "P12": ({"IA", "GL", "CS"}, {"CS"}),
}

print("A. Profils de référence (data/profiles.json)")
with open(os.path.join(HERE, "data", "profiles.json"), encoding="utf-8") as f:
    profils = json.load(f)

ignores = []
for p in profils:
    if p["id"] not in ATTENDU:
        ignores.append(p["id"])
        continue
    acc, rec = ATTENDU[p["id"]]
    r = lancer(p)
    verifier(p["id"],
             set(r["accessibles"]) == acc and set(r["recommandees"]) == rec,
             f"obtenu={sorted(r['accessibles'])}/{sorted(r['recommandees'])} "
             f"attendu={sorted(acc)}/{sorted(rec)}")
    # cohérence : orientable <=> au moins une spécialité accessible
    verifier(f"{p['id']} orientable", r["orientable"] == bool(acc))

manquants = [i for i in ATTENDU if i not in {p["id"] for p in profils}]
if manquants:
    verifier("profils de référence présents dans profiles.json", False, f"absents : {manquants}")
if ignores:
    print(f"  (ignorés, pas de résultat attendu : {', '.join(ignores)})")


# ======================================================================
# B. Cas limites sur profils synthétiques
# ======================================================================
def faux_profil(**kw):
    p = {"id": "T", "prenom": "t", "nom": "t", "moyenne": 15, "maths": 12, "algo": 12,
         "prog": 12, "reseaux": 12, "competences": [], "interets": []}
    p.update(kw)
    return p


def acc(**kw):
    return set(lancer(faux_profil(**kw))["accessibles"])


def rec(**kw):
    return set(lancer(faux_profil(**kw))["recommandees"])


print("\nB1. Seuils de la moyenne (IA >= 12, CS >= 11, GL >= 10)")
verifier("moyenne 9.9  -> aucune",      acc(moyenne=9.9) == set())
verifier("moyenne 10   -> GL",          acc(moyenne=10) == {"GL"})
verifier("moyenne 10.9 -> GL",          acc(moyenne=10.9) == {"GL"})
verifier("moyenne 11   -> GL, CS",      acc(moyenne=11) == {"GL", "CS"})
verifier("moyenne 11.9 -> GL, CS",      acc(moyenne=11.9) == {"GL", "CS"})
verifier("moyenne 12   -> IA, GL, CS",  acc(moyenne=12) == {"IA", "GL", "CS"})

print("\nB2. Seuil de validation d'une matière (>= 10)")
verifier("maths 9.9   -> IA refusée",    "IA" not in acc(maths=9.9))
verifier("maths 10    -> IA acceptée",   "IA" in acc(maths=10))
verifier("algo 9.9    -> IA et GL refusées, CS acceptée", acc(algo=9.9) == {"CS"})
verifier("prog 9.9    -> GL et CS refusées, IA acceptée", acc(prog=9.9) == {"IA"})
verifier("prog 10     -> les 3 acceptées", acc(prog=10) == {"IA", "GL", "CS"})
verifier("reseaux 9.9 -> CS refusée",    "CS" not in acc(reseaux=9.9))
verifier("reseaux 10  -> CS acceptée",   "CS" in acc(reseaux=10))

print("\nB3. Seuil « fort » (>= 14) et règles de recommandation")
verifier("R_GL_1 : prog 13.9 + intérêt dev -> GL non recommandée",
         "GL" not in rec(prog=13.9, interets=["dev"]))
verifier("R_GL_1 : prog 14   + intérêt dev -> GL recommandée",
         "GL" in rec(prog=14, interets=["dev"]))
verifier("R_IA_1 : ia + maths 14 + python -> IA recommandée",
         "IA" in rec(maths=14, interets=["ia"], competences=["python"]))
verifier("R_IA_1 : sans python -> IA non recommandée",
         "IA" not in rec(maths=14, interets=["ia"]))
verifier("R_IA_1 : maths 13.9 -> IA non recommandée",
         "IA" not in rec(maths=13.9, interets=["ia"], competences=["python"]))
verifier("R_IA_2 : données + maths 14 + algo 14 -> IA recommandée",
         "IA" in rec(maths=14, algo=14, interets=["donnees"]))
verifier("R_IA_2 : algo 13.9 -> IA non recommandée",
         "IA" not in rec(maths=14, algo=13.9, interets=["donnees"]))
verifier("R_GL_2 : poo + projet_equipe (sans intérêt dev) -> GL recommandée",
         "GL" in rec(competences=["poo", "projet_equipe"]))
verifier("R_GL_2 : poo seul -> GL non recommandée",
         "GL" not in rec(competences=["poo"]))
verifier("R_CS_1 : sécurité + réseaux 14 -> CS recommandée",
         "CS" in rec(reseaux=14, interets=["securite"]))
verifier("R_CS_1 : réseaux 13.9 -> CS non recommandée",
         "CS" not in rec(reseaux=13.9, interets=["securite"]))
verifier("R_CS_2 : linux + cryptographie -> CS recommandée",
         "CS" in rec(competences=["linux", "cryptographie"]))
verifier("R_CS_2 : linux seul -> CS non recommandée",
         "CS" not in rec(competences=["linux"]))

print("\nB4. Recommandée implique accessible")
r = lancer(faux_profil(moyenne=9, maths=20, algo=20, prog=20, reseaux=20,
                       interets=["ia", "dev", "securite"],
                       competences=["python", "linux", "cryptographie", "poo", "projet_equipe"]))
verifier("moyenne 9 : aucun accès donc aucune recommandation",
         r["accessibles"] == [] and r["recommandees"] == [] and not r["orientable"])


# ======================================================================
# C. Justification : la preuve cite la bonne règle
# ======================================================================
print("\nC. Justifications")
p = faux_profil(maths=14, interets=["ia"], competences=["python"])
r = lancer(p)
preuve_acc = "\n".join(explain(("accessible", "T", "IA"), r["justif"]))
preuve_rec = "\n".join(explain(("recommande", "T", "IA"), r["justif"]))
verifier("preuve de accessible(T, IA) cite A_IA", "règle A_IA" in preuve_acc)
verifier("preuve de recommande(T, IA) cite R_IA_1 et A_IA",
         "règle R_IA_1" in preuve_rec and "règle A_IA" in preuve_rec)
verifier("la preuve remonte jusqu'aux faits de base", "[fait de base]" in preuve_rec)

print("\n" + ("Tous les tests passent." if erreurs == 0 else f"{erreurs} erreur(s)."))
raise SystemExit(erreurs)