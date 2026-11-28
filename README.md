# gudlift-registration

1. Why


    This is a proof of concept (POC) project to show a light-weight version of our competition booking platform. The aim is the keep things as light as possible, and use feedback from the users to iterate.

2. Getting Started

    This project uses the following technologies:

    * Python v3.x+

    * [Flask](https://flask.palletsprojects.com/en/1.1.x/)

        Whereas Django does a lot of things for us out of the box, Flask allows us to add only what we need. 
     

    * [Virtual environment](https://virtualenv.pypa.io/en/stable/installation.html)

        This ensures you'll be able to install the correct packages without interfering with Python on your machine.

        Before you begin, please ensure you have this installed globally. 


3. Installation

    - After cloning, change into the directory and type <code>virtualenv .</code>. This will then set up a a virtual python environment within that directory.

    - Next, type <code>source bin/activate</code>. You should see that your command prompt has changed to the name of the folder. This means that you can install packages in here without affecting affecting files outside. To deactivate, type <code>deactivate</code>

    - Rather than hunting around for the packages you need, you can install in one step. Type <code>pip install -r requirements.txt</code>. This will install all the packages listed in the respective file. If you install a package, make sure others know by updating the requirements.txt file. An easy way to do this is <code>pip freeze > requirements.txt</code>

    - Flask requires that you set an environmental variable to the python file. However you do that, you'll want to set the file to be <code>server.py</code>. Check [here](https://flask.palletsprojects.com/en/1.1.x/quickstart/#a-minimal-application) for more details

    - You should now be ready to test the application. In the directory, type either <code>flask run</code> or <code>python -m flask run</code>. The app should respond with an address you should be able to go to using your browser.

4. Current Setup

    The app is powered by [JSON files](https://www.tutorialspoint.com/json/json_quick_guide.htm). This is to get around having a DB until we actually need one. The main ones are:
     
    * competitions.json - list of competitions
    * clubs.json - list of clubs with relevant information. You can look here to see what email addresses the app will accept for login.

5. Testing

    Tests are written with [pytest](https://docs.pytest.org/) and live in the <code>tests</code> folder. Each test builds its own clubs and competitions, so the suite never changes the JSON files.

    - <code>tests/unit</code>: one route or one function at a time.

    - <code>tests/integration</code>: several requests chained, the way a club secretary uses the app.

    - <code>tests/performance</code>: the Locust scenario (see Performance below).

    - Run the whole suite with <code>python -m pytest</code>, or one folder with <code>python -m pytest tests/unit</code>.

    - The same command measures coverage of <code>server.py</code> with [pytest-cov](https://pytest-cov.readthedocs.io/): a summary is printed in the terminal, and a browsable report is written to <code>htmlcov/index.html</code>.

6. Performance

    Performance is measured with [Locust](https://locust.io/): six club secretaries use the app at the same time. The scenario is in <code>tests/performance/locustfile.py</code>.

    - Start the app in a first terminal: <code>python -m flask --app server run --port 5001</code>. Port 5001 is used because macOS reserves port 5000.

    - Run the test in a second terminal:

        <code>mkdir -p locust_reports && python -m locust -f tests/performance/locustfile.py --headless -u 6 -r 6 -t 30s --host http://127.0.0.1:5001 --html locust_reports/report.html</code>

    - The command fails if a request errors, if a page takes more than 5 seconds to load, or if a booking takes more than 2 seconds. The full report is written to <code>locust_reports/report.html</code>.

    - Restart the app before each run: bookings are kept in memory, so points and places are used up by the previous run.

7. Conventions

    - <code>main</code> is the source of truth: it only receives work whose tests all pass.

    - One branch per bug, feature or improvement, named <code>bug/descriptive-name</code>, <code>feature/descriptive-name</code> or <code>improvement/descriptive-name</code>.

    - <code>qa</code> is created from <code>main</code> for code review and is never merged back into it.

