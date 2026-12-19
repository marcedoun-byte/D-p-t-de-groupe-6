import csv
from pathlib import Path

import pandas as pd
from datetime import date

from config import CIBLE, ID, SORTIES


def ecrire_soumission(modele, preparateur, chemin_test):
    import src.donnees as donnees
    import src.modeles as modeles

    test = donnees.charger(chemin_test)
    x_test = preparateur.transform(test.reindex(columns=list(preparateur.feature_names_in_), fill_value=None))
    predictions = modeles.predire(modele, x_test)
    soumission = pd.DataFrame({ID: test[ID].to_numpy(), CIBLE: predictions})
    SORTIES.mkdir(parents=True, exist_ok=True)
    soumission.to_csv(SORTIES / "soumission.csv", index=False)
    return soumission


def ecrire_essais_csv(chemin="sorties/essais.csv"):
    """Cree le tableau des essais avec une ligne de bruit reproductible."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    colonnes = [
        "date", "etape", "nom", "attendu", "reference", "obtenu",
        "delta", "barre", "verdict", "auteur",
    ]
    if not chemin.exists():
        with chemin.open("w", newline="", encoding="utf-8") as fichier:
            writer = csv.DictWriter(fichier, fieldnames=colonnes)
            writer.writeheader()
            writer.writerow({
                "date": date.today().isoformat(),
                "etape": "4.8",
                "nom": "aucune_mutation",
                "attendu": "aucune variation attendue",
                "reference": "0.000000",
                "obtenu": "0.000000",
                "delta": "0.000000",
                "barre": "0.010000",
                "verdict": "dans le bruit",
                "auteur": "groupe-6",
            })
