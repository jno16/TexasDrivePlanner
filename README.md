# Texas Drive Planner Documentation
Code assisted and written with the help of LLMs, including Claude and ChatGPT

### 1. Project Summary and Solution
Texas Drive Planner is a proof-of-concept route planner. For Texas cities of 5,000 or more people, it finds the least-distance driving route between any two cities, stores planned delivery trips, and assigns those trips to a fleet of 3 vehicles by priority.
The solution models Texas as a graph: each city is a node and each road between two cities is an edge weighted by its length in miles. A shortest-path algorithm searches this graph for the least-distance route. Three competing designs were built and compared in the Trade-off Study.
We chose Dijkstras method as our main method as we found it to be the most practical while also being efficient and fast.

### 2. High Level Architecture 
| Python File | Description |
| --- | ---|
| convert_cities.py | Reads the Census population file and writes data/cities.csv (1,224 Texas incorporated places)
| build_coords.py | Adds latitude and longitude from the Census Gazetteer and keeps cities of 5,000+ (390 cities) in data/city_coords.csv
| build_roads.py | Estimates the road network from city coordinates and writes data/roads.csv
| export_dataset.py | Builds the Excel dataset workbook, including its description and validation sheets
| data_loader.py | Reads the CSV files into Python lists and dictionaries
| routing_dijkstra.py | Route finding with Dijkstra's algorithm and a binary heap (Design A)
| routing_floyd.py | Route finding with Floyd-Warshall precomputed tables (Design B)
| routing_bellman.py | Route finding with Bellman-Ford, which repeats rounds over every road until no distance improves (Design C)
| comparing_approaches.py | Runs all three routing designs on the same routes, times them, and checks that they agree
| trips.py | Finds the route and distance for each planned trip
| vehicles.py | Assigns trips to the 3 vehicles by priority
| main.py | Runs the full process and prints the results
| test_planner.py | Automated tests for the three routing designs, the vehicle assignment, and the real data |

<img width="1344" height="932" alt="image" src="https://github.com/user-attachments/assets/e3119231-05bb-4dbd-9c90-1b4b89ad11c9" />  

Data flows left to right: three scripts build the data files, the planner loads them, finds routes, and assigns vehicles. export_dataset.py reads the same files to build the Excel dataset.


### 3. System Process Flow
1.  Prepare the data (run once). Build the city list, attach coordinates, estimate the roads, and export the dataset workbook.
2.  Load the data. data_loader.py reads cities, roads, and trips.
3.  Build the graph. graph.py turns the road list into an adjacency list: for every city, a list of neighboring cities and the miles to each.
4.  Plan each trip. The route-finding module returns the least-distance path and its total miles.
5.  Assign vehicles. Trips are handled from highest to lowest priority and given to vehicles.
6.  Report. main.py prints each route, its distance, and each vehicle's assigned trips and total miles.

### 4. Data Architecture
| Table | Key Columns | Rows
| --- | --- | --- |
| Cities | city_id, city_name, population, latitude, longitude | 390 
| Roads | road_id, start city, end city, distance_miles | see dataset workbook
| Trips | trip_id, origin city, destination city, priority | 12
| Vehicles | vehicle_id | 3

##### Relationships
 - Every road connections two cities, so a roads start and end are both city_id values from Cities. Roads work in both directions.
 - Every trip has an origin and a destination
 - Vehicles are linked to trips by the assignment step in vehicles.py. Each trip is given to one vehicle
##### Sources and selection rule
 - Populations: U.S. Census Bureau population estimates (file sub-est2025_48.csv, column POPESTIMATE2025).
 - Locations: U.S. Census Bureau 2026 Gazetteer Files, Places.
 - Selection rule: incorporated places with a 2025 estimated population of 5,000 or more, which gives 390 of 1,224 Texas places.
 - The full column dictionary and the method used to estimate roads are in the dataset workbook (TexasDrivePlanner_Dataset.xlsx).
##### In-memory data structure
 - Graph: very base level just a map of Stephenville when doing some test seeing what could be done.
 - Priority queue: a binary heap used inside Dijkstra's algorithm to always expand the closest unvisited city next.
 - Floyd-Warshall tables: two square tables (best distance and next stop) with one row and column per city.
 - Bellman-Ford distances: a dictionary holding the best known distance to every city, improved round by round.

### 5. User Instructions
Requirements: Python 3 (tested on 3.12). The openpyxl package is needed only to build the Excel dataset (py -m pip install openpyxl).  
Run the planner: open a terminal in the project folder and run py main.py.
Read the output:
- Delivery Trip Results lists each trip with its priority, route, and distance.
- Vehicle Assignments lists each vehicle's trips, the empty travel to each trip's origin, and the vehicle's total miles.
Other commands:
 - py compare_approaches.py runs and times the three routing designs on the same routes.
 - py -m unittest test_planner -v runs the automated tests.
 - py export_dataset.py rebuilds the Excel dataset (needs openpyxl).  
Plan your own trips: each trip is one row in data/trips.csv with four columns: trip_id, origin_city, destination, and priority (High, Medium, or Low). The origin and destination are city IDs, which you can look up by name in data/cities.csv or on the Cities sheet of the Excel dataset. Save the file and run py main.py again. Every trip is listed in the output under its trip ID, so any trip can be found by searching the output for its ID (for example T001).

### 6. Example use case: trip T001
Trip T001 is a High priority delivery from Dallas to Austin.
1.  The planner loads the graph of 390 cities.
2.  It searches for the least-distance path from Dallas to Austin.
3.  It returns the route Dallas, Waxahachie, Waco, Temple, Round Rock, Austin, for a total of 200.6 miles.
4.  Because T001 is High priority, it is assigned to a vehicle before the Medium and Low priority trips.  
Program output for this trip:
Trip: T001
Priority: High
Route: Dallas -> Waxahachie -> Waco -> Temple -> Round Rock -> Austin
Distance: 200.6 miles
Its entry under the vehicle it was assigned to:
 T001:  200.6 miles  (Priority: High)
 Travel to Origin:  0.0 miles
 Delivery Route:  200.6 miles

### 7. Testing
| Test | What it checks
| --- | --- |
| Multi-stop route beats direct road |Roads A-B 10, B-C 10, C-D 10, A-D 50: the route from A to D must be A, B, C, D with 30 miles (all three designs)
| Same start and end | A route from A to A is just A with 0 miles (all three designs)
| Unreachable city | A route to a city with no connecting roads returns no route (all three designs)
| Unknown city | A city that is not in the graph returns no route (all three designs)
| Roads work both directions | The route from D to A is D, C, B, A with 30 miles (all three designs)
| High priority first | With three trips of different priority, the High trip is assigned first and every trip is assigned exactly once
| Trip with no route | A trip with no route is skipped and the other trips are still assigned
| Every planned trip has a route | All 12 planned trips find a route on the real data
| All designs agree | Dijkstra, Floyd-Warshall, and Bellman-Ford return the same distance for every planned trip | 

The tests are in test_planner.py. Run them with py -m unittest test_planner -v; every line should end with ok.
Result: all 9 tests pass. The run ends with the lines Ran 9 tests and OK.

### 8. Trade-off study summary
Three designs were compared:
- Design A: adjacency list with Dijkstra's algorithm and a binary heap.
- Design B: adjacency tables with Floyd-Warshall (every pair of cities computed once).
- Design C: adjacency list with Bellman-Ford (checks every road again and again until no distance improves).
The designs trade setup time against time per route. compare_approaches.py runs each one on the 12 planned trips plus 200 random city pairs (fixed random seed 42) and checks that all three return the same distance.

| --- | Design A: Dijkstra + heap | Design B: Floyd-Warshall | Design C: Bellman-Ford
| --- | --- | --- | --- |
| One-time setup | None | Builds two 390 x 390 tables (304,200 entries) | None
| Cost per route | About (cities + roads) x log(cities) steps | Table lookup plus the length of the route | Up to cities x roads steps; stops early when nothing improves
| Extra memory | Small | Both tables | Small
| Best when | Few routes are needed or roads change | Many routes are needed on fixed roads | Roads can have negative weights (not the case here)
| Code complexity | Medium (needs a heap) | Medium (three nested loops) | Lowest
| Measured setup | Under 0.001 s | About 2 s | About 0.002 s 
| Measured time per route | About 0.4 ms | Under 0.01 ms | About 2 ms |

How the timings were measured: 212 routes per design (the 12 planned trips plus 200 random city pairs, random seed 42) on a cloud Linux computer running Python 3.12. Times on another computer will differ, but the order of the designs should not change. All three designs returned the same distance on every one of the 212 routes.
Recommendation: Design A (Dijkstra with a binary heap). It needs no setup, answers in well under a millisecond, and uses little memory. Bellman-Ford returns the same answers but was about five times slower per route. Floyd-Warshall is the fastest per route, but its two-second setup only pays off after several thousand routes, and this system finds dozens of routes per run. Dijkstra also keeps working when roads change, while Floyd-Warshall must rebuild both tables from scratch.
When another design would win: if the planner had to answer many thousands of route requests on a road network that never changes, Floyd-Warshall would be the better choice.

### 9. Known Limitations
- Road distances are estimated from city coordinates, not taken from real highway data, so routes can differ from GPS directions.
- Towns under 5,000 people are excluded, which can make some routes longer than a GPS route.
- Roads in sparse West Texas are the least accurate.

### 10. Appenxdix Program Code
#### 10.1 Planner files ( run by main.py ) 
data_loader.py
~~~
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
~~~
graph.py
~~~
def build_graph(roads):
    #starts with empty graph
    graph = {}
    #organize roads by start city
    for road in roads:
        start = road["start"]
        end = road["end"]
        distance = road["distance"]

        #creates a list for each start city if needed
        if start not in graph:
            graph[start] = []
        if end not in graph:
            graph[end] = []
        
        graph[start].append((end, distance))
        graph[end].append((start, distance))  # Assuming roads are bidirectional
    
    return graph
~~~
routing_dijkstra.py
~~~
import heapq


def shortest_path(graph, start, destination):
    """Dijkstra's algorithm. Returns (path, distance), or (None, inf) if unreachable."""
    if start == destination:
        return [start], 0

    # best known distance from start to each city
    distances = {start: 0}
    # remembers which city we came from, so we can rebuild the route later
    previous = {}
    priority_queue = [(0, start)]  # (distance so far, current city)

    while priority_queue:
        current_distance, current_city = heapq.heappop(priority_queue)

        # skip outdated entry
        if current_distance > distances.get(current_city, float("inf")):
            continue
        # stop when we reach the destination
        if current_city == destination:
            break

        for neighbor, road_distance in graph.get(current_city, []):
            new_distance = current_distance + road_distance

            # update if we found a shorter path
            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_distance
                previous[neighbor] = current_city
                heapq.heappush(priority_queue, (new_distance, neighbor))

    # ---- everything below runs AFTER the while loop has finished ----

    # if we never reached the destination, there is no route
    if destination not in distances:
        return None, float("inf")

    # rebuild the route by working backwards
    path = []
    current_city = destination
    while current_city != start:
        path.append(current_city)
        current_city = previous[current_city]
    path.append(start)
    path.reverse()

    return path, distances[destination]
~~~
routing_floyd.py
~~~
INFINITY = float("inf")

# The tables are expensive to build, so we build them once and remember them,
# along with the graph they were built for.
_saved = {"graph": None, "tables": None}


def build_tables(graph):
    """Floyd-Warshall: find the best distance between EVERY pair of cities, once."""
    cities = sorted(graph)
    index = {city: number for number, city in enumerate(cities)}
    size = len(cities)

    # distance[i][j] = best known miles from city i to city j
    # next_stop[i][j] = the first city to drive to when going from i to j
    distance = [[INFINITY] * size for _ in range(size)]
    next_stop = [[None] * size for _ in range(size)]

    for i in range(size):
        distance[i][i] = 0
        next_stop[i][i] = i

    # start with the direct roads
    for city, roads in graph.items():
        i = index[city]
        for neighbor, miles in roads:
            j = index[neighbor]
            if miles < distance[i][j]:
                distance[i][j] = miles
                next_stop[i][j] = j

    # try every city k as a "stop in the middle" for every pair (i, j)
    for k in range(size):
        row_k = distance[k]
        for i in range(size):
            i_to_k = distance[i][k]
            if i_to_k == INFINITY:
                continue
            row_i = distance[i]
            for j in range(size):
                through_k = i_to_k + row_k[j]
                if through_k < row_i[j]:
                    row_i[j] = through_k
                    next_stop[i][j] = next_stop[i][k]

    return cities, index, distance, next_stop


def shortest_path(graph, start, destination):
    """Same job as the Dijkstra version, but answers by looking up the tables."""
    if _saved["graph"] is not graph:
        _saved["tables"] = build_tables(graph)
        _saved["graph"] = graph
    cities, index, distance, next_stop = _saved["tables"]

    if start not in index or destination not in index:
        return None, INFINITY
    i, j = index[start], index[destination]
    if distance[i][j] == INFINITY:
        return None, INFINITY

    # follow the "next stop" signs from start to destination
    path = [start]
    while i != j:
        i = next_stop[i][j]
        path.append(cities[i])
    return path, distance[index[start]][j]
~~~
routing_bellman.py
~~~
INFINITY = float("inf")


def shortest_path(graph, start, destination):
    """Bellman-Ford: keep fixing every road's distance until nothing improves."""
    if start == destination:
        return [start], 0
    if start not in graph or destination not in graph:
        return None, INFINITY

    # best known distance to every city (nobody is known yet, except the start)
    distances = {city: INFINITY for city in graph}
    distances[start] = 0
    previous = {}

    # A best route has at most (cities - 1) roads, so (cities - 1) rounds is always enough.
    for _ in range(len(graph) - 1):
        improved = False

        # one round: look at EVERY road and see if it gives a better distance
        for city, roads in graph.items():
            distance_to_city = distances[city]
            if distance_to_city == INFINITY:
                continue
            for neighbor, miles in roads:
                if distance_to_city + miles < distances[neighbor]:
                    distances[neighbor] = distance_to_city + miles
                    previous[neighbor] = city
                    improved = True

        # a full round with no improvement means every distance is final
        if not improved:
            break

    if distances[destination] == INFINITY:
        return None, INFINITY

    # rebuild the route by working backwards
    path = []
    current_city = destination
    while current_city != start:
        path.append(current_city)
        current_city = previous[current_city]
    path.append(start)
    path.reverse()
    return path, distances[destination]
~~~
trips.py
~~~
from routing_dijkstra import shortest_path

def plan_trips(trips, graph, city_names):
    #store results
    results = []

    for trip in trips:
        trip_id = trip["trip_id"]
        origin = trip["origin"]
        destination = trip["destination"]
        priority = trip["priority"]

        #find the shortest path for each trip
        path, distance = shortest_path(graph, origin, destination)
        

        if path is None:
            route_text = "No route found."
            distance_text = "N/A"
        else:
            route_names = [city_names[city_id] for city_id in path]
            route_text = " -> ".join(route_names)
            distance_text = f"{distance} miles"

        #save delivery result
        results.append({
            "trip_id": trip_id,
            "priority": priority,
            "route": route_text,
            "distance": distance_text
        })
    return results
~~~
vehicles.py
~~~
from routing_dijkstra import shortest_path

def assign_vehicles(trips, graph, vehicles_count=3):
    #3 empty vehicles
    vehicles = []
    for number in range(1, vehicles_count + 1):
        vehicles.append({
            "vehicle_id": f"V{number:03}",
            "trips": [],
            "total_miles": 0.0,
            "current_city": None
        })
    #condier higher priority trips first
    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }
    order_trips = sorted(
        trips,
        key=lambda item: priority_order.get(item["priority"], 4)
    )
    #process delivery, highest priority first
    for trip in order_trips:
        origin = trip["origin"]
        destination = trip["destination"]
        
        path, distance = shortest_path(graph, origin, destination)

        #skip deliveries with no route
        if path is None:
            print(f"{trip['trip_id']} - No route found from {origin} to {destination}. Skipping delivery.")
            continue

        best_vehicle = None
        best_deadhead = 0.0
        lowest_proj_tot = float('inf')
        for vehicle in vehicles:
            current_city = vehicle["current_city"]

            if current_city is None:
                deadhead_miles = 0.0
            else:
                reposition_path, deadhead_miles = shortest_path(graph, current_city, origin)
                
                if reposition_path is None:
                    continue
                    
            proj_tot = vehicle["total_miles"] + deadhead_miles + distance

            if proj_tot < lowest_proj_tot:
                lowest_proj_tot = proj_tot
                best_vehicle = vehicle
                best_deadhead = deadhead_miles

        if best_vehicle is None:
            print(f"{trip['trip_id']} - No available vehicle can reach {origin}. Skipping delivery.")
            continue

        best_vehicle["trips"].append({
            "trip_id": trip["trip_id"],
            "priority": trip["priority"],
            "origin": origin,
            "destination": destination,
            "delivery_miles": distance,
            "deadhead_miles": best_deadhead
        })
        best_vehicle["total_miles"] += best_deadhead + distance
        best_vehicle["current_city"] = destination
    return vehicles
~~~
main.py
~~~
from data_loader import load_data
from pathlib import Path
from graph import build_graph
from routing_dijkstra import shortest_path
from trips import plan_trips
from vehicles import assign_vehicles

def main():
    project_folder = Path(__file__).parent

    #load project data
    city_names, qualifying_cities, roads, trips = load_data(project_folder)

    #build the road network
    graph = build_graph(roads)

    #plan all delivery trips
    trip_results = plan_trips(trips, graph, city_names)

    print("\nTexas Route Planner")
    print("Qualifying Cities:",len(qualifying_cities))
    print("Road Connections:",len(roads))
    print("Graph starting cities:",len(graph))
    
    print("\nRoad Connections (first 5 shown):")
    for road in roads[:5]:
        start_name = city_names[road["start"]]
        end_name = city_names[road["end"]]
        print(f"  {start_name} -> {end_name}"
                f" ({road['distance']} miles)")

    print("\nDelivery Trip Results:")
    for trip in trip_results:
        print(f"\nTrip: {trip['trip_id']}")
        print(f"Priority: {trip['priority']}")
        print(f"Route: {trip['route']}")
        print(f"Distance: {trip['distance']}")

    #assigns 3 vehicles to trips
    vehicles = assign_vehicles(trips, graph)
    print("\nVehicle Assignments:")

    for vehicle in vehicles:
        print(f"\nVehicles: {vehicle['vehicle_id']}")
        print(f"Assigned Trips; {len(vehicle['trips'])}")
        print(f"Total Miles: {vehicle['total_miles']:.1f}")

        for trip in vehicle["trips"]:
            print(
                f" {trip['trip_id']}: "
                f" {trip['delivery_miles']:.1f} miles "
                f" (Priority: {trip['priority']})"
            )
            print(
                f" Travel to Origin: "
                f" {trip['deadhead_miles']:.1f} miles"
            )
            print(
                f" Delivery Route: "
                f" {trip['delivery_miles']:.1f} miles"
            )
if __name__ == "__main__":
    main()
~~~
#### 10.2 Data preparation files (run once)
convert_cities.py
~~~
import csv 
from pathlib import Path 

def convert_cities():
    project_folder = Path(__file__).parent

    input_file = project_folder / "data" / "sub-est2025_48.csv"

    output_file = project_folder / "data" / "cities.csv"

    with open(input_file, "r", newline="", encoding="latin1") as file:
        reader = csv.DictReader(file)

        cities = []

        for row in reader:
            if row["SUMLEV"] != "162":
                continue
            population = int(row["POPESTIMATE2025"])

            city_name = row["NAME"]

            for ending in [" city", " town", " village", " borough"]:
                if city_name.endswith(ending):
                    city_name = city_name[:-len(ending)]
                    break
            #create city record
            cities.append({
                "city_id": "",
                "city_name": city_name,
                "population": population,
                "census_place_id": row["PLACE"]
            })
    #sorts cities alphebat
    cities.sort(key=lambda city: city["city_name"])

    #gives every city unique id number
    for number, city in enumerate(cities, start=1):
        city["city_id"] = f"C{number:04d}"
    
    #write cleaned info into cities.csv
    with open(output_file, "w", newline="", encoding = "utf-8") as file:
        fieldnames = [
            "city_id",
            "city_name",
            "population",
            "census_place_id"
        ]
        writer = csv.DictWriter(file, fieldnames = fieldnames)

        writer.writeheader()
        writer.writerows(cities)
    
    print(f"Successfully converted {len(cities)} Texas places")
    print(f"Saved the new file to: {output_file}")

if __name__ == "__main__":
    convert_cities()
~~~
build_coords.py
~~~
import csv
from pathlib import Path

project_folder = Path(__file__).parent
gaz_file = next((project_folder / "data" / "raw").glob("*Gaz_place_national.txt"))
cities_file = project_folder / "data" / "cities.csv"
output_file = project_folder / "data" / "city_coords.csv"

coords = {}
with open(gaz_file, newline="", encoding="latin1") as file:
    for row in csv.DictReader(file, delimiter="|"):
        if row["USPS"].strip() != "TX":
            continue
        coords[row["GEOID"].strip()] = (float(row["INTPTLAT"]), float(row["INTPTLONG"]))

rows = []
with open(cities_file, newline="", encoding="utf-8") as file:
    for city in csv.DictReader(file):
        population = int(city["population"])
        if population < 5000:
            continue
        geoid = "48" + city["census_place_id"]
        if geoid not in coords:
            print("No coordinates found for", city["city_name"])
            continue
        lat, lon = coords[geoid]
        rows.append({"city_id": city["city_id"], "city_name": city["city_name"],
                     "population": population, "latitude": lat, "longitude": lon})

with open(output_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=["city_id", "city_name", "population", "latitude", "longitude"])
    writer.writeheader()
    writer.writerows(rows)
print(f"Saved {len(rows)} cities with coordinates to {output_file}")
~~~ 
build_roads.py
~~~ 
import csv
from collections import deque
from math import radians, sin, cos, asin, sqrt, atan2, degrees
from pathlib import Path

NEIGHBORS = 4
HUB_POPULATION = 50000
HUB_NEIGHBORS = 5
ROAD_FACTOR = 1.1
EARTH_RADIUS_MILES = 3958.8

project_folder = Path(__file__).parent
coords_file = project_folder / "data" / "city_coords.csv"
roads_file = project_folder / "data" / "roads.csv"
links_file = project_folder / "data" / "highway_links.csv"


def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * asin(sqrt(h))


def load_cities():
    cities = []
    with open(coords_file, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            cities.append({"city_id": row["city_id"], "name": row["city_name"],
                           "population": int(row["population"]),
                           "lat": float(row["latitude"]), "lon": float(row["longitude"])})
    return cities


def link_closest(group, how_many, edges):
    for city in group:
        others = []
        for other in group:
            if other["city_id"] == city["city_id"]:
                continue
            miles = haversine(city["lat"], city["lon"], other["lat"], other["lon"])
            others.append((miles, other["city_id"]))
        others.sort()
        for miles, other_id in others[:how_many]:
            pair = tuple(sorted((city["city_id"], other_id)))
            edges[pair] = round(miles * ROAD_FACTOR, 1)


def link_by_direction(cities, edges):
    for city in cities:
        closest = {}
        for other in cities:
            if other["city_id"] == city["city_id"]:
                continue
            north_south = other["lat"] - city["lat"]
            east_west = (other["lon"] - city["lon"]) * cos(radians(city["lat"]))
            bearing = degrees(atan2(east_west, north_south)) % 360
            direction = int((bearing + 22.5) % 360 // 45)
            miles = haversine(city["lat"], city["lon"], other["lat"], other["lon"])
            if direction not in closest or miles < closest[direction][0]:
                closest[direction] = (miles, other["city_id"])
        for miles, other_id in closest.values():
            pair = tuple(sorted((city["city_id"], other_id)))
            edges[pair] = round(miles * ROAD_FACTOR, 1)


def load_highway_links(cities):
    ids_by_name = {city["name"]: city["city_id"] for city in cities}
    links = {}
    with open(links_file, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            a = ids_by_name[row["city_a"]]
            b = ids_by_name[row["city_b"]]
            links[tuple(sorted((a, b)))] = float(row["miles"])
    return links


def build_edges(cities):
    edges = {}
    link_closest(cities, NEIGHBORS, edges)
    link_by_direction(cities, edges)
    hubs = [city for city in cities if city["population"] >= HUB_POPULATION]
    link_closest(hubs, HUB_NEIGHBORS, edges)
    edges.update(load_highway_links(cities))
    return edges


def count_islands(cities, edges):
    neighbors = {c["city_id"]: [] for c in cities}
    for a, b in edges:
        neighbors[a].append(b)
        neighbors[b].append(a)
    seen = set()
    islands = 0
    for start in neighbors:
        if start in seen:
            continue
        islands += 1
        queue = deque([start])
        seen.add(start)
        while queue:
            current = queue.popleft()
            for nxt in neighbors[current]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    return islands


def main():
    cities = load_cities()
    edges = build_edges(cities)
    print(f"Cities: {len(cities)}  Roads: {len(edges)}  Separate islands: {count_islands(cities, edges)}")
    with open(roads_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["start_city_id", "end_city_id", "distance_miles"])
        for (a, b), miles in sorted(edges.items()):
            writer.writerow([a, b, miles])
    print(f"Saved roads to {roads_file}")


if __name__ == "__main__":
    main()
~~~ 
export_dataset.py
~~~ 
import csv
from pathlib import Path
from statistics import median

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

import build_roads
from build_roads import NEIGHBORS, HUB_POPULATION, HUB_NEIGHBORS, ROAD_FACTOR
from data_loader import load_data
from graph import build_graph
from routing_dijkstra import shortest_path

project_folder = Path(__file__).parent
data_folder = project_folder / "data"
output_file = project_folder / "TexasDrivePlanner_Dataset.xlsx"

VEHICLE_COUNT = 3

HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
BODY_FONT = Font(name="Arial")
BOLD_FONT = Font(name="Arial", bold=True)
INPUT_FILL = PatternFill("solid", fgColor="FFFF99")   # yellow = a cell you type in


def read_csv(filename):
    with open(data_folder / filename, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_table(sheet, headers, rows, widths):
    """Fill a sheet with a header row and data rows, then make it look tidy."""
    sheet.append(headers)
    for row in rows:
        sheet.append(row)

    for cell in sheet[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
    for row in sheet.iter_rows(min_row=2):
        for cell in row:
            cell.font = BODY_FONT
    for letter, width in zip("ABCDEFG", widths):
        sheet.column_dimensions[letter].width = width
    sheet.freeze_panes = "A2"


def add_description(workbook, cities, roads, trips, total_places):
    sheet = workbook.active
    sheet.title = "Description"

    miles = [road["distance"] for road in roads]
    populations = [int(city["population"]) for city in cities]
    edges = {(road["start"], road["end"]): road["distance"] for road in roads}
    islands = build_roads.count_islands(build_roads.load_cities(), edges)

    method = [
        "Roads are ESTIMATED from city coordinates. They are not real highway data.",
        f"Distance of a road = straight-line (haversine) miles x {ROAD_FACTOR} (road-winding factor).",
        f"Every city is linked to its {NEIGHBORS} closest cities.",
    ]
    if hasattr(build_roads, "link_by_direction"):
        method.append("Every city is also linked to its closest city in each of 8 compass directions.")
    method.append(
        f"Hub cities (population {HUB_POPULATION:,}+) are linked to their {HUB_NEIGHBORS} "
        "closest hubs, to approximate major highways."
    )
    links_file = data_folder / "highway_links.csv"
    if links_file.exists():
        method.append(f"{len(read_csv('highway_links.csv'))} long-distance roads were entered by hand "
                      "from Google Maps (data/highway_links.csv) and override the estimates.")

    rows = [
        ("Project", "Texas Drive Planner: dataset for the driving route planner proof of concept (COCS-2441)."),
        ("Purpose", f"Data used to find least-distance routes between Texas cities and to assign "
                    f"{len(trips)} planned delivery trips to {VEHICLE_COUNT} vehicles."),
        ("Sheets", f"Cities ({len(cities)} rows), Roads ({len(roads)}), Trips ({len(trips)}), "
                   f"Vehicles ({VEHICLE_COUNT}), Validation (accuracy check), Column Dictionary."),
        ("Source: populations", "U.S. Census Bureau population estimates, file sub-est2025_48.csv "
                                "(Texas incorporated places, summary level 162), column POPESTIMATE2025."),
        ("Source: locations", "U.S. Census Bureau 2026 Gazetteer Files, Places (2026_Gaz_place_national.txt), "
                              "latitude and longitude of each place's internal point, matched by Census place code."),
        ("Selection rule", f"Incorporated places with a 2025 estimated population of 5,000 or more: "
                           f"{len(cities)} of {total_places} Texas places. Smaller places are left out, "
                           "which the client objective allows."),
        ("Population range", f"{min(populations):,} to {max(populations):,}"),
        ("How roads were built", "\n".join(method)),
        ("Road lengths", f"{len(roads)} roads. Shortest {min(miles):.1f} mi, median {median(miles):.1f} mi, "
                         f"longest {max(miles):.1f} mi."),
        ("Quality checks", f"All {len(cities)} cities have coordinates. Separate road networks: {islands} "
                           "(1 means every city can reach every other city)."),
        ("Known limitations", "Distances are estimates, so routes can differ from GPS (see the Validation sheet). "
                              "Towns under 5,000 people are excluded, which can make some routes longer. "
                              "Roads in sparse West Texas are the least accurate."),
        ("Vehicles", f"{VEHICLE_COUNT} vehicles. A vehicle has no fixed start; it starts at the origin of its first trip."),
    ]
    for heading, text in rows:
        sheet.append([heading, text])
    for row in sheet.iter_rows():
        row[0].font = BOLD_FONT
        row[1].font = BODY_FONT
        row[0].alignment = Alignment(vertical="top")
        row[1].alignment = Alignment(wrap_text=True, vertical="top")
    sheet.column_dimensions["A"].width = 24
    sheet.column_dimensions["B"].width = 110


def add_validation(workbook, qualifying, roads):
    """Compare our route miles against Google Maps for the pairs in data/validation.csv."""
    if not (data_folder / "validation.csv").exists():
        return
    ids = {city["name"]: city["city_id"] for city in qualifying}
    graph = build_graph(roads)

    sheet = workbook.create_sheet("Validation")
    headers = ["From", "To", "Our miles", "Google Maps miles", "Difference", "% error", "Absolute % error"]
    rows = []
    for number, row in enumerate(read_csv("validation.csv"), start=2):
        path, miles = shortest_path(graph, ids[row["city_a"]], ids[row["city_b"]])
        google = float(row["google_miles"]) if row["google_miles"].strip() else None
        rows.append([
            row["city_a"], row["city_b"], round(miles, 1), google,
            f'=IF(D{number}="","",C{number}-D{number})',
            f'=IF(D{number}="","",E{number}/D{number})',
            f'=IF(D{number}="","",ABS(F{number}))',
        ])
    write_table(sheet, headers, rows, [18, 18, 12, 18, 12, 12, 18])

    last = len(rows) + 1
    for number in range(2, last + 1):
        sheet[f"D{number}"].fill = INPUT_FILL
        sheet[f"F{number}"].number_format = "0.0%"
        sheet[f"G{number}"].number_format = "0.0%"
    sheet[f"A{last + 2}"] = "Average absolute % error"
    sheet[f"A{last + 2}"].font = BOLD_FONT
    sheet[f"G{last + 2}"] = f'=IFERROR(AVERAGE(G2:G{last}),"n/a")'
    sheet[f"G{last + 2}"].number_format = "0.0%"
    sheet[f"A{last + 4}"] = "Yellow cells = Google Maps driving miles, typed into data/validation.csv"
    sheet[f"A{last + 4}"].font = BODY_FONT


def add_column_dictionary(workbook):
    sheet = workbook.create_sheet("Column Dictionary")
    rows = [
        ("Cities", "city_id", "Unique ID we assigned (C0001, C0002, ...), alphabetical order of the full Census list"),
        ("Cities", "city_name", "Place name with 'city', 'town', or 'village' removed"),
        ("Cities", "population", "2025 estimated population (Census)"),
        ("Cities", "latitude / longitude", "Decimal degrees of the place's internal point (Census Gazetteer)"),
        ("Roads", "road_id", "Unique ID for each road (R0001, ...)"),
        ("Roads", "start / end city", "The two cities a road connects. Roads work in both directions."),
        ("Roads", "distance_miles", "Estimated road miles between the two cities"),
        ("Trips", "trip_id", "Unique ID for each planned delivery trip (T001, ...)"),
        ("Trips", "origin / destination", "City where the package is picked up / delivered"),
        ("Trips", "priority", "High, Medium, or Low. Decides who gets a vehicle first."),
        ("Vehicles", "vehicle_id", "Unique ID for each fleet vehicle (V001, ...)"),
        ("Validation", "Google Maps miles", "Driving miles typed in by hand from Google Maps for accuracy testing"),
    ]
    write_table(sheet, ["Sheet", "Column", "Meaning"], rows, [14, 22, 90])


def main():
    city_names, qualifying, roads, trips = load_data(project_folder)
    coords = read_csv("city_coords.csv")
    total_places = len(read_csv("cities.csv"))

    workbook = Workbook()
    add_description(workbook, coords, roads, trips, total_places)

    write_table(
        workbook.create_sheet("Cities"),
        ["city_id", "city_name", "population", "latitude", "longitude"],
        [[c["city_id"], c["city_name"], int(c["population"]), float(c["latitude"]), float(c["longitude"])]
         for c in coords],
        [10, 26, 12, 12, 12],
    )
    write_table(
        workbook.create_sheet("Roads"),
        ["road_id", "start_city_id", "start_city", "end_city_id", "end_city", "distance_miles"],
        [[f"R{number:04d}", r["start"], city_names[r["start"]], r["end"], city_names[r["end"]], r["distance"]]
         for number, r in enumerate(roads, start=1)],
        [10, 14, 22, 14, 22, 16],
    )
    write_table(
        workbook.create_sheet("Trips"),
        ["trip_id", "origin_city_id", "origin_city", "destination_city_id", "destination_city", "priority"],
        [[t["trip_id"], t["origin"], city_names[t["origin"]], t["destination"], city_names[t["destination"]],
          t["priority"]] for t in trips],
        [10, 16, 22, 20, 22, 10],
    )
    write_table(
        workbook.create_sheet("Vehicles"),
        ["vehicle_id", "starting_location"],
        [[f"V{number:03}", "Origin of its first trip"] for number in range(1, VEHICLE_COUNT + 1)],
        [12, 30],
    )
    add_validation(workbook, qualifying, roads)
    add_column_dictionary(workbook)

    workbook.save(output_file)
    print(f"Saved dataset to {output_file}")


if __name__ == "__main__":
    main()
~~~
#### 10.3 Comparison and test files
compare_approaches.py
~~~ 
import random
import time
from pathlib import Path

from data_loader import load_data
from graph import build_graph
import routing_dijkstra
import routing_floyd
import routing_bellman

RANDOM_PAIRS = 200

project_folder = Path(__file__).parent
city_names, qualifying, roads, trips = load_data(project_folder)
graph = build_graph(roads)

approaches = {
    "Dijkstra": routing_dijkstra,
    "Floyd-Warshall": routing_floyd,
    "Bellman-Ford": routing_bellman,
}

# the 12 planned trips, plus random city pairs for a fairer test
pairs = [(t["origin"], t["destination"]) for t in trips]
chooser = random.Random(42)            # fixed seed: same pairs every run
city_ids = [city["city_id"] for city in qualifying]
while len(pairs) < len(trips) + RANDOM_PAIRS:
    a, b = chooser.sample(city_ids, 2)
    pairs.append((a, b))

answers = {}
print(f"{len(pairs)} routes per approach ({len(trips)} trips + {RANDOM_PAIRS} random pairs)\n")
print(f"{'Approach':16}{'setup (s)':>12}{'per route (ms)':>17}{'total (s)':>12}")

for name, approach in approaches.items():
    # setup = the first call. For Floyd-Warshall this builds its tables.
    start_time = time.perf_counter()
    approach.shortest_path(graph, pairs[0][0], pairs[0][1])
    setup = time.perf_counter() - start_time

    start_time = time.perf_counter()
    answers[name] = [approach.shortest_path(graph, a, b) for a, b in pairs]
    total = time.perf_counter() - start_time

    print(f"{name:16}{setup:12.4f}{total / len(pairs) * 1000:17.4f}{total:12.4f}")

# do all three approaches agree on every pair?
mismatches = 0
for number in range(len(pairs)):
    distances = [answers[name][number][1] for name in approaches]
    if max(distances) - min(distances) > 0.001:
        mismatches += 1
print(f"\nPairs where the approaches disagree: {mismatches} of {len(pairs)}")
~~~
test_planner.py
~~~
import contextlib
import io
import unittest
from pathlib import Path

from data_loader import load_data
from graph import build_graph
from vehicles import assign_vehicles
import routing_dijkstra
import routing_floyd
import routing_bellman

DESIGNS = {
    "Dijkstra": routing_dijkstra,
    "Floyd-Warshall": routing_floyd,
    "Bellman-Ford": routing_bellman,
}


def road(start, end, miles):
    return {"start": start, "end": end, "distance": miles}


def chain_map():
    """A-B-C-D with a long direct road A-D, plus a separate island X-Y."""
    return build_graph([
        road("A", "B", 10), road("B", "C", 10), road("C", "D", 10),
        road("A", "D", 50), road("X", "Y", 5),
    ])


class RoutingDesignTests(unittest.TestCase):
    """Every routing design must pass every one of these tests."""

    def test_multi_stop_route_beats_direct_road(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "D")
                self.assertEqual(path, ["A", "B", "C", "D"])
                self.assertEqual(miles, 30)

    def test_same_start_and_end(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                self.assertEqual(design.shortest_path(chain_map(), "A", "A"), (["A"], 0))

    def test_unreachable_city(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "Y")
                self.assertIsNone(path)
                self.assertEqual(miles, float("inf"))

    def test_unknown_city(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "ZZZ")
                self.assertIsNone(path)

    def test_roads_work_both_directions(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "D", "A")
                self.assertEqual(path, ["D", "C", "B", "A"])
                self.assertEqual(miles, 30)


class VehicleTests(unittest.TestCase):
    def test_high_priority_trip_is_assigned_first(self):
        graph = build_graph([road("A", "B", 10), road("B", "C", 20), road("C", "D", 30)])
        trips = [
            {"trip_id": "T1", "origin": "A", "destination": "B", "priority": "Low"},
            {"trip_id": "T2", "origin": "B", "destination": "C", "priority": "High"},
            {"trip_id": "T3", "origin": "C", "destination": "D", "priority": "Medium"},
        ]
        vehicles = assign_vehicles(trips, graph)
        first_vehicle_trips = [t["trip_id"] for t in vehicles[0]["trips"]]
        self.assertEqual(first_vehicle_trips[0], "T2")
        assigned = [t["trip_id"] for v in vehicles for t in v["trips"]]
        self.assertEqual(sorted(assigned), ["T1", "T2", "T3"])

    def test_trip_with_no_route_is_skipped(self):
        graph = chain_map()
        trips = [
            {"trip_id": "T1", "origin": "A", "destination": "D", "priority": "High"},
            {"trip_id": "T2", "origin": "A", "destination": "Y", "priority": "High"},
        ]
        with contextlib.redirect_stdout(io.StringIO()):   # hide the "skipping" message
            vehicles = assign_vehicles(trips, graph)
        assigned = [t["trip_id"] for v in vehicles for t in v["trips"]]
        self.assertEqual(assigned, ["T1"])


class RealDataTests(unittest.TestCase):
    def setUp(self):
        folder = Path(__file__).parent
        self.city_names, self.cities, self.roads, self.trips = load_data(folder)
        self.graph = build_graph(self.roads)

    def test_every_planned_trip_has_a_route(self):
        for trip in self.trips:
            path, miles = routing_dijkstra.shortest_path(self.graph, trip["origin"], trip["destination"])
            self.assertIsNotNone(path, trip["trip_id"])

    def test_all_designs_agree_on_every_trip(self):
        for trip in self.trips:
            answers = [d.shortest_path(self.graph, trip["origin"], trip["destination"])[1]
                       for d in DESIGNS.values()]
            self.assertAlmostEqual(max(answers), min(answers), places=3, msg=trip["trip_id"])


if __name__ == "__main__":
    unittest.main()
~~~
