from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


from src.donnees import identifier_colonnes


def ajuster(table, mise_a_echelle=False):
    """Ajuste les transformations sur l'apprentissage uniquement."""
    numeriques, categorieles = identifier_colonnes(table)

    numerique = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="median")),
            ("echelle", StandardScaler()) if mise_a_echelle else ("passe", "passthrough"),
        ]
    )
    categorielles = Pipeline(
        [
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=True)),
        ]
    )
    if not numeriques:
        numerique = "drop"
    if not categorieles:
        categorielles = "drop"

    preparateur = ColumnTransformer(
        [
            ("numerique", numerique, numeriques),
            ("categoriel", categorielles, categorieles),
        ],
        remainder="drop",
    )
    preparateur.fit(table[numeriques + categorieles])
    return preparateur


def appliquer(preparateur, table):
    colonnes = list(preparateur.feature_names_in_)
    brut = table.reindex(columns=colonnes)
    return preparateur.transform(brut)


def preparer(table, mise_a_echelle=False):
    """Point d'entree unique de la preparation."""
    preparateur = ajuster(table, mise_a_echelle=mise_a_echelle)
    return preparateur, appliquer(preparateur, table)
