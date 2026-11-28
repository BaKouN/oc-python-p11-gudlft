import server


def book(client, club, places, competition="Future Open"):
    return client.post(
        "/purchasePlaces",
        data={"competition": competition, "club": club, "places": str(places)},
    )

def find_by_name(items, name):
    return next(item for item in items if item["name"] == name)


def places_left(competition_name):
    return int(find_by_name(server.competitions, competition_name)["numberOfPlaces"])


def points_left(club_name):
    return int(find_by_name(server.clubs, club_name)["points"])


def test_club_can_book_within_its_points(client):
    response = book(client, "Iron Temple", 3)

    assert response.status_code == 200
    assert b"Great-booking complete!" in response.data
    assert places_left("Future Open") == 22


def test_booking_deducts_points_from_club(client):
    response = book(client, "Iron Temple", 3)  # 4 points au départ

    assert points_left("Iron Temple") == 1
    assert b"Points available: 1" in response.data  # le solde affiché est à jour


def test_club_cannot_book_more_places_than_its_points(client):
    response = book(client, "Iron Temple", 5)  # 4 points seulement

    assert response.status_code == 400
    assert b"Not enough points" in response.data
    assert places_left("Future Open") == 25  # rien n'a bougé
    assert points_left("Iron Temple") == 4  # réservation refusée : aucun point débité


def test_club_cannot_book_more_places_than_available(client):
    # 10 places demandees pour 5 places seulement dans la compétition
    response = book(client, "Simply Lift", 10, competition="MiniRock Open")  

    assert response.status_code == 400
    assert b"Not enough places available" in response.data
    assert places_left("MiniRock Open") == 5  # rien n'a bougé


def test_club_can_book_exactly_12_places(client):
    response = book(client, "Simply Lift", 12)  # 13 points, 25 places : la limite est atteinte, pas dépassée

    assert response.status_code == 200
    assert places_left("Future Open") == 13


def test_club_cannot_book_more_than_12_places_at_once(client):
    response = book(client, "Simply Lift", 13)  # assez de points et de places, mais plus de 12

    assert response.status_code == 400
    assert b"more than 12 places" in response.data
    assert places_left("Future Open") == 25  # rien n'a bougé
    assert points_left("Simply Lift") == 13


def test_club_cannot_exceed_12_places_across_several_bookings(client):
    book(client, "Simply Lift", 10)
    response = book(client, "Simply Lift", 3)  # 10 + 3 = 13 places sur la même compétition

    assert response.status_code == 400
    assert b"more than 12 places" in response.data
    assert places_left("Future Open") == 15  # seule la première réservation compte
    assert points_left("Simply Lift") == 3
