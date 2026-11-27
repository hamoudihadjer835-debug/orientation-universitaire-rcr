"""
Point d'entrée : exécute le raisonnement classique (étape 2) sur tous les profils.
Usage :  python main.py            (depuis le dossier du projet)
Sorties : affichage console + results/classic_report.txt + results/classic_summary.csv
"""
import csv
import json
import os
import sys

from classic import explain, fmt, missing_premises, run_student
from data.rules_classic import RULES, SPECIALITES, profile_to_facts

HERE = os.path.dirname(os.path.abspath(__file__))


def load_profiles():
    with open(os.path.join(HERE, "data", "profiles.json"), encoding="utf-8") as f:
        return json.load(f)


def student_report(res):
    p, x = res["profil"], res["profil"]["id"]
    out = []
    out.append("=" * 78)
    out.append(f"{x} - {(p['prenom'] + ' ' + p['nom']).strip()}")
    out.append(
        f"  moyenne={p['moyenne']}  maths={p['maths']}  algo={p['algo']}  prog={p['prog']}  "
        f"reseaux={p['reseaux']}"
    )
    out.append(f"  competences={p['competences']}  interets={p['interets']}")
    out.append("")
    out.append(f"  Spécialités accessibles   : {res['accessibles'] or 'aucune'}")
    out.append(f"  Spécialités recommandées  : {res['recommandees'] or 'aucune'}")
    out.append(f"  Orientable                : {res['orientable']}")
    out.append("")

    for s in SPECIALITES:
        out.append(f"  --- {s} ({SPECIALITES[s]}) ---")
        # Accessibilité
        if s in res["accessibles"]:
            out.append("  Accessible, preuve :")
            out += ["    " + l for l in explain(("accessible", x, s), res["justif"])]
        else:
            name, miss = missing_premises(RULES, "accessible", x, s, res["facts"])
            out.append(f"  Non accessible. Règle {name} : prémisses non satisfaites -> "
                       + ", ".join(fmt(m) for m in miss))
        # Recommandation (seulement utile si accessible)
        if s in res["recommandees"]:
            out.append("  Recommandée, preuve :")
            out += ["    " + l for l in explain(("recommande", x, s), res["justif"])]
            autres = [r for r, _ in res["justif"][("recommande", x, s)][1:]]
            if autres:
                out.append(f"    (autres règles qui concluent aussi : {', '.join(autres)})")
        elif s in res["accessibles"]:
            name, miss = missing_premises(RULES, "recommande", x, s, res["facts"])
            out.append(f"  Non recommandée. Règle la plus proche {name} : manque -> "
                       + ", ".join(fmt(m) for m in miss))
        out.append("")
    return "\n".join(out)


def main():
    profiles = load_profiles()
    results = [run_student(p, RULES, profile_to_facts, SPECIALITES) for p in profiles]

    # Rapport détaillé
    detail = "\n".join(student_report(r) for r in results)

    # Tableau récapitulatif
    lines = ["", "=" * 78, "RÉCAPITULATIF - LOGIQUE CLASSIQUE", "=" * 78,
             f"{'ID':<5}{'Étudiant':<18}{'Accessibles':<16}{'Recommandées':<16}Orientable"]
    for r in results:
        p = r["profil"]
        lines.append(f"{p['id']:<5}{(p['prenom'] + ' ' + p['nom']).strip():<18}{','.join(r['accessibles']) or '-':<16}"
                     f"{','.join(r['recommandees']) or '-':<16}{'oui' if r['orientable'] else 'non'}")
    summary = "\n".join(lines)

    print(detail)
    print(summary)

    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", "classic_report.txt"), "w", encoding="utf-8") as f:
        f.write(detail + "\n" + summary + "\n")
    with open(os.path.join(HERE, "results", "classic_summary.csv"), "w",
              newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "prenom", "nom", "accessibles", "recommandees", "orientable"])
        for r in results:
            p = r["profil"]
            w.writerow([p["id"], p["prenom"], p["nom"], " ".join(r["accessibles"]),
                        " ".join(r["recommandees"]), r["orientable"]])
    return results


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
