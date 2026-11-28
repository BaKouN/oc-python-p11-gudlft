import copy

import pytest

import server
from server import app

# Données de test maîtrisées : indépendantes des JSON, compétition dans le futur
CLUBS = [
    {"name": "Simply Lift", "email": "john@simplylift.co", "points": "13"},
    {"name": "Iron Temple", "email": "admin@irontemple.com", "points": "4"},
]

COMPETITIONS = [
    {"name": "Future Open", "date": "2030-06-01 10:00:00", "numberOfPlaces": "25"},
    {"name": "MiniRock Open", "date": "2030-06-01 10:00:00", "numberOfPlaces": "5"},
]


@pytest.fixture(autouse=True)
def test_data(monkeypatch):
    """Chaque test repart d'une copie neuve : une réservation ne fuit pas dans le test suivant."""
    monkeypatch.setattr(server, "clubs", copy.deepcopy(CLUBS))
    monkeypatch.setattr(server, "competitions", copy.deepcopy(COMPETITIONS))


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
