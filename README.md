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

