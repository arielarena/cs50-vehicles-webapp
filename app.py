from flask import Flask, redirect, render_template, request, session
from flask_session import Session
from cs50 import SQL
import os
from shutil import rmtree, copy
from werkzeug.security import check_password_hash, generate_password_hash

# pycountry used for getting and saving the user's country and region
import pycountry
# datetime used for getting and saving in the database the date of a support message and a vehicle transaction
from datetime import datetime
# random used for getting a random name to the image files of cars
from random import choices
# string used in combination with random for selecting random ascii_letters and digits
import string

# Extra functions
from project_functions import usd, login_required, check_card

# Configure app
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure sqlite3 database
cur = SQL("sqlite:///database.db")

# Create country_index to be used inside the page and not set to empty when reloading
country_index = []
# Create countries with list of all countries and their codes for its regions
countries = []
# Iterate over each country
for x in pycountry.countries:
    # Get country as key and its code as value, and store it in the list "countries"
    ctry_and_code = {x.name.upper(): x.alpha_2.upper()}
    countries.append(ctry_and_code)

# Most of the car brands from all over the world
brands = ["ABARTH", "ACURA", "ALFA ROMEO", "ALPINE", "ALUMI CRAFT", "AMC", "AMG", "APOLLO", "ARIEL", "ASTON MARTIN", "AUDI", "AUSTIN HEALEY", "AUTO UNION", "BAC", "BENTLEY", "BMW", "BUGATTI", "BUICK", "CADILLAC", "CAN-AM", "CATERHAM", "CHEVROLET", "CHRYSLER", "CITROËN", "DACIA", "DAEWOO", "DAIHATSU", "DATSUN", "DEBERTI", "DELOREAN", "DODGE", "DONKERVOORT", "DS", "FERRARI", "FIAT", "FISKER", "FORD", "GMC", "HENNESSEY", "HOLDEN", "HONDA", "HUMMER", "HYUNDAI", "INFINITI", "IVECO", "JAGUAR", "JEEP", "KIA", "KOENIGSEGG", "KTM", "LADA", "LAMBORGHINI", "LANCIA", "LAND ROVER", "LANDWIND", "LEXUS", "LOTUS", "MASERATI", "MAYBACH", "MAZDA", "MCLAREN", "MERCEDES-BENZ", "MEYERS", "MG", "MINI", "MITSUBISHI", "MORGAN", "MORRIS", "MOSLER", "NAPIER", "NISSAN", "OPEL", "PAGANI", "PENHALL", "PEUGEOT", "PLYMOUTH", "POLARIS", "PONTIAC", "PORSCHE", "RADICAL", "RAESR", "RAM", "RELIANT", "RENAULT", "RIMAC", "RJ ANDERSON", "ROLLS-ROYCE", "ROVER", "SAAB", "SALEEN", "SEAT", "SHELBY", "SIERRA CARS", "SKODA", "SMART", "SSANGYONG", "SUBARU", "SUZUKI", "TESLA", "TOYOTA", "TVR", "ULTIMA", "VAUXHALL", "VOLKSWAGEN", "VOLVO", "VUHL", "WILLYS", "ZENVO"]
# len(brands) = 108

# The followng lists and dicts are used in the /sell route to store values without resetting
s_render = ["sell_brand.html", "sell_name.html", "sell_color.html", "sell_transmission.html", "sell_year_mileage.html", "sell_img.html", "sell_price.html", "sell_confirmation.html"]
s_cursor = {"cursor": 0}
s_brand = {"brand": ""}
s_name = {"name": ""}
s_color = {"color": ""}
s_transmission = {"transmission": ""}
s_year = {"year": 0}
s_mileage = {"mileage": 0}
s_imgs_dir = []
len_s_imgs = {"length": 0}
final_imgs = []
image_file = {"image_file": ""}
s_price = {"price": 0}
s_commission = {"commission": 0}

# Dicts used when a user searches for a car, in the /results route
search_input = {"q": ""}
preferences = {}


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/", methods=["GET", "POST"])
def index():
    """Home page"""
    s_cursor["cursor"] = 0
    # The following "try" checks if there is images in the temp dir after uploading on the sell route. If so, then remove it
    try:
        if os.path.isdir(f"./static/temp/{session['user_id']}/car_images"):
            rmtree(f"./static/temp/{session['user_id']}")
    except:
        pass
    # GET may be accessed via url or after submitting the form
    if request.method == "GET":
        # Check if user is logged in
        try:
            if session["user_id"]:
                # Get user's country in database
                country = cur.execute("SELECT country FROM users WHERE id = ?;", session["user_id"])
                # Check if there is one
                if country[0]["country"] not in country_index:
                    # (The following lines avoid bugs regarding chosen country before logging in and the country from the database)
                    # Check if there was a country previously chosen
                    if country_index:
                        # If there is and it is not the same as the one in the database, then delete it and change it for the one in the database
                        if country[0]["country"] != country_index[0]:
                            country_index.clear()
                            country_index.append(country[0]["country"])
                    # Else save country from the database in country_index
                    else:
                        country_index.append(country[0]["country"])
                # Check if there is one country chosen and there is a country in database
                if len(country_index) == 1 and country[0]["country"] != None:
                    cur.execute("UPDATE users SET country = ? WHERE id = ?;", country_index[0].capitalize(), session["user_id"])
                # If, at the end of this process, there is no country, then render country.html
                else:
                    # Remove None from country_index
                    if None in country_index:
                        country_index.remove(None)
                    return render_template("country.html", countries=countries, len_countries=len(countries))           
        except:
            pass
        # Check if the user has selected a country
        if len(country_index) == 1:
            # Create sql_message for displaying vehicles in index.html
            sql_message = "SELECT * FROM vehicles WHERE (country = ? AND buyer_id IS NULL)"
            # Check if the user is logged in to avoid showing his/her vehicles for sale
            try:
                # Check if the user is logged in
                if session["user_id"]:
                    sql_message += ' AND seller_id != "' + str(session["user_id"]) + '"'
            except:
                pass
            # Try if user is logged in for preferences
            try:
                # Get preferences of user
                # Prepare region
                region = ""
                # Get region from database
                region = cur.execute("SELECT region FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if region[0]["region"] == "None":
                    # If the user does not have a preference, then empty variable
                    region = ""
                # Prepare brand
                pref_brand = ""
                # Get brand from database
                pref_brand = cur.execute("SELECT pref_brand FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_brand[0]["pref_brand"] == "None":
                    # If the user does not have a preference, then empty variable
                    pref_brand = ""
                # Prepare transmission
                pref_transmission = ""
                # Get transmission from database
                pref_transmission = cur.execute("SELECT pref_transmission FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_transmission[0]["pref_transmission"] == "None":
                    # If the user does not have a preference, then empty variable
                    pref_transmission = ""
                # Prepare minimum year
                pref_year_min = ""
                # Get minimum year from database
                pref_year_min = cur.execute("SELECT pref_year_min FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_year_min[0]["pref_year_min"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_year_min = ""
                # Prepare maximum year
                pref_year_max = ""
                # Get maximum year from database
                pref_year_max = cur.execute("SELECT pref_year_max FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_year_max[0]["pref_year_max"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_year_max = ""
                # Prepare minimum mileage
                pref_mileage_min = ""
                # Get minimum mileage from database
                pref_mileage_min = cur.execute("SELECT pref_mileage_min FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_mileage_min[0]["pref_mileage_min"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_mileage_min = ""
                # Prepare maximum mileage
                pref_mileage_max = ""
                # Get maximum mileage from database
                pref_mileage_max = cur.execute("SELECT pref_mileage_max FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_mileage_max[0]["pref_mileage_max"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_mileage_max = ""
                # Prepare minimum price
                pref_price_min = ""
                # Get minimum price from database
                pref_price_min = cur.execute("SELECT pref_price_min FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_price_min[0]["pref_price_min"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_price_min = ""
                # Prepare maximum price
                pref_price_max = ""
                # Get maximum price from database
                pref_price_max = cur.execute("SELECT pref_price_max FROM users WHERE id = ?;", session["user_id"])
                # Check its existance
                if pref_price_max[0]["pref_price_max"] == None:
                    # If the user does not have a preference, then empty variable
                    pref_price_max = ""

                # Check for preferences and make SQL strings
                # If region is not ""
                if region:
                    # Get the value and capitalize as it is stored that way in database
                    region = region[0]["region"].capitalize()
                    # Add region to sql_message
                    sql_message += ' AND region = "'+ region + '"'
                # If pref_brand is not ""
                if pref_brand:
                    # Get the value and capitalize as it is stored that way in database
                    pref_brand = pref_brand[0]["pref_brand"].capitalize()
                    # Add brand to sql_message
                    sql_message += ' AND brand = "' + pref_brand + '"'
                # If pref_transmission is not ""
                if pref_transmission:
                    # Get the value and capitalize as it is stored that way in database
                    pref_transmission = pref_transmission[0]["pref_transmission"].capitalize()
                    # Add transmission to sql_message
                    sql_message += ' AND transmission = "' + pref_transmission + '"'
                # If pref_year_min is not ""
                if pref_year_min:
                    # Get the value
                    pref_year_min = pref_year_min[0]["pref_year_min"]
                    # Add minimum year to sql_message
                    sql_message += ' AND year >= {}'.format(pref_year_min)
                # If pref_year_max is not ""
                if pref_year_max:
                    # Get the value
                    pref_year_max = pref_year_max[0]["pref_year_max"]
                    # Add maximum year to sql_message
                    sql_message += ' AND year <= {}'.format(pref_year_max)
                # If pref_mileage_min is not ""
                if pref_mileage_min:
                    # Get the value
                    pref_mileage_min = pref_mileage_min[0]["pref_mileage_min"]
                    # Add minimum mileage to sql_message
                    sql_message += ' AND mileage >= {}'.format(pref_mileage_min)
                # If pref_mileage_max is not ""
                if pref_mileage_max:
                    # Get the value
                    pref_mileage_max = pref_mileage_max[0]["pref_mileage_max"]
                    # Add maximum mileage to sql_message
                    sql_message += ' AND mileage <= {}'.format(pref_mileage_max)
                # If pref_price_min is not ""
                if pref_price_min:
                    # Get the value
                    pref_price_min = pref_price_min[0]["pref_price_min"]
                    # Add minimum price to sql_message
                    sql_message += ' AND price >= {}'.format(pref_price_min)
                # If pref_price_max is not ""
                if pref_price_max:
                    # Get the value
                    pref_price_max = pref_price_max[0]["pref_price_max"]
                    # Add maximum price to sql_message
                    sql_message += ' AND price <= {}'.format(pref_price_max)
            except KeyError:
                pass             
            # Get vehicles from database and return index
            # Caution! As this page is not used in real life as for now, there is no limit to how many vehicles are selected
            vehicles = cur.execute(sql_message + ';', country_index[0].capitalize())
            return render_template("index.html", vehicles=vehicles) 
        # If the user does not have a country selected, then return template to choose country
        return render_template("country.html", countries=countries, len_countries=len(countries))  
    # POST is accessed when submitting the country form or when searching with the search bar 
    else:
        # Check if input is from submitting country
        if "user_country_btn" in request.form:
            # Get country
            country = request.form.get("user_country")
            # Check if the user selected a country
            if country == None or country == "None": 
                return redirect("/")
            # If the user is logged in and did NOT have a country, then set the country to the one chosen
            try:
                if session["user_id"]:
                    cur.execute("UPDATE users SET country = ? WHERE id = ?;", country.capitalize(), session["user_id"])            
            except KeyError:
                pass
            # If the user is not logged in, then add country to country_index for future use
            country_index.append(country.capitalize())
            return redirect("/")
        # Check if input is from using the search bar
        elif "q" in request.form:
            # Store the input from the search bar
            search_input["q"] = request.form.get("q")
            return redirect("/results?q=" + search_input["q"])


@app.route("/results", methods=["GET", "POST"])
def results():
    """Results after using the search bar"""
    # GET may be accessed after searching, via url or after changing preferences from results
    if request.method == "GET":
        # Get the args
        search_input["q"] = request.args.get("q")
        # Confirm that there is a query
        if not search_input["q"]:
            return redirect("/")
        # Create results_search, which is a list that will contain all of the vehicles selected from sql
        results_search = []
        # Create the base of the sql message
        sql_message = "SELECT * FROM vehicles WHERE (name LIKE ? OR brand LIKE ? OR year = ? OR region LIKE ?) AND country = ? AND buyer_id IS NULL"
        # Check if the user is logged in to avoid showing his/her vehicles for sale
        try:
            if session["user_id"]:
                sql_message += ' AND seller_id != "' + str(session["user_id"]) + '"'
        except:
            pass
        # The following "try" creates keys for each of the preferences of the result page and assigns it if anything is changed by the user
        try:
            if preferences["results_mileage_min"]:
                results_mileage_min = preferences["results_mileage_min"]
                sql_message += " AND mileage >= {}".format(int(results_mileage_min))
            if preferences["results_mileage_max"]:
                results_mileage_max = preferences["results_mileage_max"]
                sql_message += " AND mileage <= {}".format(int(results_mileage_max))
            if preferences["results_price_min"]:
                results_price_min = preferences["results_price_min"]
                sql_message += " AND price >= {}".format(int(results_price_min))
            if preferences["results_price_max"]:
                results_price_max = preferences["results_price_max"]
                sql_message += " AND price <= {}".format(int(results_price_max))
            if preferences["results_transmission"] != "None":
                results_transmission = preferences["results_transmission"]
                sql_message += " AND transmission = '" + results_transmission + "'"
        except KeyError:
            pass
        try:          
            # Get the words from the query and look them up including the possible preferences
            for word in search_input["q"].split():
                results_search.append(cur.execute(sql_message + ";", "%" + word + "%", "%" + word + "%", "%" + word + "%", "%" + word + "%", country_index[0].capitalize()))
        except IndexError:
            # If the user does not have a country, redirect to index
            return redirect("/")
        # Render template with the results (using results_search[0] because it is a list inside a list) and the preferences
        return render_template("results.html", results_search=results_search[0], preferences=preferences)
    # POST is accessed when changing preferences
    else:
        # Get each of the preferences
        preferences["results_mileage_min"] = request.form.get("results_mileage_min")
        preferences["results_mileage_max"] = request.form.get("results_mileage_max")
        preferences["results_price_min"] = request.form.get("results_price_min")
        preferences["results_price_max"] = request.form.get("results_price_max")
        preferences["results_transmission"] = request.form.get("results_transmission")
        # Redirect to the same route to update results with preferences
        return redirect("/results?q=" + search_input["q"])


# THE /search ROUTE IS ONLY USED FOR THE RESULTS OF THE SEARCH BAR
@app.route("/search")
def search():
    """Show relevant results when typing in the search bar"""
    # Get the input (done everytime the user inputs something by javascript)
    q = request.args.get("q")
    # Create list to pass results
    results = []
    # Get the words from the query and look them up WITHOUT including preferences
    for word in q.split():
        sql_message = "SELECT id, region, brand, name, year, mileage, price FROM vehicles WHERE (name LIKE ? OR brand LIKE ? OR year = ? OR region LIKE ?) AND country = ? AND buyer_id IS NULL"
        try:
            # Check if the user is logged in to avoid showing his/her vehicles for sale
            if session["user_id"]:
                sql_message += ' AND seller_id != "' + str(session["user_id"]) + '"'
        except:
            pass
        # Get results
        results.append(cur.execute(sql_message + " LIMIT 5;", "%" + word + "%", "%" + word + "%", "%" + word + "%", "%" + word + "%", country_index[0].capitalize()))  
    # search.html is an html file just with these results
    return render_template("search.html", results=results[0])


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    # Prepare error message
    error_message = ""
    # POST is accessed when submitting the form to register
    if request.method == "POST":
        # Get username
        name = request.form.get("username")
        # If the name field is empty, then re-render the page with an error message
        if not name:
            error_message = "Insert a username."
            return render_template("register.html", error_message=error_message)
        # Check if the username already exists
        check = cur.execute("SELECT username FROM users WHERE username = ?;", name)
        # If the try does not have an IndexError, it means that it exists, thus returning with error message
        try:
            check = check[0].get("username")
            error_message = "Username already exists."
            return render_template("register.html", error_message=error_message)
        except IndexError:
            pass
        # Get password
        pwd = request.form.get("password")
        # Check if password is the correct length
        if len(pwd) < 8:
            error_message = "Password must be at least 8 characters long."
            return render_template("register.html", error_message=error_message)
        # Check if password includes a "." or "_"
        if "." not in pwd and "_" not in pwd:
            error_message = 'Password must contain at least one "." or "_".'
            return render_template("register.html", error_message=error_message)
        # Get password confirmation
        confirm = request.form.get("confirmation")
        # If the password field or password-confirmation field are empty, then re-render the page with an error message
        if not pwd or not confirm:
            error_message = "Missing password."
            return render_template("register.html", error_message=error_message)
        # Check if the password and the confirmation match
        elif pwd != confirm:
            error_message = "The password and its confirmation do not match."
            return render_template("register.html", error_message=error_message)
        # Register user
        cur.execute("INSERT INTO users (username, hash) VALUES(?, ?);", name, generate_password_hash(pwd))
        new_session = cur.execute("SELECT id FROM users WHERE username = ?;", name)
        session["user_id"] = new_session[0]["id"]
        return redirect("/")
    # GET may be accessed via url or after clicking link to register
    else:
        return render_template("register.html", error_message=error_message)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""
    # Forget any user_id
    session.clear()
    # Prepare error message
    error_message = ""
    # POST is accessed when submitting the form to log in
    if request.method == "POST":
        # If the name field is empty, then re-render the page with an error message
        if not request.form.get("username"):
            error_message = "Insert a username."
            return render_template("login.html", error_message=error_message)
        # If the password field is empty, then re-render the page with an error message
        elif not request.form.get("password"):
            error_message = "Insert a password."
            return render_template("login.html", error_message=error_message)
        # Query database for username
        rows = cur.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))
        # Check if username exists and password is correct
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], request.form.get("password")):
            error_message = "Incorrect username and/or password."
            return render_template("login.html", error_message=error_message)
        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]
        return redirect("/")
    # GET may be accessed via url or after clicking a link
    else:
        return render_template("login.html", error_message=error_message)


@app.route("/logout")
def logout():
    """Log user out"""
    # Forget any user_id
    session.clear()
    return redirect("/")


@app.route("/account", methods=["GET", "POST"])
@login_required
def account():
    """User's account"""
    # GET accessed via url, after clicking a link or after editting settings or preferences
    if request.method == "GET": 
        # Store this data to be shown in the page
        row = cur.execute("SELECT username, country, region, phone_num, pref_brand, pref_transmission, pref_year_min, pref_year_max, pref_mileage_min, pref_mileage_max, pref_price_min, pref_price_max, card FROM users WHERE id = ?", session["user_id"])  
        user_info = row[0]      
        return render_template("account.html", user_info=user_info, countries=countries, len_countries=len(countries))
    # POST accessed via four different ways
    else:
        # 1: Clicking the "Save settings" button
        if "save_settings" in request.form:
            # Create error strings for possible future errors is used to know which inputs caused an error
            error_region = ""
            error_phone_number = ""
            error_card = ""
            # Get country
            user_country = request.form.get("country")
            # Check if there is an input for the country (done with every other input)
            if user_country != "None" and user_country != None:
                # Update country of the user
                cur.execute("UPDATE users SET country = ? WHERE id = ?;", user_country.capitalize(), session["user_id"])
            else:
                cur.execute("UPDATE users SET country = NULL WHERE id = ?", session["user_id"]) 

            region = request.form.get("region")
            cur.execute("UPDATE users SET region = ? WHERE id = ?;", region.upper(), session["user_id"])

            phone_number_i = request.form.get("phone_number")
            if phone_number_i:
                # If this was a real page, the phone number would need some type of confirmation,
                # but because this is a "simulator" page, with no intended real use as for now, a random phone number may be used
            
                # Create an output number, which is a string but just with the numbers
                phone_number_o = ""
                for digit in phone_number_i:
                    # Pass the numbers from the input to the output only if they are integers
                    try:
                        digit = int(digit)
                        digit = str(digit)
                        phone_number_o += digit
                    except:
                        pass
                # If, after filtering, there is no numbers in the output, then add error to the list
                if not phone_number_o:
                    error_phone_number = "Invalid number."
                else:
                    cur.execute("UPDATE users SET phone_num = ? WHERE id = ?;", phone_number_o, session["user_id"])
            else:
                cur.execute("UPDATE users SET phone_num = NULL WHERE id = ?;", session["user_id"])
            
            card = request.form.get("card")
            if card:
                # Check if every digit is a number
                try:
                    card = int(card)
                    card = str(card)
                except:
                    # If there is a digit which is not a number, then empty the card string
                    card = ""
                # If the card string is empty due to it having a non-numeric digit, then add error to the list
                if not card:
                    error_card = "Invalid card number."
                else:
                    # check_card is a function from project_functions.py which checks, according to Luhn's algorithm, if a card is valid or not.
                    # This function returns "amex", "mastercard", "visa", and "invalid".
                    # The only return value used in this app is "invalid", but it is possible to be more detailed if needed.
                    if check_card(card) == "invalid":
                        error_card = "Invalid card number."
                    else:
                        cur.execute("UPDATE users SET card = ? WHERE id = ?;", card, session["user_id"])
            else:
                cur.execute("UPDATE users SET card = NULL WHERE id = ?;", session["user_id"])
            # After checking and updating according to the inputs, it renders the page with the error messages and with the updated data
            row = cur.execute("SELECT username, country, region, phone_num, pref_brand, pref_transmission, pref_year_min, pref_year_max, pref_mileage_min, pref_mileage_max, pref_price_min, pref_price_max, card FROM users WHERE id = ?", session["user_id"])  
            user_info = row[0]
            return render_template("account.html", error_region=error_region, error_phone_number=error_phone_number, error_card=error_card, user_info=user_info, countries=countries, len_countries=len(countries))
        # 2: Clicking the "Save preferences" button
        elif "save_preferences" in request.form:
            # Again, another list created for storing the errors that may be encounter later
            error_brand = ""
            error_year_min = ""
            error_year_max = ""
            error_mileage_min = ""
            error_mileage_max = ""
            error_price_min = ""
            error_price_max = ""
            # Get brand preference
            pref_brand = request.form.get("pref_brand")
            if pref_brand:
                # Check if the brand introduced "exists" (if it is in the list created at the top of the file which contains 108 brands)
                if pref_brand.upper() not in brands:
                    error_brand = "Brand not found."
                else:
                    cur.execute("UPDATE users SET pref_brand = ? WHERE id = ?;", pref_brand.capitalize(), session["user_id"])
            # Check if user deleted his/her preference
            check_brand = cur.execute("SELECT pref_brand FROM users WHERE id = ?;", session["user_id"])
            if not pref_brand and check_brand[0]["pref_brand"] != "None":
                cur.execute("UPDATE users SET pref_brand = 'None' WHERE id = ?", session["user_id"])
            
            # Get and save transmission preference
            pref_transmission = request.form.get("pref_transmission")
            if pref_transmission:
                cur.execute("UPDATE users SET pref_transmission = ? WHERE id = ?;", pref_transmission, session["user_id"])
            
            # Get minimum year preference
            pref_year_min = request.form.get("pref_year_min")
            if pref_year_min:
                # Check that the input does not have any non-numeric digit (done with every following input)
                try:
                    pref_year_min = int(pref_year_min)
                except:
                    pref_year_min = ""
                # If it has non-numeric digits, then empty its value and add error to the list (done with every following input)
                if pref_year_min == "":
                    error_year_min = "Invalid year."
                else:
                    # Check if year is possible (2024 being the current year and 1886 the year in which first motorised "car" was registered)
                    if pref_year_min > 2024 or pref_year_min < 1886:
                        error_year_min = "Invalid year."
                    else:
                        cur.execute("UPDATE users SET pref_year_min = ? WHERE id = ?;", pref_year_min, session["user_id"])
            # Check if user deleted his/her preference
            check_year_min = cur.execute("SELECT pref_year_min FROM users WHERE id = ?;", session["user_id"])
            if not pref_year_min and len(check_year_min) == 1:
                cur.execute("UPDATE users SET pref_year_min = NULL WHERE id = ?", session["user_id"])

            # Get maximum year preference
            pref_year_max = request.form.get("pref_year_max")
            if pref_year_max:
                try:
                    pref_year_max = int(pref_year_max)
                except:
                    pref_year_max = ""
                if pref_year_max == "":
                    error_year_max = "Invalid year."
                else:
                    # Check if year is possible and if its higher or equal to the minimum year
                    if pref_year_max > 2024 or pref_year_max < 1886: 
                        try:
                            if pref_year_max < int(pref_year_min):
                                error_year_max = "Invalid year."
                        except ValueError:
                            error_year_max = "Invalid year."
                    else:
                        cur.execute("UPDATE users SET pref_year_max = ? WHERE id = ?;", pref_year_max, session["user_id"])
            # Check if user deleted his/her preference
            check_year_max = cur.execute("SELECT pref_year_max FROM users WHERE id = ?;", session["user_id"])
            if not pref_year_max and len(check_year_max) == 1:
                cur.execute("UPDATE users SET pref_year_max = NULL WHERE id = ?", session["user_id"])

            # Get minimum mileage preference
            pref_mileage_min = request.form.get("pref_mileage_min")
            if pref_mileage_min:
                try:
                    pref_mileage_min = int(pref_mileage_min)
                except:
                    pref_mileage_min = ""
                if pref_mileage_min == "":
                    error_mileage_min = "Invalid mileage."
                else:
                    # Check if mileage is possible
                    if pref_mileage_min < 0:
                        error_mileage_min = "Invalid mileage."
                    else:
                        cur.execute("UPDATE users SET pref_mileage_min = ? WHERE id = ?;", str(pref_mileage_min), session["user_id"])
            # Check if user deleted his/her preference
            check_mileage_min = cur.execute("SELECT pref_mileage_min FROM users WHERE id = ?;", session["user_id"])
            if not pref_mileage_min and len(check_mileage_min) == 1:
                cur.execute("UPDATE users SET pref_mileage_min = NULL WHERE id = ?", session["user_id"])

            # Get maximum mileage preference
            pref_mileage_max = request.form.get("pref_mileage_max")
            if pref_mileage_max:
                try:
                    pref_mileage_max = int(pref_mileage_max)
                except:
                    pref_mileage_max = ""
                if pref_mileage_max == "":
                    error_mileage_max = "Invalid mileage."
                else:
                    # Check if mileage is possible and is higher or equal to the minimum
                    if int(pref_mileage_max) < 0:
                        if pref_mileage_min:
                            if int(pref_mileage_max) < int(pref_mileage_min):
                                error_mileage_max = "Invalid mileage."
                        error_mileage_max = "Invalid mileage."
                    else:
                        cur.execute("UPDATE users SET pref_mileage_max = ? WHERE id = ?;", str(pref_mileage_max), session["user_id"])
            # Check if user deleted his/her preference
            check_mileage_max = cur.execute("SELECT pref_mileage_max FROM users WHERE id = ?;", session["user_id"])
            if not pref_mileage_max and len(check_mileage_max) == 1:
                cur.execute("UPDATE users SET pref_mileage_max = NULL WHERE id = ?", session["user_id"])

            # Get minimum price preference
            pref_price_min = request.form.get("pref_price_min")
            if pref_price_min:
                try:
                    pref_price_min = int(pref_price_min)
                except:
                    pref_price_min = ""
                if pref_price_min == "":
                    error_price_min = "Invalid price."
                else:
                    # Check if price is possible
                    if pref_price_min < 0:
                        error_price_min = "Invalid price."
                    else:
                        cur.execute("UPDATE users SET pref_price_min = ? WHERE id = ?;", str(pref_price_min), session["user_id"])
            # Check if user deleted his/her preference
            check_price_min = cur.execute("SELECT pref_price_min FROM users WHERE id = ?;", session["user_id"])
            if not pref_price_min and len(check_price_min) == 1:
                cur.execute("UPDATE users SET pref_price_min = NULL WHERE id = ?", session["user_id"])

            # Get maximum price preference
            pref_price_max = request.form.get("pref_price_max")
            if pref_price_max:
                try:
                    pref_price_max = int(pref_price_max)
                except:
                    pref_price_max = ""
                if pref_price_max == "":
                    error_price_max = "Invalid price."
                else:
                    # Check if price is possible and is higher or equal to the minimum
                    if int(pref_price_max) < 0:
                        if pref_price_min:
                            if int(pref_price_max) < int(pref_price_min):
                                error_price_max = "Invalid price."
                        error_price_max = "Invalid price."
                    else:
                        cur.execute("UPDATE users SET pref_price_max = ? WHERE id = ?;", str(pref_price_max), session["user_id"])
            # Check if user deleted his/her preference
            check_price_max = cur.execute("SELECT pref_price_max FROM users WHERE id = ?;", session["user_id"])
            if not pref_price_max and len(check_price_max) == 1:
                cur.execute("UPDATE users SET pref_price_max = NULL WHERE id = ?", session["user_id"])

            # Update user_info
            row = cur.execute("SELECT username, country, region, phone_num, pref_brand, pref_transmission, pref_year_min, pref_year_max, pref_mileage_min, pref_mileage_max, pref_price_min, pref_price_max, card FROM users WHERE id = ?", session["user_id"])  
            user_info = row[0]
            return render_template("account.html", error_brand=error_brand, error_year_min=error_year_min, error_year_max=error_year_max, error_mileage_min=error_mileage_min, error_mileage_max=error_mileage_max, error_price_min=error_price_min, error_price_max=error_price_max, user_info=user_info)
        # 3: Clicking the "Cancel" button from the settings section
        elif "cancel_settings" in request.form:
            return redirect("/account")
        # 4: Clicking the "Cancel" button from the preferences section
        elif "cancel_preferences" in request.form:
            return redirect("/account")


@app.route("/region")
@login_required
def region():
    """Show regions according to the country chosen"""
    # Get the input (done when the user changes the country by javascript)
    country = request.args.get("country")
    # Create list to pass results
    regions = []
    # Check for country
    if country != None and country != "None":
        # Get the country code for the country inserted
        country_code = ""
        for i in range(len(countries)):
            if country.upper() == "".join(countries[i].keys()).upper():
                country_code = countries[i][country.upper()]
        # Search and iterate over its regions
        for region in pycountry.subdivisions.get(country_code=country_code):
            # If the region is correct, then update the user's region
            regions.append(region.name)
    # Update user_info
    row = cur.execute("SELECT region FROM users WHERE id = ?", session["user_id"])  
    user_info = row[0]
    # region.html is an html file just with these results
    return render_template("region.html", regions=regions, user_info=user_info)


@app.route("/support", methods=["GET", "POST"])
def support():
    """Support"""
    # GET accessed via url or after clicking a link
    if request.method == "GET":
        return render_template("support.html")
    # POST is accessed when submitting the form
    else:
        # Get input data for database
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        email = request.form.get("support_email")
        message = request.form.get("support")
        # Save information from support
        cur.execute("INSERT INTO support (email, message, date) VALUES(?, ?, ?);", email, message, date)
        return redirect("/")
    

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell page"""
    user_country = ""
    # GET accessed each time the user submits information about the vehicle, via url or by a link
    if request.method == "GET": 
        # Get data from the user       
        user_country = cur.execute("SELECT country FROM users WHERE id = ?;", session["user_id"])
        user_region = cur.execute("SELECT region FROM users WHERE id = ?;", session["user_id"])
        phone_number = cur.execute("SELECT phone_num FROM users WHERE id = ?;", session["user_id"])
        # If some information is missing, redirect to /account in order for the user to change it
        if len(user_country) != 1 or len(user_region) != 1 or len(phone_number) != 1 or user_region[0]["region"] == 'None' :
            return redirect("/account") 
        # Collect information among the pages               
        sell_info = [s_brand["brand"], s_name["name"], s_color["color"], s_transmission["transmission"], s_year["year"], s_mileage["mileage"], s_imgs_dir, int(s_price["price"]), int(s_commission["commission"])]
        # Render the template from a list of templates that the cursor indicates, according to which step the user is
        # sell_info and len_s_imgs are used in sell_confirmation
        return render_template(s_render[s_cursor["cursor"]], sell_info=sell_info, len_s_imgs=len_s_imgs)
    # POST accessed each time the user submits information about the vehicle and after selling the vehicle
    else:
        # Step 1: user submits brand
        if "brand_continue" in request.form:
            # Get brand and check if it is in the list
            s_brand["brand"] = request.form.get("sell_brand")
            if s_brand["brand"].upper() not in brands:
                s_brand["brand"] = ""
                return redirect("/sell")
            # If it is, add 1 to cursor to change template
            s_cursor["cursor"] += 1
            # Store brand
            s_brand["brand"] = s_brand["brand"].title()
            return redirect("/sell")
        # Step 2: user submits name
        elif "name_continue" in request.form:
            # Get name
            s_name["name"] = request.form.get("sell_name")
            # Store name
            s_name["name"] = s_name["name"].capitalize()
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            return redirect("/sell")
        # Step 3: user submits color
        elif "color_continue" in request.form:
            # Get color
            s_color["color"] = request.form.get("sell_color")
            # Store color
            s_color["color"] = s_color["color"].capitalize()
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            return redirect("/sell")
        # Step 4: user submits transmission
        elif "transmission_continue" in request.form:
            # Get and store transmission
            s_transmission["transmission"] = request.form.get("sell_transmission")
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            return redirect("/sell")
        # Step 5: user submits year and mileage
        elif "year_mileage_continue" in request.form:
            # Get and store year
            s_year["year"] = request.form.get("sell_year")
            # Get and store mileage
            s_mileage["mileage"] = request.form.get("sell_mileage")
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            # Empty list for future images
            s_imgs_dir.clear()
            return redirect("/sell")
        # Step 6: user submits images
        elif "img_continue" in request.form:
            # Create empty list to store imgs submitted
            s_imgs = []
            # Get images
            s_imgs = request.files.getlist("sell_img")
            # Prepare dict to store location of img to display on "/"" and "/results"
            image_file["image_file"] = ""
            # Iterate over each image submitted
            for img in s_imgs:
                # Prepare for extensions
                extension = ""
                extension_found = False
                # Iterate over each letter of the filename
                for letter in img.filename:
                    # If letter == "." in order to spot the extension
                    if letter == ".":
                        extension_found = True
                    # If the extension is found, the next digits are saved in extensions
                    if extension_found:
                        extension += str(letter)
                # Get user_id for custom and random filename   
                user_id = session["user_id"] 
                # Get 8 random digits for filename 
                random = "".join(choices(string.ascii_letters + string.digits, k=8))  
                # Make img filename           
                img.filename = str(user_id) + "-" + str(random) + str(extension)
            # Select one of the imgs to save and display in "/" and "/results"
            image_file["image_file"] = s_imgs[0].filename
            try:
                # Get parent dir for temporary images
                parent = "./static/temp"
                # Get user_id for making a dir
                direc = f"{session['user_id']}"
                # Join parent with user_id
                path = os.path.join(parent, direc)
                # Make dir
                os.mkdir(path)
                # Add to dir car_images
                direc = f"{session['user_id']}/car_images"
                # Join parent with user_id and car_images
                path = os.path.join(parent, direc)
                # Make final dir for temporary images
                os.mkdir(path)
            except:
                pass
            # Iterate again over each image
            for imgs in s_imgs:
                # Save image in dir previously made, with custom/random filename
                imgs.save(f"./static/temp/{session['user_id']}/car_images/" + imgs.filename)
                # Remember dir and filename
                s_imgs_dir.append(f"./static/temp/{session['user_id']}/car_images/" + imgs.filename)
            # Get amount of imgs in order to iterate over them in html
            len_s_imgs["length"] = len(s_imgs)
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            return redirect("/sell")
        # Step 7: user submits price
        elif "price_continue" in request.form:
            # Get and store price
            s_price["price"] = request.form.get("sell_price")
            # Calculate commission (2%)
            s_commission["commission"] = int(s_price["price"]) * 0.02
            # Add 1 to cursor to change template
            s_cursor["cursor"] += 1
            return redirect("/sell")
        # Step 8 (last): user confirms sale
        elif "conf_continue" in request.form:
            # Get user's country
            country = cur.execute("SELECT country FROM users WHERE id = ?;", session["user_id"])
            # Get user's region
            region = cur.execute("SELECT region FROM users WHERE id = ?;", session["user_id"])
            # Get extra description
            extra_description = request.form.get("extra_description")
            # Prepare image_dir and path
            image_dir = ""
            path = ""
            try:
                # Select new parent as following
                parent = "./static/car_images_selling"
                # Get user_id for making a dir, later accessed via seller_id in database
                direc = f"{session['user_id']}"
                # Join new parent and user_id
                path = os.path.join(parent, direc)
                # Store image_dir in order to upload it to sql
                image_dir = path
                # Make dir
                os.mkdir(path)
            except:
                pass
            # Insert vehicle information into sql
            cur.execute("INSERT INTO vehicles (country, region, brand, name, transmission, color, year, mileage, price, extra_description, image_dir, seller_id, image_file) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);", country[0]["country"], region[0]["region"], s_brand["brand"], s_name["name"], s_transmission["transmission"], s_color["color"], s_year["year"], s_mileage["mileage"], s_price["price"], extra_description, image_dir, session["user_id"], image_file["image_file"])
            # Get the new vehicle id
            vehicle_id = cur.execute("SELECT id FROM vehicles WHERE country = ? AND region = ? AND brand = ? AND name = ? AND transmission = ? AND color = ? AND year = ? AND mileage = ? AND price = ? AND extra_description = ? AND seller_id = ?;", country[0]["country"], region[0]["region"], s_brand["brand"], s_name["name"], s_transmission["transmission"], s_color["color"], s_year["year"], s_mileage["mileage"], s_price["price"], extra_description, session["user_id"])
            vehicle_id = vehicle_id[0]["id"]
            try:
                # Select new parent including user_id
                parent = f"./static/car_images_selling/{session['user_id']}"
                # Get vehicle_id for making a dir
                direc = f"{vehicle_id}"
                # Join new parent and vehicle_id
                path = os.path.join(parent, direc)
                # Store image_dir in order to upload it to sql
                image_dir = path
                # Make dir
                os.mkdir(path)
            except:
                pass
            # Iterate over every file uploaded in the process and saved in temp
            for file in os.listdir(f"./static/temp/{session['user_id']}/car_images"):
                # Move original file from temp to the actual dir
                source = f"./static/temp/{session['user_id']}/car_images/" + file
                destination = f"./static/car_images_selling/{session['user_id']}/{vehicle_id}/" + file
                if os.path.isfile(source):
                    copy(source, destination)
            # Update sql value with new image_dir
            cur.execute("UPDATE vehicles SET image_dir = ? WHERE id = ?", image_dir, vehicle_id)
            s_cursor["cursor"] = 0
            return redirect("/") 
        
        elif "name_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "color_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "transmission_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "year_mileage_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "img_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "price_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")
        
        elif "conf_go_back" in request.form:
            # Subtract 1 to cursor to go back a template
            s_cursor["cursor"] -= 1
            return redirect("/sell")


@app.route("/about")
def about_us():
    """About us"""
    return render_template("about.html")


@app.route("/car", methods=["GET", "POST"])
def car():
    """Car information"""
    # GET accessed via url, by a link or after going back from /buy 
    if request.method == "GET":
        # Get id from url arg
        car_id = request.args.get("id")
        # Confirm that there is id
        if not car_id:
            return redirect("/")
        # Get information of that car
        car = cur.execute("SELECT * FROM vehicles WHERE id = ?;", car_id)
        # Create lists for images' filename
        imgs = []
        for img in os.listdir(car[0]["image_dir"]):
            # Add each image to the list
            imgs.append(img)
        return render_template("car.html", car=car[0], imgs=imgs, len_imgs=len(imgs), session=session)
    # POST accessed when using the search bar
    else:
        # Store the input from the search bar
        search_input["q"] = request.form.get("q")
        return redirect("/results?q=" + search_input["q"])
    

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Purchase a car"""
    # GET accessed via url or by a link from /car
    if request.method == "GET":
        # Get id from url arg
        car_id = request.args.get("id")
        # Confirm that there is id
        if not car_id:
            return redirect("/")
        # Get user's card
        card = cur.execute("SELECT card FROM users WHERE id = ?;", session["user_id"])
        # Confirm that there is card
        if not card[0]["card"]:
            return redirect("/account")
        # Get information of seller
        seller = cur.execute("SELECT username, country, region, phone_num FROM users WHERE id = (SELECT seller_id FROM vehicles WHERE id = ?);", car_id)
        # Get information of car
        car = cur.execute("SELECT * FROM vehicles WHERE id = ?;", car_id)
        return render_template("buy.html", card=card[0]["card"], seller_info=seller[0], car=car[0])
    # POST accessed when confirming or not the purchase
    else:
        # Check if the purchase is confirmed
        if "confirm" in request.form:
            # Get time of purchase
            date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            # Save purchase in database by setting the buyer_id and date_of_transaction
            cur.execute("UPDATE vehicles SET buyer_id = ?, date_of_transaction = ? WHERE id = ?;", session["user_id"], date, request.args.get("id"))
            return redirect("/")
        else:
            # Go back to the car information
            return redirect("/car?id=" + request.args.get("id"))
        

@app.route("/history")
@login_required
def history():
    """User's history"""
    # Get information of vehicles where the user is buyer or seller
    history = cur.execute("SELECT * FROM vehicles WHERE seller_id = ? OR buyer_id = ?;", session["user_id"], session["user_id"])
    # Iterate over each vehicle
    for transaction in history:
        # Check if the user is buyer
        if transaction["buyer_id"] == session["user_id"]:
            # Create key "action" and set value to "bought"
            transaction["action"] = "bought"
        # Check if the user is seller
        elif transaction["seller_id"] == session["user_id"]:
            # Check if the vehicle is sold
            if transaction["buyer_id"]:
                # Create key "action" and set value to "sold"
                transaction["action"] = "sold"
            # Check if the vehicle is for sale
            else:
                # Create key "action" and set value to "for sale"
                transaction["action"] = "for sale"
    return render_template("history.html", history=history)