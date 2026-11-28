import server


def book(client, club, places, competition="Future Open"):
    return client.post(
        "/purchasePlaces",
        data={"competition": competition, "club": club, "places": str(places)},
    )

def places_left(competition_name):
    found = next(c for c in server.competitions if c["name"] == competition_name)
    return int(found["numberOfPlaces"])

def test_club_can_book_within_its_points(client):
    response = book(client, "Iron Temple", 3)

    assert response.status_code == 200
    assert b"Great-booking complete!" in response.data
    assert places_left("Future Open") == 22


def test_club_cannot_book_more_places_than_its_points(client):
    response = book(client, "Iron Temple", 5)  # 4 points seulement

    assert response.status_code == 400
    assert b"Not enough points" in response.data
    assert places_left("Future Open") == 25  # rien n'a bougé


def test_club_cannot_book_more_places_than_available(client):
    # 10 places demandees pour 5 places seulement dans la compétition
    response = book(client, "Simply Lift", 10, competition="MiniRock Open")  

    assert response.status_code == 400
    assert b"Not enough places available" in response.data
    assert places_left("MiniRock Open") == 5  # rien n'a bougé
