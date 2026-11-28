import pytest

import server


@pytest.mark.parametrize("value, expected", [("1", 1), ("12", 12)])
def test_parse_places_returns_a_positive_integer(value, expected):
    assert server.parsePlaces(value) == expected


@pytest.mark.parametrize("value", ["", "abc", "1.5", "0", "-5"])
def test_parse_places_returns_none_for_anything_else(value):
    assert server.parsePlaces(value) is None


def test_find_by_name_returns_the_matching_item():
    items = [{"name": "Simply Lift"}, {"name": "Iron Temple"}]

    assert server.findByName(items, "Iron Temple") == {"name": "Iron Temple"}


def test_find_by_name_returns_none_when_nothing_matches():
    items = [{"name": "Simply Lift"}]

    assert server.findByName(items, "Ghost Club") is None


def test_is_past_is_true_for_a_competition_already_held():
    assert server.isPast({"date": "2020-03-27 10:00:00"}) is True


def test_is_past_is_false_for_an_upcoming_competition():
    assert server.isPast({"date": "2030-06-01 10:00:00"}) is False


def test_load_clubs_reads_clubs_from_the_json_file():
    clubs = server.loadClubs()

    assert clubs
    assert {"name", "email", "points"} <= set(clubs[0])


def test_load_competitions_reads_competitions_from_the_json_file():
    competitions = server.loadCompetitions()

    assert competitions
    assert {"name", "date", "numberOfPlaces"} <= set(competitions[0])
