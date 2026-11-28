import pytest

from tests.helpers import book


def test_club_can_book_within_its_points(client, make_club, make_competition):
    club = make_club(points=4)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=3)

    assert response.status_code == 200
    assert b"Great-booking complete!" in response.data
    assert int(competition["numberOfPlaces"]) == 22


def test_booking_deducts_points_from_club(client, make_club, make_competition):
    club = make_club(points=4)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=3)

    assert int(club["points"]) == 1
    assert b"Points available: 1" in response.data


def test_club_cannot_book_more_places_than_its_points(client, make_club, make_competition):
    club = make_club(points=4)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=5)

    assert response.status_code == 400
    assert b"Not enough points" in response.data
    assert int(competition["numberOfPlaces"]) == 25
    assert int(club["points"]) == 4


def test_club_cannot_book_more_places_than_available(client, make_club, make_competition):
    club = make_club(points=13)
    competition = make_competition(places=5)

    response = book(client, club, competition, places=10)

    assert response.status_code == 400
    assert b"Not enough places available" in response.data
    assert int(competition["numberOfPlaces"]) == 5
    assert int(club["points"]) == 13


def test_club_can_book_exactly_12_places(client, make_club, make_competition):
    club = make_club(points=13)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=12)

    assert response.status_code == 200
    assert int(competition["numberOfPlaces"]) == 13


def test_club_cannot_book_more_than_12_places_at_once(client, make_club, make_competition):
    club = make_club(points=13)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=13)

    assert response.status_code == 400
    assert b"more than 12 places" in response.data
    assert int(competition["numberOfPlaces"]) == 25
    assert int(club["points"]) == 13


def test_club_cannot_exceed_12_places_across_several_bookings(client, make_club, make_competition):
    club = make_club(points=13)
    competition = make_competition(places=25)
    book(client, club, competition, places=10)

    response = book(client, club, competition, places=3)

    assert response.status_code == 400
    assert b"more than 12 places" in response.data
    assert int(competition["numberOfPlaces"]) == 15
    assert int(club["points"]) == 3


def test_club_cannot_book_places_in_a_past_competition(client, make_club, make_competition):
    club = make_club(points=10)
    competition = make_competition(date="2020-03-27 10:00:00", places=25)

    response = book(client, club, competition, places=2)

    assert response.status_code == 400
    assert b"past competition" in response.data
    assert int(competition["numberOfPlaces"]) == 25
    assert int(club["points"]) == 10


@pytest.mark.parametrize("places", ["", "abc", "1.5", "0", "-5"])
def test_booking_is_refused_when_places_is_not_a_positive_number(client, make_club, make_competition, places):
    club = make_club(points=10)
    competition = make_competition(places=25)

    response = book(client, club, competition, places=places)

    assert response.status_code == 400
    assert b"valid number of places" in response.data
    assert int(competition["numberOfPlaces"]) == 25
    assert int(club["points"]) == 10


def test_booking_for_an_unknown_club_is_not_found(client, make_competition):
    unknown_club = {"name": "Ghost Club"}
    competition = make_competition(places=25)

    response = book(client, unknown_club, competition, places=2)

    assert response.status_code == 404
    assert int(competition["numberOfPlaces"]) == 25


def test_booking_for_an_unknown_competition_is_not_found(client, make_club):
    club = make_club(points=10)
    unknown_competition = {"name": "Ghost Open"}

    response = book(client, club, unknown_competition, places=2)

    assert response.status_code == 404
    assert int(club["points"]) == 10
