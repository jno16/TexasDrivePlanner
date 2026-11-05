import csv

def load_data(project_folder):
    data_folder = project_folder / "data"
    cities_file = data_folder / "cities.csv"
    roads_file = data_folder / "roads.csv"

    city_names = {}
    qualifying_cities = []
    roads = []
    trips = []

    with open(cities_file, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for city in reader:
            city_id = city["city_id"]
            city_name = city["city_name"]
            population = int(city["population"])
            city_names[city_id] = city_name

            if population >= 5000:
                qualifying_cities.append({
                    "city_id": city_id,
                    "name": city_name,
                    "population": population
                })
    with open(roads_file, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for road in reader:
            roads.append({
                "start": road["start_city_id"],
                "end": road["end_city_id"],
                "distance": float(road["distance_miles"])
            })
    trips_file = data_folder / "trips.csv"
    with open(trips_file, mode='r', newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)

        for trip in reader:
            trips.append({
                "trip_id": trip["trip_id"],
                "origin": trip["origin_city"],
                "destination": trip["destination"],
                "priority": trip["priority"]
            })
    return city_names, qualifying_cities, roads, trips