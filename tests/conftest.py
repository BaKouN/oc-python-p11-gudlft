import pytest

import server
from server import app


@pytest.fixture(autouse=True)
def empty_data(monkeypatch):
    """Chaque test part de listes vides et déclare lui-même ses clubs et ses compétitions."""
    monkeypatch.setattr(server, "clubs", [])
    monkeypatch.setattr(server, "competitions", [])


@pytest.fixture
def make_club():
    """Fabrique : ajoute un club à l'application et le renvoie."""

    def _make_club(name="Iron Temple", email="admin@irontemple.com", points=10):
        # Comme dans clubs.json, les points sont stockés en texte
        club = {"name": name, "email": email, "points": str(points)}
        server.clubs.append(club)
        return club

    return _make_club


@pytest.fixture
def make_competition():
    """Fabrique : ajoute une compétition à l'application et la renvoie."""

    def _make_competition(name="Future Open", date="2030-06-01 10:00:00", places=25):
        # Comme dans competitions.json, les places sont stockées en texte
        competition = {"name": name, "date": date, "numberOfPlaces": str(places)}
        server.competitions.append(competition)
        return competition

    return _make_competition


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client
