def book(client, club, competition, places):
    return client.post(
        "/purchasePlaces",
        data={"club": club["name"], "competition": competition["name"], "places": str(places)},
    )
