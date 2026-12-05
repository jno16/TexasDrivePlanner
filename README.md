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
