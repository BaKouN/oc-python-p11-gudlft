def open_booking_page(client, club, competition):
    return client.get(f"/book/{competition['name']}/{club['name']}")


def test_booking_page_is_shown_for_a_future_competition(client, make_club, make_competition):
    club = make_club()
    competition = make_competition(name="Future Open", date="2030-06-01 10:00:00")

    response = open_booking_page(client, club, competition)

    assert response.status_code == 200
    assert b"Future Open" in response.data
    assert b"How many places?" in response.data


def test_booking_page_is_refused_for_a_past_competition(client, make_club, make_competition):
    club = make_club()
    competition = make_competition(date="2020-03-27 10:00:00")

    response = open_booking_page(client, club, competition)

    assert response.status_code == 400
    assert b"past competition" in response.data
    assert b"How many places?" not in response.data


def test_booking_page_for_an_unknown_club_is_not_found(client, make_competition):
    unknown_club = {"name": "Ghost Club"}
    competition = make_competition()

    response = open_booking_page(client, unknown_club, competition)

    assert response.status_code == 404


def test_booking_page_for_an_unknown_competition_is_not_found(client, make_club):
    club = make_club()
    unknown_competition = {"name": "Ghost Open"}

    response = open_booking_page(client, club, unknown_competition)

    assert response.status_code == 404
