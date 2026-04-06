from flask import Flask, render_template, request
from itertools import permutations
import math

app = Flask(__name__)

# Tourist data
cities = {
    "hyderabad": [
        {"name": "Charminar", "desc": "Historic monument.", "img": "/static/images/charminar.jpg"},
        {"name": "Golconda Fort", "desc": "Famous fort.", "img": "/static/images/golconda.jpg"},
        {"name": "Ramoji Film City", "desc": "Film studio complex.", "img": "/static/images/ramoji.jpg"}
    ],
    "delhi": [
        {"name": "India Gate", "desc": "War memorial.", "img": "/static/images/india_gate.jpg"},
        {"name": "Red Fort", "desc": "Historic Mughal fort.", "img": "/static/images/red_fort.jpg"}
    ],
    "agra": [
        {"name": "Taj Mahal", "desc": "One of the Seven Wonders of the World.", "img": "/static/images/taj_mahal.jpg"},
        {"name": "Agra Fort", "desc": "Historic fort.", "img": "/static/images/agra_fort.jpg"}
    ],
    "paris": [
        {"name": "Eiffel Tower", "desc": "Iconic landmark.", "img": "/static/images/eiffel.jpg"},
        {"name": "Louvre Museum", "desc": "World’s largest art museum.", "img": "/static/images/louvre.jpg"},
        {"name": "Notre Dame Cathedral", "desc": "Historic cathedral.", "img": "/static/images/notre_dame.jpg"}
    ]
}

# Real coordinates
coords = {
    "charminar": (17.3616, 78.4747),
    "golconda": (17.3833, 78.4011),
    "zoo": (17.3507, 78.4515),
    "tankbund": (17.4239, 78.4738),
    "birla mandir": (17.4062, 78.4691)
}

# Haversine formula (real-world distance)
def distance(a, b):
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    h = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    r = 6371  # Earth radius in km

    return 2 * r * math.asin(math.sqrt(h))


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/plan")
def plan():
    return render_template("plan.html")


@app.route('/calculate', methods=['POST'])
def calculate():
    input_places = request.form.getlist('city')

    if len(input_places) < 2:
        return "Please enter at least 2 places."

    # Filter valid places
    valid = [p.lower() for p in input_places if p.lower() in coords]

    if len(valid) < 2:
        return "Invalid place names."

    shortest_route = None
    min_distance = float('inf')

    # TSP using permutations
    for perm in permutations(valid):
        total = 0

        # Forward path
        for i in range(len(perm) - 1):
            total += distance(coords[perm[i]], coords[perm[i + 1]])

        # Return to start (ROUND TRIP)
        total += distance(coords[perm[-1]], coords[perm[0]])

        if total < min_distance:
            min_distance = total
            shortest_route = perm

        # Travel time estimation (average 40 km/h)
        travel_time = min_distance / 40   # hours

        hours = int(travel_time)
        minutes = int((travel_time - hours) * 60)

    # Route string with return
    route_string = " → ".join(shortest_route) + " → " + shortest_route[0]

    # Google Maps round trip link
    maps_url = "https://www.google.com/maps/dir/" + "/".join(shortest_route + (shortest_route[0],))

    # Budget calculation
    travel_cost = min_distance * 15   # ₹15/km
    visit_cost = len(shortest_route) * 200
    total_budget = travel_cost + visit_cost

    return render_template(
        "result.html",
        route=route_string,
        maps_url=maps_url,
        distance=round(min_distance, 2),
        budget=round(total_budget, 2),
        time=f"{hours} hr {minutes} min"
    )


@app.route("/explore")
def explore():
    return render_template("explore.html", cities=cities)


@app.route("/city_places")
def city_places():
    city = request.args.get("city")

    if city and city.lower() in cities:
        return render_template(
            "city_places.html",
            city=city,
            places=cities[city.lower()]
        )
    else:
        return "City not found."


if __name__ == "__main__":
    app.run(debug=True)