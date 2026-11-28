from tests.helpers import book


def test_secretary_logs_in_books_places_and_the_board_shows_the_new_balance(client, make_club, make_competition):
    club = make_club(name="Iron Temple", email="admin@irontemple.com", points=10)
    competition = make_competition(name="Future Open", places=25)

    login = client.post("/showSummary", data={"email": club["email"]})
    booking_page = client.get(f"/book/{competition['name']}/{club['name']}")
    purchase = book(client, club, competition, places=4)
    board = client.get("/points")
    logout = client.get("/logout")

    assert login.status_code == 200
    assert booking_page.status_code == 200
    assert b"Great-booking complete!" in purchase.data
    assert b"<td>Iron Temple</td><td>6</td>" in board.data
    assert logout.status_code == 302


def test_club_cannot_exceed_12_places_across_several_bookings(client, make_club, make_competition):
    club = make_club(points=13)
    competition = make_competition(places=25)
    book(client, club, competition, places=10)

    response = book(client, club, competition, places=3)

    assert response.status_code == 400
    assert b"more than 12 places" in response.data
    assert int(competition["numberOfPlaces"]) == 15
    assert int(club["points"]) == 3


def test_points_board_shows_the_balance_after_a_booking(client, make_club, make_competition):
    club = make_club(name="Iron Temple", points=4)
    competition = make_competition(places=25)
    book(client, club, competition, places=3)

    response = client.get("/points")

    assert b"<td>Iron Temple</td><td>1</td>" in response.data
