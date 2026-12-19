"""Registre des essais reproductibles."""

import csv
from datetime import date

import pandas as pd

import config
from src import decoupage, donnees, mesures, modeles, preparation


ESSAIS = {}


def essai(nom):
    def enregistrer(fonction):
        ESSAIS[nom] = fonction
        return fonction

    return enregistrer


@essai("retirer_ext_source_3")
def _retirer_ext_source_3(contexte):
    contexte["colonnes_a_retirer"] = ["EXT_SOURCE_3"]
    return contexte


@essai("profondeur_4")
def _profondeur_4(contexte):
    contexte["type_modele"] = "arbre"
    contexte["parametres"] = {"max_depth": 4}
    return contexte


@essai("deuxieme_parametre")
def _deuxieme_parametre(contexte):
    contexte["type_modele"] = "arbre"
    contexte["parametres"] = {"max_depth": 8}
    return contexte


def lancer_essai(nom, graine=config.GRAINE):
    if nom not in ESSAIS:
        raise ValueError("Essai inconnu : %s" % nom)

    table = donnees.controler(donnees.charger(config.CHEMIN_TRAIN))
    apprentissage, controle = decoupage.separer(table, graine=graine)
    contexte = {
        "table": table,
        "type_modele": "logistique",
        "parametres": {},
        "colonnes_a_retirer": [],
        "attendu": "aucun effet attendu",
    }
    contexte = ESSAIS[nom](contexte)

    for colonne in contexte["colonnes_a_retirer"]:
        apprentissage = apprentissage.drop(columns=[colonne], errors="ignore")
        controle = controle.drop(columns=[colonne], errors="ignore")

    preparateur = preparation.ajuster(apprentissage)
    x_train = preparation.appliquer(preparateur, apprentissage)
    x_ctrl = preparation.appliquer(preparateur, controle)
    modele = modeles.entrainer(
        x_train,
        apprentissage[config.CIBLE],
        graine=graine,
        type_modele=contexte["type_modele"],
        **contexte["parametres"],
    )
    obtenu = mesures.calculer(
        controle[config.CIBLE],
        modeles.predire(modele, x_ctrl),
    )

    apprentissage_reference, controle_reference = decoupage.separer(table, graine=graine)
    prepareur_reference = preparation.ajuster(apprentissage_reference)
    x_reference = preparation.appliquer(prepareur_reference, apprentissage_reference)
    x_reference_ctrl = preparation.appliquer(prepareur_reference, controle_reference)
    modele_reference = modeles.entrainer(
        x_reference,
        apprentissage_reference[config.CIBLE],
        graine=graine,
    )
    reference = mesures.calculer(
        controle_reference[config.CIBLE],
        modeles.predire(modele_reference, x_reference_ctrl),
    )

    barre = max(0.005, mesures.barre_bruit([reference]))
    delta = obtenu - reference
    verdict = "reel" if abs(delta) > barre else "dans le bruit"
    ligne = {
        "date": date.today().isoformat(),
        "etape": "4.1" if contexte["colonnes_a_retirer"] else "4.3",
        "nom": nom,
        "attendu": contexte["attendu"],
        "reference": "%.6f" % reference,
        "obtenu": "%.6f" % obtenu,
        "delta": "%.6f" % delta,
        "barre": "%.6f" % barre,
        "verdict": verdict,
        "auteur": "groupe-6",
    }

    config.SORTIES.mkdir(parents=True, exist_ok=True)
    chemin = config.SORTIES / "essais.csv"
    colonnes = list(ligne)
    if chemin.exists():
        ancien = pd.read_csv(chemin)
        nouveau = pd.concat([ancien, pd.DataFrame([ligne])], ignore_index=True)
    else:
        nouveau = pd.DataFrame([ligne], columns=colonnes)
    nouveau.to_csv(chemin, index=False)
    return obtenu
