"""Test de performance : six secrétaires de club utilisent l'application en même temps.

L'application doit tourner (voir le README), puis :

    python -m locust -f tests/performance/locustfile.py --headless -u 6 -r 6 -t 30s \
        --host http://127.0.0.1:5001 --html locust_reports/report.html
"""
import json
import logging
import random
from datetime import datetime
from pathlib import Path

from locust import HttpUser, between, events, task

# Locust parle à l'application par HTTP, de l'extérieur : il ne peut pas créer de données dedans.
# Il lit donc les mêmes fichiers que l'application charge à son démarrage.
ROOT = Path(__file__).resolve().parents[2]
CLUBS = json.loads((ROOT / "clubs.json").read_text())["clubs"]
COMPETITIONS = json.loads((ROOT / "competitions.json").read_text())["competitions"]

# Première compétition à venir : les compétitions passées ne sont pas réservables
COMPETITION = next(
    c["name"] for c in COMPETITIONS if datetime.strptime(c["date"], "%Y-%m-%d %H:%M:%S") > datetime.now()
)

# Seuils du cahier des charges, en millisecondes
MAX_LOAD_TIME_MS = 5000  # afficher une page
MAX_UPDATE_TIME_MS = 2000  # enregistrer une réservation


class Secretary(HttpUser):
    """Un secrétaire se connecte, consulte les points, ouvre le formulaire et réserve."""

    wait_time = between(1, 2)

    def on_start(self):
        self.club = random.choice(CLUBS)
        self.client.post("/showSummary", data={"email": self.club["email"]})

    @task(3)
    def view_points_board(self):
        self.client.get("/points")

    @task(2)
    def open_booking_page(self):
        self.client.get(f"/book/{COMPETITION}/{self.club['name']}", name="/book/[competition]/[club]")

    @task(1)
    def book_one_place(self):
        data = {"club": self.club["name"], "competition": COMPETITION, "places": "1"}
        with self.client.post("/purchasePlaces", data=data, catch_response=True) as response:
            # Un refus métier (plus de points, limite de 12 places) est une réponse attendue, pas une panne
            if response.status_code in (200, 400):
                response.success()

    def on_stop(self):
        self.client.get("/logout")


@events.quitting.add_listener
def check_thresholds(environment, **kwargs):
    """La commande échoue si une requête est en erreur ou si un seuil est dépassé."""
    stats = environment.stats
    booking = stats.get("/purchasePlaces", "POST")
    if stats.total.fail_ratio > 0:
        logging.error("Échec : des requêtes sont en erreur")
        environment.process_exit_code = 1
    elif stats.total.max_response_time > MAX_LOAD_TIME_MS:
        logging.error("Échec : une page a mis plus de %d ms à s'afficher", MAX_LOAD_TIME_MS)
        environment.process_exit_code = 1
    elif booking.max_response_time > MAX_UPDATE_TIME_MS:
        logging.error("Échec : une réservation a mis plus de %d ms", MAX_UPDATE_TIME_MS)
        environment.process_exit_code = 1
    else:
        environment.process_exit_code = 0
