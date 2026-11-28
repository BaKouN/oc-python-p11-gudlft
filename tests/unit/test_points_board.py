def test_points_board_lists_every_club_with_its_points(client, make_club):
    make_club(name="Simply Lift", points=13)
    make_club(name="Iron Temple", points=4)

    response = client.get("/points")  # aucune connexion avant : le tableau est public

    assert response.status_code == 200
    assert b"<td>Simply Lift</td><td>13</td>" in response.data
    assert b"<td>Iron Temple</td><td>4</td>" in response.data


def test_home_page_links_to_the_points_board(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'href="/points"' in response.data
