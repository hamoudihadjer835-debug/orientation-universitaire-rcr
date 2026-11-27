# TP RCR - Système d'orientation universitaire (étapes 1 et 2)

Python 3.8+ , aucune bibliothèque externe.

## Exécution (depuis ce dossier)
    python main.py          # raisonnement classique sur les 12 profils + preuves
    python test_classic.py  # compare le moteur aux résultats calculés à la main

Sorties : results/classic_report.txt (preuves détaillées), results/classic_summary.csv (tableau).

## Contenu
- data/profiles.json      : 12 profils étudiants (étape 1)
- data/rules_classic.py   : spécialités, seuils, abstraction notes -> faits, 10 règles (étapes 1-2)
- classic.py              : moteur de chaînage avant + justification (étape 2)
- main.py, test_classic.py

## Interface graphique (Streamlit)
    pip install -r requirements.txt
    python -m streamlit run app.py

- app.py : ajout, liste, modification et suppression d'étudiants (prénom, nom, notes, ...),
  orientation affichée en direct. Les données sont enregistrées dans data/profiles.json.
- .streamlit/config.toml : thème violet pastel / blanc.
