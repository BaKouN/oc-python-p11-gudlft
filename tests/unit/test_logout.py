def test_logout_redirects_to_the_home_page(client):
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
