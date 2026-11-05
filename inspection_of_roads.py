import geopandas as gpd

#finds shapefile
shapefile_path = "Data/TxDOT_roadway_inventory/TxDOT_Roadway_Inventory/Roadway_Inventory.shp"

#loads shapefile
roads = gpd.read_file(shapefile_path)

#display basics
print("\n--- ROADWAY DATA SET INFO ---")
print("Total ROads:", len(roads))
print("Coordinate Systems:", roads.crs)

#display columns
print("\n--- ROADWAY DATA SET COLUMNS ---")
print(roads.columns.tolist())

#display first 5 records
print("\n--- FIRST 5 RECORDS ---")
print(roads.head())

#display geometry types
print("\n--- GEOMETRY TYPES ---")
print(roads.geometry.geom_type.value_counts())

# a deeper dive into roadway informoation
print("\n--- Road Length INFO ---")
print(roads[["LEN_SEC", "LN_MILES"]].describe())

print("\n--- City INFO ---")
print(roads["CITY"].value_counts().head(20))

print("\n--- Roadway Identifiers ---")
print(roads[["RIA_RTE_ID", "HWY", "DIR_TRAV"]].head(10))

print("\n--- Missing Values ---")
print(roads[["LEN_SEC", "LN_MILES", "CITY"]].isna().sum())


# Investigate TxDOT city identifiers
print("\n--- CITY IDENTIFIER INVESTIGATION ---")

# Show the most common nonzero city identifiers
nonzero_cities = roads[roads["CITY"] != 0]
print("Unique nonzero city identifiers:",
      nonzero_cities["CITY"].nunique())

print("\nMost common city identifiers:")
print(nonzero_cities["CITY"].value_counts().head(20))

# Compare TxDOT city identifiers with Census place identifiers
import pandas as pd

cities = pd.read_csv("data/cities.csv")

census_ids = set(cities["census_place_id"].astype(str))

txdot_ids = set(nonzero_cities["CITY"].astype(int).astype(str))

matching_ids = census_ids.intersection(txdot_ids)

print("\n--- CENSUS MATCHING ---")
print("Census cities:", len(census_ids))
print("TxDOT city identifiers:", len(txdot_ids))
print("Matching identifiers:", len(matching_ids))
print("Example matching IDs:", list(matching_ids)[:15])


#redone census info to check for difference in city identifirers
#normalize both identifier systems to five digits

census_ids = set(
    cities["census_place_id"].astype(str).str.zfill(5)
)

txdot_ids = set(
    nonzero_cities["CITY"].astype(int).astype(str).str.zfill(5)
)

matching_ids = census_ids.intersection(txdot_ids)

print("\n--- NORMALIZED CENSUS MATCHING ---")
print("Census identifiers:", len(census_ids))
print("TxDOT identifiers:", len(txdot_ids))
print("Matching identifiers:", len(matching_ids))

print("\nExample matching IDs:", sorted(matching_ids)[:20])

# Show actual matching city names
matches = cities[
    cities["census_place_id"].astype(str).str.zfill(5).isin(matching_ids)
]

print("\n--- MATCHING CITIES ---")
print(matches[["city_name", "census_place_id"]].head(20))


#inspect roadway records for selected cities

print("\n--- CITY RECORD INVESTIGATION ---")

selected_ids = [5000, 19000, 3000, 1000]

for city_id in selected_ids:
    city_roads = roads[roads["CITY"] == city_id]

    print(f"\nCity ID: {city_id}")
    print("Roadway records:", len(city_roads))
    print("Highways:")
    print(city_roads["HWY"].value_counts().head(10))
    print("Average section length:",
          city_roads["LEN_SEC"].mean())



# Inspect actual roadway geometry

print("\n--- ROAD GEOMETRY INVESTIGATION ---")

# Select the first five roadway records
sample_roads = roads.head(5)

for index, road in sample_roads.iterrows():

    print(f"\nRoad record: {index}")
    print("Highway:", road["HWY"])
    print("City ID:", road["CITY"])
    print("Length:", road["LEN_SEC"], "miles")
    print("Geometry type:", road.geometry.geom_type)

    # Show the beginning and ending coordinates
    coordinates = list(road.geometry.coords)

    print("Starting coordinate:", coordinates[0])
    print("Ending coordinate:", coordinates[-1])

print("\n--- COORDINATE INVESTIGATION ---")

for index, road in roads.head(5).iterrows():

    print(f"\nRoad record: {index}")
    print("Highway:", road["HWY"])
    print("Number of coordinates:", len(road.geometry.coords))

    print("First three coordinates:")
    print(list(road.geometry.coords)[:3])

print("\n--- ROAD CONNECTION INVESTIGATION ---")

# Get the first road's ending coordinate
first_road = roads.iloc[0]
first_end = first_road.geometry.coords[-1]

print("First road:", first_road["HWY"])
print("Ending coordinate:", first_end)

connections = []

for index, road in roads.iterrows():

    if index == 0:
        continue

    # Handle regular road segments
    if road.geometry.geom_type == "LineString":

        coordinates = list(road.geometry.coords)

        if coordinates[0] == first_end:
            connections.append((index, road["HWY"], "START"))

        elif coordinates[-1] == first_end:
            connections.append((index, road["HWY"], "END"))

    # Handle roads containing multiple line sections
    elif road.geometry.geom_type == "MultiLineString":

        for line in road.geometry.geoms:

            coordinates = list(line.coords)

            if coordinates[0] == first_end:
                connections.append((index, road["HWY"], "START"))

            elif coordinates[-1] == first_end:
                connections.append((index, road["HWY"], "END"))

print("\nMatching road connections:")

for connection in connections:
    print(connection)

print("Total matching connections:", len(connections))


print("\n--- FIRST 1000 ROADS CONNECTION ANALYSIS ---")

# Store all road endpoints
endpoints = {}

for index, road in roads.head(10000).iterrows():

    if road.geometry.geom_type == "LineString":

        coordinates = list(road.geometry.coords)

        start = coordinates[0]
        end = coordinates[-1]

        endpoints.setdefault(start, []).append(index)
        endpoints.setdefault(end, []).append(index)

    elif road.geometry.geom_type == "MultiLineString":

        for line in road.geometry.geoms:

            coordinates = list(line.coords)

            start = coordinates[0]
            end = coordinates[-1]

            endpoints.setdefault(start, []).append(index)
            endpoints.setdefault(end, []).append(index)


# Find endpoints shared by multiple road records
shared_endpoints = {}

for coordinate, road_indexes in endpoints.items():

    unique_roads = set(road_indexes)

    if len(unique_roads) > 1:
        shared_endpoints[coordinate] = unique_roads


print("Road records investigated:", len(roads.head(10000)))
print("Unique endpoints:", len(endpoints))
print("Shared endpoints:", len(shared_endpoints))


print("\n--- CONNECTION FREQUENCY ANALYSIS ---")

connection_counts = {}

for coordinate, road_indexes in shared_endpoints.items():

    number_of_roads = len(road_indexes)

    connection_counts[number_of_roads] = (
        connection_counts.get(number_of_roads, 0) + 1
    )


for number_of_roads, count in sorted(connection_counts.items()):

    print(
        f"{count} endpoints connect "
        f"{number_of_roads} road records"
    )


print("\n--- COMPLEX INTERSECTION INVESTIGATION ---")

for coordinate, road_indexes in shared_endpoints.items():

    if len(road_indexes) >= 3:

        print("\nIntersection coordinate:", coordinate)
        print("Number of connecting roads:", len(road_indexes))

        for road_index in sorted(road_indexes):

            road = roads.loc[road_index]

            print(
                "Road:", road_index,
                "| Highway:", road["HWY"],
                "| City ID:", road["CITY"]
            )


print("\n--- FOUR-ROAD CONNECTION DETAILS ---")

# Find the BI0010G connection
target_roads = [5325, 7933, 8594, 9974]

for road_index in target_roads:

    road = roads.loc[road_index]

    print(f"\nRoad record: {road_index}")

    print("Highway:", road["HWY"])
    print("Route ID:", road["RIA_RTE_ID"])
    print("Record ID:", road["REC"])
    print("Direction:", road["DIR_TRAV"])

    print("From DFO:", road["FRM_DFO"])
    print("To DFO:", road["TO_DFO"])

    print("Section length:", road["LEN_SEC"])
    print("Lane miles:", road["LN_MILES"])
    print("Number of lanes:", road["NUM_LANES"])

    print("Geometry type:", road.geometry.geom_type)

    if road.geometry.geom_type == "LineString":

        coordinates = list(road.geometry.coords)

        print("Starting point:", coordinates[0])
        print("Ending point:", coordinates[-1])

    elif road.geometry.geom_type == "MultiLineString":

        for line in road.geometry.geoms:

            coordinates = list(line.coords)

            print("Starting point:", coordinates[0])
            print("Ending point:", coordinates[-1])


print("\n--- ROUTE SECTION SEQUENCE ---")

# Select all records belonging to this route
route_segments = roads[
    roads["RIA_RTE_ID"] == "BI0010G-KG"
].copy()

# Sort sections by their starting DFO
route_segments = route_segments.sort_values("FRM_DFO")

print("Total route sections:", len(route_segments))

# Display the first 20 sections
for index, road in route_segments.head(20).iterrows():

    print(
        f"Record {index} | "
        f"From: {road['FRM_DFO']} | "
        f"To: {road['TO_DFO']} | "
        f"Length: {road['LEN_SEC']} | "
        f"Highway: {road['HWY']}"
    )


print("\n--- ROUTE GEOMETRY CONTINUITY ---")


# Get the beginning and ending coordinates of a road
def get_endpoints(geometry):

    if geometry.geom_type == "LineString":

        coordinates = list(geometry.coords)

        return coordinates[0], coordinates[-1]

    elif geometry.geom_type == "MultiLineString":

        first_line = geometry.geoms[0]
        last_line = geometry.geoms[-1]

        start = list(first_line.coords)[0]
        end = list(last_line.coords)[-1]

        return start, end


# Compare each section with the next section
for position in range(len(route_segments) - 1):

    current = route_segments.iloc[position]
    following = route_segments.iloc[position + 1]

    current_start, current_end = get_endpoints(current.geometry)
    next_start, next_end = get_endpoints(following.geometry)

    print(f"\nRecord {route_segments.index[position]}")
    print(f"Next record: {route_segments.index[position + 1]}")

    if current_end == next_start:

        print("Geometry connection: END -> START")

    elif current_start == next_end:

        print("Geometry connection: START -> END")

    else:

        print("Geometry connection: NO EXACT ENDPOINT MATCH")


print("\n--- ROUTE SECTION COUNTS ---")

route_counts = roads["RIA_RTE_ID"].value_counts()

print("Unique route identifiers:", len(route_counts))

print("\nTop 15 routes by number of sections:")
print(route_counts.head(15))


route_segments = roads[
    roads["RIA_RTE_ID"] == "IH0010-KG"
].copy()

route_segments = route_segments.sort_values("FRM_DFO")

print("IH0010-KG sections:", len(route_segments))


print("\n--- IH0010-KG CONTINUITY TEST ---")

dfo_matches = 0
geometry_matches = 0
total_connections = len(route_segments) - 1

def get_endpoints(geometry):
    if geometry.geom_type == "LineString":
        coordinates = list(geometry.coords)
        return coordinates[0], coordinates[-1]

    elif geometry.geom_type == "MultiLineString":
        first_line = geometry.geoms[0]
        last_line = geometry.geoms[-1]

        start = list(first_line.coords)[0]
        end = list(last_line.coords)[-1]

        return start, end


for position in range(total_connections):

    current = route_segments.iloc[position]
    following = route_segments.iloc[position + 1]

    # Check DFO continuity
    if abs(current["TO_DFO"] - following["FRM_DFO"]) <= 0.001:
        dfo_matches += 1

    # Check geometry continuity
    current_start, current_end = get_endpoints(current.geometry)
    next_start, next_end = get_endpoints(following.geometry)

    if current_end == next_start:
        geometry_matches += 1


print("\nTotal adjacent connections:", total_connections)
print("DFO matches:", dfo_matches)
print("Exact geometry matches:", geometry_matches)


import math

print("\n--- IH0010-KG UNMATCHED CONNECTION ---")

for position in range(len(route_segments) - 1):

    current = route_segments.iloc[position]
    following = route_segments.iloc[position + 1]

    current_start, current_end = get_endpoints(current.geometry)
    next_start, next_end = get_endpoints(following.geometry)

    dfo_difference = following["FRM_DFO"] - current["TO_DFO"]

    # Distance between the expected connecting endpoints
    gap_meters = math.dist(current_end, next_start)
    gap_miles = gap_meters / 1609.344

    if abs(dfo_difference) > 0.001 or current_end != next_start:

        print("\nCurrent record:", route_segments.index[position])
        print("Next record:", route_segments.index[position + 1])

        print("\nCurrent ending DFO:", current["TO_DFO"])
        print("Next starting DFO:", following["FRM_DFO"])
        print("DFO difference:", dfo_difference)

        print("\nCurrent ending coordinate:", current_end)
        print("Next starting coordinate:", next_start)

        print(f"Geometry gap: {gap_meters:.3f} meters")
        print(f"Geometry gap: {gap_miles:.6f} miles")

        print("\nHighway:", current["HWY"])
        print("Current route:", current["RIA_RTE_ID"])
        print("Next route:", following["RIA_RTE_ID"])


print("\n--- SURROUNDING IH0010-KG SECTIONS ---")

position = route_segments.index.get_loc(88321)

start = max(0, position - 3)
end = min(len(route_segments), position + 5)

for i in range(start, end):

    segment = route_segments.iloc[i]

    print(
        f"Record: {route_segments.index[i]} | "
        f"From DFO: {segment['FRM_DFO']:.3f} | "
        f"To DFO: {segment['TO_DFO']:.3f} | "
        f"Length: {segment['LEN_SEC']:.3f} miles"
    )


from shapely.geometry import Point

print("\n--- INVESTIGATING NEARBY ROAD RECORDS ---")

def find_nearby_roads(coordinate, label):

    point = Point(coordinate)
    search_distance = 100  # meters

    # Find records inside a small bounding box
    nearby_indexes = list(
        roads.sindex.intersection((
            point.x - search_distance,
            point.y - search_distance,
            point.x + search_distance,
            point.y + search_distance
        ))
    )

    nearby = roads.iloc[nearby_indexes].copy()

    # Calculate actual distance from each road to our endpoint
    nearby["GAP_METERS"] = nearby.geometry.distance(point)

    # Remove the route we are currently investigating
    nearby = nearby[
        (nearby["RIA_RTE_ID"] != "IH0010-KG") &
        (nearby["GAP_METERS"] <= search_distance)
    ]

    nearby = nearby.sort_values("GAP_METERS")

    print(f"\n--- {label} ---")
    print("Nearby road records:", len(nearby))

    print(
        nearby[
            ["HWY", "RIA_RTE_ID", "CITY", "FRM_DFO",
             "TO_DFO", "GAP_METERS"]
        ].head(10).to_string(index=True)
    )


# Investigate both sides of the gap
find_nearby_roads(
    (-10965049.918002326, 3430388.54520145),
    "END OF RECORD 88321"
)

find_nearby_roads(
    (-10966658.21437089, 3426168.669129317),
    "START OF RECORD 88413"
)


from shapely.geometry import Point

print("\n--- CANDIDATE ROAD CONNECTION ANALYSIS ---")

candidates = [
    {
        "label": "END OF I-10 RECORD 88321",
        "coordinate": (-10965049.918002326, 3430388.54520145),
        "records": [104250, 93560]
    },
    {
        "label": "START OF I-10 RECORD 88413",
        "coordinate": (-10966658.21437089, 3426168.669129317),
        "records": [231548]
    }
]

for candidate in candidates:

    point = Point(candidate["coordinate"])

    print(f"\n--- {candidate['label']} ---")

    for record_id in candidate["records"]:

        road = roads.loc[record_id]
        geometry = road.geometry

        closest_point = geometry.interpolate(
            geometry.project(point)
        )

        coordinates = list(geometry.coords) if geometry.geom_type == "LineString" else None

        print(f"\nRecord: {record_id}")
        print("Highway:", road["HWY"])
        print("Route ID:", road["RIA_RTE_ID"])
        print("Distance to road:", round(point.distance(geometry), 4), "meters")

        if coordinates:
            start = Point(coordinates[0])
            end = Point(coordinates[-1])

            print("Distance to road START:", round(point.distance(start), 3), "meters")
            print("Distance to road END:", round(point.distance(end), 3), "meters")

        print("Closest point on road:", closest_point.coords[0])


print("\n--- ALL I-10 RECORDS AROUND THE GAP ---")

i10_area = roads[
    (roads["HWY"] == "IH0010") &
    (roads["FRM_DFO"] <= 573.2) &
    (roads["TO_DFO"] >= 569.9)
].copy()

i10_area = i10_area.sort_values("FRM_DFO")

print("I-10 records found:", len(i10_area))

print(
    i10_area[
        [
            "REC",
            "RIA_RTE_ID",
            "FRM_DFO",
            "TO_DFO",
            "LEN_SEC",
            "NUM_LANES"
        ]
    ].to_string(index=True)
)


from shapely.geometry import LineString

print("\n--- ROAD COVERAGE BETWEEN I-10 GAP ENDPOINTS ---")

gap_line = LineString([
    (-10965049.918002326, 3430388.54520145),
    (-10966658.21437089, 3426168.669129317)
])

# Create a 100-meter search area around the straight line
search_area = gap_line.buffer(100)

# Find roads that intersect the search area
candidate_indexes = list(
    roads.sindex.intersection(search_area.bounds)
)

candidates = roads.iloc[candidate_indexes].copy()

# Keep roads that actually intersect the search area
candidates = candidates[
    candidates.geometry.intersects(search_area)
].copy()

# Remove the original I-10 route
candidates = candidates[
    candidates["RIA_RTE_ID"] != "IH0010-KG"
]

# Calculate distance to the straight line between endpoints
candidates["GAP_DISTANCE"] = (
    candidates.geometry.distance(gap_line)
)

print("Nearby road records:", len(candidates))

print(
    candidates[
        [
            "HWY",
            "RIA_RTE_ID",
            "CITY",
            "FRM_DFO",
            "TO_DFO",
            "LEN_SEC",
            "GAP_DISTANCE"
        ]
    ]
    .sort_values("GAP_DISTANCE")
    .head(30)
    .to_string(index=True)
)


print("\n--- ROAD RECORD CATEGORY SUMMARY ---")

print("\nRecords by highway:")
print(
    candidates["HWY"]
    .fillna("NO HWY VALUE")
    .value_counts()
    .head(20)
)

print("\nRecords by route identifier:")
print(
    candidates["RIA_RTE_ID"]
    .value_counts()
    .head(25)
)

print("\nRecords with missing highway names:")
missing_hwy = candidates[candidates["HWY"].isna()]

print("Count:", len(missing_hwy))

print(
    missing_hwy[
        ["RIA_RTE_ID", "CITY", "FRM_DFO", "TO_DFO", "LEN_SEC"]
    ]
    .head(20)
    .to_string(index=True)
)


print("\n--- UNNAMED ROAD ROUTE INVESTIGATION ---")

missing_hwy = candidates[candidates["HWY"].isna()].copy()

route_summary = (
    missing_hwy
    .groupby("RIA_RTE_ID")
    .agg(
        sections=("RIA_RTE_ID", "count"),
        first_dfo=("FRM_DFO", "min"),
        last_dfo=("TO_DFO", "max"),
        total_length=("LEN_SEC", "sum")
    )
    .sort_values("sections", ascending=False)
)

print(route_summary.head(20).to_string())



print("\n--- ROUTE 259568 INVESTIGATION ---")

test_route = missing_hwy[
    missing_hwy["RIA_RTE_ID"] == "259568"
].copy()

test_route = test_route.sort_values("FRM_DFO")

for record_id, segment in test_route.iterrows():

    print(f"\nRecord: {record_id}")
    print("From DFO:", segment["FRM_DFO"])
    print("To DFO:", segment["TO_DFO"])
    print("Length:", segment["LEN_SEC"])

    print("Geometry type:", segment.geometry.geom_type)

    coordinates = list(segment.geometry.coords)

    print("Start:", coordinates[0])
    print("End:", coordinates[-1])