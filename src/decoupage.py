from sklearn.model_selection import train_test_split

from config import CIBLE, GRAINE, TAILLE_CONTROLE


def separer(table, graine=GRAINE, taille_controle=TAILLE_CONTROLE):
    apprentissage, controle = train_test_split(
        table,
        test_size=taille_controle,
        random_state=graine,
        stratify=table[CIBLE],
    )
    return apprentissage, controle
