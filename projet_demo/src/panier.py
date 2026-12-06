"""Calcul du panier de la boutique de démo.

Ce fichier contient un bug volontaire : c'est lui que l'agent doit trouver.
"""


def sous_total(articles):
    return sum(a["prix"] * a["quantite"] for a in articles)


def appliquer_remise(montant, remise_pct):
    return round(montant * (1 - remise_pct / 100), 2)


def total(articles, remise_pct=0):
    montant = sous_total(articles)
    if remise_pct:
        montant = appliquer_remise(montant, remise_pct)
    # Bug : la remise est appliquée une seconde fois
    return appliquer_remise(montant, remise_pct)
