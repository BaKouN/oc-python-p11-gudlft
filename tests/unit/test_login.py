import html


def test_known_email_shows_summary(client, make_club):
    make_club(email="john@simplylift.co")

    response = client.post("/showSummary", data={"email": "john@simplylift.co"})

    assert response.status_code == 200
    assert b"Welcome, john@simplylift.co" in response.data


def test_unknown_email_shows_error_instead_of_crashing(client, make_club):
    make_club(email="john@simplylift.co")

    response = client.post("/showSummary", data={"email": "inconnu@test.fr"})

    assert response.status_code == 401
    # Jinja échappe l'apostrophe en &#39; : on compare le texte décodé
    assert "Sorry, that email wasn't found." in html.unescape(response.get_data(as_text=True))
