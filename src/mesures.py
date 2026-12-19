import numpy as np
from sklearn.metrics import roc_auc_score


def calculer(cible, prediction):
    return float(roc_auc_score(cible, prediction))


def barre_bruit(references):
    references = np.asarray(references, dtype=float)
    if len(references) < 2:
        return 0.01
    return float(np.std(references, ddof=1))
