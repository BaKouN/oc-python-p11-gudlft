import json
from datetime import datetime
from flask import Flask,render_template,request,redirect,flash,url_for


def loadClubs():
    with open('clubs.json') as c:
         listOfClubs = json.load(c)['clubs']
         return listOfClubs


def loadCompetitions():
    with open('competitions.json') as comps:
         listOfCompetitions = json.load(comps)['competitions']
         return listOfCompetitions


app = Flask(__name__)
app.secret_key = 'something_special'

MAX_PLACES_PER_CLUB = 12

competitions = loadCompetitions()
clubs = loadClubs()


def isPast(competition):
    return datetime.strptime(competition['date'], '%Y-%m-%d %H:%M:%S') < datetime.now()


def findByName(items, name):
    return next((item for item in items if item['name'] == name), None)


def parsePlaces(value):
    """Nombre de places demandé, ou None si la saisie n'est pas un entier strictement positif."""
    try:
        places = int(value)
    except ValueError:
        return None
    return places if places > 0 else None


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/showSummary',methods=['POST'])
def showSummary():
    club = next((c for c in clubs if c['email'] == request.form['email']), None)
    if club is None:
        flash("Sorry, that email wasn't found.")
        return render_template('index.html'), 401
    return render_template('welcome.html',club=club,competitions=competitions)


@app.route('/book/<competition>/<club>')
def book(competition,club):
    foundClub = findByName(clubs, club)
    foundCompetition = findByName(competitions, competition)
    if foundClub is None or foundCompetition is None:
        flash("Something went wrong-please try again")
        return render_template('index.html'), 404
    if isPast(foundCompetition):
        flash("You cannot book places in a past competition")
        return render_template('welcome.html', club=foundClub, competitions=competitions), 400
    return render_template('booking.html',club=foundClub,competition=foundCompetition)


@app.route('/purchasePlaces',methods=['POST'])
def purchasePlaces():
    competition = findByName(competitions, request.form['competition'])
    club = findByName(clubs, request.form['club'])
    if club is None or competition is None:
        flash("Something went wrong-please try again")
        return render_template('index.html'), 404
    placesRequired = parsePlaces(request.form['places'])
    if placesRequired is None:
        flash("Please enter a valid number of places")
        return render_template('welcome.html', club=club, competitions=competitions), 400
    alreadyBooked = competition.setdefault('bookings', {}).get(club['name'], 0)
    if isPast(competition):
        flash("You cannot book places in a past competition")
        return render_template('welcome.html', club=club, competitions=competitions), 400
    elif placesRequired > int(competition['numberOfPlaces']):
        flash("Not enough places available for this competition")
        return render_template('welcome.html', club=club, competitions=competitions), 400
    elif int(club['points']) < placesRequired :
        flash("Not enough points to register that many spots for this competition")
        return render_template('welcome.html', club=club, competitions=competitions), 400
    elif alreadyBooked + placesRequired > MAX_PLACES_PER_CLUB:
        flash(f"You cannot book more than {MAX_PLACES_PER_CLUB} places per competition")
        return render_template('welcome.html', club=club, competitions=competitions), 400
    else:
        competition['numberOfPlaces'] = int(competition['numberOfPlaces']) - placesRequired
        club['points'] = int(club['points']) - placesRequired
        competition['bookings'][club['name']] = alreadyBooked + placesRequired
        flash('Great-booking complete!')
        return render_template('welcome.html', club=club, competitions=competitions)


@app.route('/points')
def pointsBoard():
    return render_template('points.html', clubs=clubs)


@app.route('/logout')
def logout():
    return redirect(url_for('index'))