import heapq
import geopandas as gpd
from pathlib import Path
from matplotlib.pylab import rint
from shapely import intersection
from shapely.geometry import box
import matplotlib.pyplot as plt
from shapely.geometry import box, Point


#local path to the TxDOT Roadway Inventory shapefile
DATA_PATH = Path("data") / "TxDOT_Roadway_Inventory" / "TxDOT_Roadway_Inventory" / "Roadway_Inventory.shp"


def load_road_data():

    print("\n--- LOADING TXDOT ROAD DATA ---")

    roads = gpd.read_file(DATA_PATH)

    print("Road records loaded:", len(roads))
    print("Coordinate system:", roads.crs)

    return roads


def filter_regional_roads(roads):

    print("\n--- FILTERING REGIONAL ROADS ---")

    #convert coordinates to latitude and longitude
    roads_wgs84 = roads.to_crs("EPSG:4326")

    #define our test region around Stephenville
    region = box(-98.5, 32.0, -97.9, 32.5)

    #keep roads that intersect our region
    regional_roads = roads_wgs84[
        roads_wgs84.intersects(region)
    ]

    #return the original road data, preserving its CRS
    regional_roads = roads.loc[regional_roads.index].copy()

    print("Original road records:", len(roads))
    print("Regional road records:", len(regional_roads))

    return regional_roads



def inspect_geometric_intersections(roads):

    print("\n--- GEOMETRIC INTERSECTION INVESTIGATION ---")

    geometries = roads.geometry.reset_index(drop=True)
    spatial_index = geometries.sindex

    found = 0

    for i, road_a in enumerate(geometries):

        nearby_roads = spatial_index.query(
            road_a,
            predicate="intersects"
        )

        for j in nearby_roads:

            if j <= i:
                continue

            road_b = geometries.iloc[j]
            road_a_highway = str(roads.iloc[i]["HWY"])
            road_b_highway = str(roads.iloc[j]["HWY"])

            # Only investigate US0067 and SH0006.
            if {road_a_highway, road_b_highway} != {"US0067", "SH0006"}:
                continue

            intersection = road_a.intersection(road_b)

            if intersection.geom_type != "Point":
                continue

            # Check whether the intersection is an endpoint
            # of each road.

            a_endpoint = intersection.distance(road_a.boundary) < 1
            b_endpoint = intersection.distance(road_b.boundary) < 1

            # Skip intersections where both roads already
            # share an endpoint.

            if a_endpoint and b_endpoint:
                continue

            found += 1

            record_a = roads.iloc[i]
            record_b = roads.iloc[j]

            print("\n--- US0067 / SH0006 INTERSECTION ---")

            print("\nRoad A:")
            print("Record:", record_a["REC"])
            print("Highway:", record_a["HWY"])
            print("Route ID:", record_a["RIA_RTE_ID"])
            print("From DFO:", record_a["FRM_DFO"])
            print("To DFO:", record_a["TO_DFO"])
            print("Endpoints:", list(road_a.coords[0]), list(road_a.coords[-1]))

            print("\nRoad B:")
            print("Record:", record_b["REC"])
            print("Highway:", record_b["HWY"])
            print("Route ID:", record_b["RIA_RTE_ID"])
            print("From DFO:", record_b["FRM_DFO"])
            print("To DFO:", record_b["TO_DFO"])
            print("Endpoints:", list(road_b.coords[0]), list(road_b.coords[-1]))

            print("\nIntersection:", intersection)

            print("\nDistance from intersection to endpoints:")

            print(
                "Road A start:",
                round(intersection.distance(Point(road_a.coords[0])), 3),
                "meters"
            )

            print(
                "Road A end:",
                round(intersection.distance(Point(road_a.coords[-1])), 3),
                "meters"
            )   

            print(
                "Road B start:",
                round(intersection.distance(Point(road_b.coords[0])), 3),
                "meters"
            )

            print(
                "Road B end:",
                round(intersection.distance(Point(road_b.coords[-1])), 3),
                "meters"
            )

            if found >= 10:
                print("\nShowing first 10 potential connections.")
                return

    print("Potential missing connections found:", found)




def plot_regional_roads(roads):

    print("\n--- DISPLAYING REGIONAL ROAD MAP ---")

    fig, ax = plt.subplots(figsize=(12, 12))

    roads.plot(
        ax=ax,
        linewidth=0.5
    )

    ax.set_title("TxDOT Road Network - Stephenville Test Region")

    ax.set_xlabel("Longitude / Projected X")
    ax.set_ylabel("Latitude / Projected Y")

    plt.show()


def extract_road_endpoints(roads):

    print("\n--- EXTRACTING ROAD ENDPOINTS ---")

    road_segments = []

    for index, row in roads.iterrows():

        geometry = row.geometry

        #handle records containing multiple line segments
        if geometry.geom_type == "MultiLineString":
            lines = list(geometry.geoms)
            geometry = max(lines, key=lambda line: line.length)

        #get the first and last coordinates
        start_point = geometry.coords[0]
        end_point = geometry.coords[-1]

        segment = {
            "record_id": index,
            "route_id": row["RIA_RTE_ID"],
            "highway": row["HWY"],
            "start_x": start_point[0],
            "start_y": start_point[1],
            "end_x": end_point[0],
            "end_y": end_point[1],
            "length_miles": row["LEN_SEC"]
        }

        road_segments.append(segment)

    print("Road segments extracted:", len(road_segments))

    print("\nFirst 5 road segments:")

    for segment in road_segments[:5]:
        print(segment)

    return road_segments


def build_graph(road_segments):

    print("\n--- BUILDING ROAD GRAPH ---")

    graph = {}

    #start with 10,000 records while we test
    test_segments = road_segments[:10000]

    for segment in test_segments:

        #create node identifiers from coordinates
        start_node = (
            round(segment["start_x"], 3),
            round(segment["start_y"], 3)
        )

        end_node = (
            round(segment["end_x"], 3),
            round(segment["end_y"], 3)
        )

        distance = segment["length_miles"]

        #store the road from start to end
        graph.setdefault(start_node, []).append({
            "neighbor": end_node,
            "distance": distance,
            "highway": segment["highway"],
            "route_id": segment["route_id"]
        })

        #temporarily allow travel in both directions
        graph.setdefault(end_node, []).append({
            "neighbor": start_node,
            "distance": distance,
            "highway": segment["highway"],
            "route_id": segment["route_id"]
        })


    print("Road segments processed:", len(test_segments))
    print("Unique graph nodes:", len(graph))

    total_edges = sum(len(edges) for edges in graph.values())

    print("Total directed graph edges:", total_edges)

    print("\nExample graph node:")

    first_node = next(iter(graph))

    print("Node:", first_node)
    print("Connected roads:", graph[first_node])

    return graph

def analyze_graph(graph):

    print("\n--- GRAPH CONNECTIVITY ANALYSIS ---")

    degree_counts = {}

    for node, connections in graph.items():

        number_of_connections = len(connections)

        if number_of_connections not in degree_counts:
            degree_counts[number_of_connections] = 0

        degree_counts[number_of_connections] += 1

    for degree in sorted(degree_counts):

        print(
            f"Nodes with {degree} connections:",
            degree_counts[degree]
        )

    #finds the first node with 3 or more connections and prints it
    print("\n--- EXAMPLE INTERSECTION ---")

    for node, connections in graph.items():

        if len(connections) >= 3:

            print("Node:", node)
            print("Number of connections:", len(connections))

            for connection in connections:
                print(connection)

            break

def analyze_connected_components(graph):

    print("\n--- CONNECTED COMPONENT ANALYSIS ---")

    unvisited = set(graph.keys())

    component_sizes = []

    while unvisited:

        start_node = unvisited.pop()

        stack = [start_node]

        component_size = 1

        while stack:

            current_node = stack.pop()

            for connection in graph.get(current_node, []):

                neighbor = connection["neighbor"]

                if neighbor in unvisited:

                    unvisited.remove(neighbor)

                    stack.append(neighbor)

                    component_size += 1

        component_sizes.append(component_size)

    component_sizes.sort(reverse=True)

    print("Total connected components:", len(component_sizes))

    print("Largest component:", component_sizes[0], "nodes")

    print("Top 10 component sizes:")

    for size in component_sizes[:10]:

        print(size)


def inspect_largest_component(graph):

    print("\n--- LARGEST COMPONENT INVESTIGATION ---")

    unvisited = set(graph.keys())

    components = []

    #find every connected component
    while unvisited:

        start_node = unvisited.pop()

        stack = [start_node]

        component = {start_node}

        while stack:

            current_node = stack.pop()

            for connection in graph.get(current_node, []):

                neighbor = connection["neighbor"]

                if neighbor in unvisited:

                    unvisited.remove(neighbor)

                    component.add(neighbor)

                    stack.append(neighbor)

        components.append(component)

    #select the component with the most nodes
    largest_component = max(components, key=len)

    print("Nodes in largest component:", len(largest_component))

    #collect unique road connections
    road_segments = set()

    highway_counts = {}

    for node in largest_component:

        for connection in graph[node]:

            neighbor = connection["neighbor"]

            if neighbor not in largest_component:
                continue

            highway = connection["highway"]
            route_id = connection["route_id"]

            #count each road connection only once
            edge = (
                min(node, neighbor),
                max(node, neighbor),
                str(route_id),
                str(highway)
            )

            road_segments.add(edge)

    print("Unique road connections:", len(road_segments))

    #count road connections by highway
    for edge in road_segments:

        highway = edge[3]

        highway_counts[highway] = highway_counts.get(highway, 0) + 1

    print("\nRoad connections by highway:")

    for highway, count in sorted(
        highway_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )[:15]:

        print(highway, ":", count)

    print("\nSample nodes from largest component:")

    for node in list(largest_component)[:5]:

        print("\nNode:", node)
        print("Connections:", len(graph[node]))

        for connection in graph[node]:

            print(connection)


def analyze_component_highways(graph):

    print("\n--- HIGHWAY COMPONENT ANALYSIS ---")

    unvisited = set(graph.keys())

    components = []

    #discover every connected component
    while unvisited:

        start_node = unvisited.pop()

        stack = [start_node]

        component = {start_node}

        while stack:

            current_node = stack.pop()

            for connection in graph.get(current_node, []):

                neighbor = connection["neighbor"]

                if neighbor in unvisited:

                    unvisited.remove(neighbor)

                    component.add(neighbor)

                    stack.append(neighbor)

        components.append(component)

    #sort components from largest to smallest
    components.sort(key=len, reverse=True)

    multi_highway_count = 0

    print("Total components:", len(components))

    print("\nLargest 10 components:")

    for i, component in enumerate(components[:10]):

        highways = set()

        for node in component:

            for connection in graph[node]:

                if connection["neighbor"] in component:

                    highway = connection["highway"]

                    if highway is not None:
                        if highway is not None and str(highway).lower() not in ("nan", "<na>", ""):
                            highways.add(str(highway))

        print(
            f"Component {i + 1}:",
            len(component),
            "nodes |",
            len(highways),
            "different highways"
        )

        print("Highways:", sorted(highways))

        if len(highways) > 1:
            multi_highway_count += 1

    #count components containing multiple highways
    for component in components[10:]:

        highways = set()

        for node in component:

            for connection in graph[node]:

                if connection["neighbor"] in component:

                    highway = connection["highway"]

                    if highway is not None:
                        if highway is not None and str(highway).lower() not in ("nan", "<na>", ""):
                            highways.add(str(highway))

        if len(highways) > 1:
            multi_highway_count += 1

    print("\nComponents containing multiple highways:")
    print(multi_highway_count)




def inspect_multi_highway_junctions(graph):

    print("\n--- MULTI-HIGHWAY JUNCTION INVESTIGATION ---")

    for node, connections in graph.items():

        highways = set()

        for connection in connections:

            highway = connection["highway"]

            if highway is not None and str(highway).lower() not in ("nan", "<na>", ""):
                highways.add(str(highway))

        if len(highways) > 1:

            print("\nJunction node:", node)
            print("Highways meeting here:", sorted(highways))

            for connection in connections:

                print(
                    "  ->",
                    connection["highway"],
                    "| Route ID:",
                    connection["route_id"],
                    "| Distance:",
                    connection["distance"]
                )




def shortest_path(graph, start, destination):

    print("\n--- FINDING SHORTEST PATH ---")

    #store distances from the starting node
    distances = {start: 0}

    #remember where each node came from
    previous = {}

    #priority queue (distance, node)
    priority_queue = [(0, start)]

    while priority_queue:

        current_distance, current_node = heapq.heappop(priority_queue)

        #ignore outdated queue entries
        if current_distance > distances[current_node]:
            continue

        #we reached our destination
        if current_node == destination:
            break

        #explore connected roads
        for connection in graph.get(current_node, []):

            neighbor = connection["neighbor"]
            road_distance = connection["distance"]

            new_distance = current_distance + road_distance

            #is this a shorter route?
            if new_distance < distances.get(neighbor, float("inf")):

                distances[neighbor] = new_distance
                previous[neighbor] = current_node

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbor)
                )

    #check whether a route was found
    if destination not in distances:
        return None

    #reconstruct the route
    path = []
    current_node = destination

    while current_node != start:

        path.append(current_node)
        current_node = previous[current_node]

    path.append(start)
    path.reverse()

    return path, distances[destination]





def test_shortest_route(graph):

    print("\n--- FINDING TEST ROUTE ---")

    start = None
    destination = None

    # Search for an intersection with a usable neighboring road
    for node, connections in graph.items():

        if len(connections) < 2:
            continue

        for connection in connections:

            neighbor = connection["neighbor"]

            # Find a neighbor that has another road beyond it
            for next_connection in graph.get(neighbor, []):

                next_node = next_connection["neighbor"]

                if next_node != node:

                    start = node
                    destination = next_node
                    break

            if destination is not None:
                break

        if destination is not None:
            break

    if start is None:
        print("No suitable test route found.")
        return

    print("Starting node:", start)
    print("Destination:", destination)

    result = shortest_path(graph, start, destination)

    if result is None:
        print("No route found.")
        return

    path, distance = result

    print("\n--- ROUTE RESULTS ---")
    print("Nodes in route:", len(path))
    print(f"Total distance: {distance:.3f} miles")
    print("Route:", path)

    explain_route(graph, path)




def explain_route(graph, path):

    print("\n--- ROAD-BY-ROAD ROUTE ---")

    total_distance = 0

    for i in range(len(path) - 1):

        current_node = path[i]
        next_node = path[i + 1]

        # Find the connecting road
        connection = min(
            (
                edge for edge in graph[current_node]
                if edge["neighbor"] == next_node
            ),
            key=lambda edge: edge["distance"]
        )

        distance = connection["distance"]
        highway = connection["highway"]
        route_id = connection["route_id"]

        total_distance += distance

        print(f"\nRoad {i + 1}:")
        print("Highway:", highway)
        print("Route ID:", route_id)
        print(f"Distance: {distance:.3f} miles")

    print("\nTotal distance:", round(total_distance, 3), "miles")



def inspect_road_data(roads):

    print("\n--- ROAD DATA VALIDATION ---")

    print("Missing geometries:", roads.geometry.isna().sum())

    print("\nGeometry types:")
    print(roads.geometry.geom_type.value_counts())

    print("\nMissing route identifiers:")
    print(roads["RIA_RTE_ID"].isna().sum())

    print("\nMissing highway names:")
    print(roads["HWY"].isna().sum())


def main():

    roads = load_road_data()

    roads = filter_regional_roads(roads)

    inspect_geometric_intersections(roads)

    plot_regional_roads(roads)

    inspect_road_data(roads)

    road_segments = extract_road_endpoints(roads)

    graph = build_graph(road_segments)

    analyze_graph(graph)

    analyze_connected_components(graph)

    inspect_largest_component(graph)

    analyze_component_highways(graph)

    inspect_multi_highway_junctions(graph)

    test_shortest_route(graph)


if __name__ == "__main__":
    main()
