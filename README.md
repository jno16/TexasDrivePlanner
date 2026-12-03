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

### Data Architecture
