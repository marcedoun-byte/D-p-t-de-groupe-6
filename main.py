"""Point d'entree du pipeline."""

import argparse
from pathlib import Path

import pandas as pd

import config
from src import decoupage, donnees, mesures, modeles, preparation, rapport


def pipeline(graine=config.GRAINE):
    brut = donnees.charger(config.CHEMIN_TRAIN)
    propre = donnees.controler(brut)
    apprentissage, controle = decoupage.separer(propre, graine=graine)

    preparateur = preparation.ajuster(apprentissage)
    x_train = preparation.appliquer(preparateur, apprentissage)
    x_ctrl = preparation.appliquer(preparateur, controle)

    modele = modeles.entrainer(
        x_train,
        apprentissage[config.CIBLE],
        graine=graine,
        type_modele="logistique",
    )
    pred = modeles.predire(modele, x_ctrl)
    score = mesures.calculer(controle[config.CIBLE], pred)

    preparateur_final = preparation.ajuster(propre)
    x_final = preparation.appliquer(preparateur_final, propre)
    modele_final = modeles.entrainer(
        x_final,
        propre[config.CIBLE],
        graine=graine,
        type_modele="logistique",
    )

    config.SORTIES.mkdir(parents=True, exist_ok=True)
    modeles.enregistrer(
        modele_final,
        preparateur_final,
        config.SORTIES / "modele.pkl",
    )
    chemin_test = donnees.trouver_chemin_test()
    rapport.ecrire_soumission(modele_final, preparateur_final, chemin_test)
    print("score de controle : %.4f" % score)
    print("soumission : sorties/soumission.csv")
    return score


def inventaire():
    table = donnees.charger(config.CHEMIN_TRAIN)
    table = donnees.controler(table)
    print(donnees.inventaire(table).to_string(index=False))
    print("\ndimensions : %d lignes, %d colonnes" % table.shape)
    print("cible :")
    print(table[config.CIBLE].value_counts(normalize=True).sort_index().to_string())


def preparer(graine=config.GRAINE):
    table = donnees.controler(donnees.charger(config.CHEMIN_TRAIN))
    apprentissage, _ = decoupage.separer(table, graine=graine)
    preparateur = preparation.ajuster(apprentissage)
    tableau = preparation.appliquer(preparateur, apprentissage)
    config.SORTIES.mkdir(parents=True, exist_ok=True)
    if hasattr(tableau, "tocsc"):
        pandas_table = pd.DataFrame.sparse.from_spmatrix(tableau)
    else:
        pandas_table = pd.DataFrame(tableau)
    pandas_table.to_parquet(config.SORTIES / "table_preparee.parquet", index=False)
    print("table preparee : sorties/table_preparee.parquet")
    return preparateur


def entrainer(graine=config.GRAINE):
    table = donnees.controler(donnees.charger(config.CHEMIN_TRAIN))
    apprentissage, controle = decoupage.separer(table, graine=graine)
    preparateur = preparation.ajuster(apprentissage)
    x_train = preparation.appliquer(preparateur, apprentissage)
    x_ctrl = preparation.appliquer(preparateur, controle)
    modele = modeles.entrainer(
        x_train,
        apprentissage[config.CIBLE],
        graine=graine,
    )
    score = mesures.calculer(controle[config.CIBLE], modeles.predire(modele, x_ctrl))
    config.SORTIES.mkdir(parents=True, exist_ok=True)
    modeles.enregistrer(modele, preparateur, config.SORTIES / "modele.pkl")
    print("score de controle : %.4f" % score)
    return score


def predire():
    chemin_modele = config.SORTIES / "modele.pkl"
    if not chemin_modele.is_file():
        raise FileNotFoundError("modele absent : lancez python main.py --etape entrainer")
    charge = modeles.charger(chemin_modele)
    rapport.ecrire_soumission(
        charge["modele"],
        charge["preparateur"],
        donnees.trouver_chemin_test(),
    )
    print("soumission : sorties/soumission.csv")


def essai(nom, graine=config.GRAINE):
    from src.essais import lancer_essai

    score = lancer_essai(nom, graine=graine)
    print("essai %s : score %.4f" % (nom, score))


def main():
    p = argparse.ArgumentParser(description="Pipeline Home Credit du Groupe 6")
    p.add_argument(
        "--etape",
        default="tout",
        choices=["tout", "inventaire", "preparer", "entrainer", "predire", "essai"],
    )
    p.add_argument("--graine", type=int, default=config.GRAINE)
    p.add_argument("--nom", help="Nom d'un essai declare dans src/essais.py")
    arguments = p.parse_args()

    if arguments.etape == "tout":
        pipeline(arguments.graine)
        rapport.ecrire_essais_csv(config.SORTIES / "essais.csv")
        return

    if arguments.etape in ("tout", "inventaire"):
        inventaire()
    if arguments.etape == "preparer":
        preparer(arguments.graine)
    if arguments.etape == "entrainer":
        entrainer(arguments.graine)
    if arguments.etape == "predire":
        predire()
    if arguments.etape == "essai":
        if not arguments.nom:
            p.error("--nom est requis avec --etape essai")
        essai(arguments.nom, arguments.graine)


if __name__ == "__main__":
    main()
