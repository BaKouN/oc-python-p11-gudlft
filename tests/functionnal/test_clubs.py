from requests import post
from re import findall

def test_clubs_should_not_book_more_than_available():
    response = post("http://127.0.0.1:5000/purchasePlaces", {
        "club": "Simply Lift",
        "competition": "Spring Festival",
        "places": "30"
    })
    results = findall(r"Number of Places: (\d+)", response.text)
    print(int(results[0]))