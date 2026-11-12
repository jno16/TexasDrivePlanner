import csv
from collections import deque
from math import radians, sin, cos, asin, sqrt
from pathlib import Path

NEIGHBORS = 4            #connect each city to its 4 closest cities
HUB_POPULATION = 50000   #cities this big count as "hubs" (like major highway stops)
HUB_NEIGHBORS = 5        #connect each hub to its 5 closest other hubs
ROAD_FACTOR = 1.1        #assumption: road miles = straight-line miles x 1.1
EARTH_RADIUS_MILES = 3958.8

project_folder = Path(__file__).parent
coords_file = project_folder / "data" / "city_coords.csv"
roads_file = project_folder / "data" / "roads.csv"
links_file = project_folder / "data" / "highway_links.csv"


def haversine(lat1, lon1, lat2, lon2):
    """Straight-line distance in miles between two latitude/longitude points."""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * EARTH_RADIUS_MILES * asin(sqrt(h))


def load_cities():
    cities = []
    with open(coords_file, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            cities.append({
                "city_id": row["city_id"],
                "name": row["city_name"],
                "population": int(row["population"]),
                "lat": float(row["latitude"]),
                "lon": float(row["longitude"]),
            })
    return cities


def link_closest(group, how_many, edges):
    """Link every city in `group` to its `how_many` closest cities in the same group."""
    for city in group:
        #distance from this city to every other city in the group
        others = []
        for other in group:
            if other["city_id"] == city["city_id"]:
                continue
            miles = haversine(city["lat"], city["lon"], other["lat"], other["lon"])
            others.append((miles, other["city_id"]))

        others.sort()   #closest first
        for miles, other_id in others[:how_many]:
            #sort the pair so A-B and B-A count as the SAME road
            pair = tuple(sorted((city["city_id"], other_id)))
            edges[pair] = round(miles * ROAD_FACTOR, 1)


def build_edges(cities):
    """Returns {(id_a, id_b): miles} for every road."""
    edges = {}

    #local roads: every city connects to its closest neighbors
    link_closest(cities, NEIGHBORS, edges)

    #long-distance roads: big cities connect to the nearest other big cities
    hubs = [city for city in cities if city["population"] >= HUB_POPULATION]
    link_closest(hubs, HUB_NEIGHBORS, edges)

    # real distances override the estimates (or add roads that were missing)
    edges.update(load_highway_links(cities))
    
    return edges


def load_highway_links(cities):
    """Hand-checked long-distance roads from data/highway_links.csv."""
    ids_by_name = {city["name"]: city["city_id"] for city in cities}

    links = {}
    with open(links_file, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            a = ids_by_name[row["city_a"]]
            b = ids_by_name[row["city_b"]]
            links[tuple(sorted((a, b)))] = float(row["miles"])
    return links

def count_islands(cities, edges):
    """Breadth-first search: how many separate groups of connected cities?"""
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

    islands = count_islands(cities, edges)
    print(f"Cities: {len(cities)}  Roads: {len(edges)}  Separate islands: {islands}")

    with open(roads_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["start_city_id", "end_city_id", "distance_miles"])
        for (a, b), miles in sorted(edges.items()):
            writer.writerow([a, b, miles])
    print(f"Saved roads to {roads_file}")


if __name__ == "__main__":
    main()