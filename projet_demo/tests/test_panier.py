from src.panier import appliquer_remise, sous_total, total

ARTICLES = [
    {"nom": "Mug", "prix": 12.0, "quantite": 2},
    {"nom": "Sweat", "prix": 45.0, "quantite": 1},
]


def test_sous_total():
    assert sous_total(ARTICLES) == 69.0


def test_remise():
    assert appliquer_remise(100, 10) == 90.0


def test_total_sans_remise():
    assert total(ARTICLES) == 69.0


def test_total_avec_remise():
    assert total(ARTICLES, remise_pct=10) == 62.1
