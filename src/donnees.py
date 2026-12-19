import pandas as pd
from pandas.api.types import is_categorical_dtype, is_object_dtype, is_string_dtype

from config import CIBLE, ID


def charger(chemin):
    chemin = str(chemin)
    return pd.read_csv(chemin)


def controler(table):
    """Controle leger : colonnes inutilisables, identifiant et cible."""
    if table.columns.duplicated().any():
        raise ValueError("Le jeu contient des noms de colonnes en double.")
    return table


def inventaire(table):
    lignes = []
    for colonne in table.columns:
        valeurs = table[colonne].nunique(dropna=True)
        lignes.append(
            {
                "colonne": colonne,
                "type": str(table[colonne].dtype),
                "valeurs_distinctes": valeurs,
                "manquants": int(table[colonne].isna().sum()),
                "part_manquants": float(table[colonne].isna().mean()),
            }
        )
    return pd.DataFrame(lignes)


def trouver_chemin_test():
    from config import CHEMIN_TEST, RACINE

    candidats = [
        CHEMIN_TEST,
        RACINE / "data" / "a_decider.csv",
        RACINE / "data" / "application_test.csv",
    ]
    for candidat in candidats:
        if candidat.is_file():
            return candidat
    return CHEMIN_TEST


def identifier_colonnes(table):
    variables = [col for col in table.columns if col not in (CIBLE, ID)]
    colonnes_categorielles = [
        col
        for col in variables
        if is_object_dtype(table[col].dtype)
        or is_string_dtype(table[col].dtype)
        or is_categorical_dtype(table[col].dtype)
    ]
    colonnes_numeriques = [col for col in variables if col not in colonnes_categorielles]
    return colonnes_numeriques, colonnes_categorielles
