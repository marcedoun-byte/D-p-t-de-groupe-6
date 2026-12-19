import joblib
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier


def entrainer(x_apprentissage, cible, graine=42, type_modele="logistique", **parametres):
    if type_modele == "arbre":
        modele = DecisionTreeClassifier(random_state=graine, max_depth=parametres.get("max_depth", 8))
    elif type_modele == "foret":
        modele = RandomForestClassifier(
            n_estimators=parametres.get("n_estimators", 60),
            max_depth=parametres.get("max_depth", 12),
            min_samples_leaf=parametres.get("min_samples_leaf", 20),
            n_jobs=-1,
            random_state=graine,
            class_weight="balanced",
        )
    elif type_modele == "boosting":
        modele = HistGradientBoostingClassifier(
            max_iter=parametres.get("max_iter", 100),
            max_depth=parametres.get("max_depth", 6),
            learning_rate=parametres.get("learning_rate", 0.08),
            random_state=graine,
        )
        if hasattr(x_apprentissage, "toarray"):
            x_apprentissage = x_apprentissage.toarray()
    else:
        modele = LogisticRegression(
            max_iter=500,
            class_weight="balanced",
            random_state=graine,
        )
    modele.fit(x_apprentissage, cible)
    return modele


def predire(modele, x):
    if hasattr(x, "toarray") and modele.__class__.__name__ == "HistGradientBoostingClassifier":
        x = x.toarray()
    if hasattr(modele, "predict_proba"):
        return modele.predict_proba(x)[:, 1]
    return modele.predict(x)


def enregistrer(modele, preparateur, chemin):
    joblib.dump({"modele": modele, "preparateur": preparateur}, chemin)


def charger(chemin):
    return joblib.load(chemin)
