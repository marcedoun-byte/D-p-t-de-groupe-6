from pathlib import Path


RACINE = Path(__file__).resolve().parent
CHEMIN_TRAIN = RACINE / "data" / "train.csv"
CHEMIN_TEST = RACINE / "data" / "test.csv"
SORTIES = RACINE / "sorties"
CIBLE = "TARGET"
ID = "SK_ID_CURR"
GRAINE = 42
TAILLE_CONTROLE = 0.20
