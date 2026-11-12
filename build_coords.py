import csv
from pathlib import Path

project_folder = Path(__file__).parent
gaz_file = project_folder / "data" / "raw" / "2026_Gaz_place_national.txt"
cities_file = project_folder / "data" / "cities.csv"
output_file = project_folder / "data" / "city_coords.csv"

#step 1: read the Census file, keep only Texas, remember each place's lat/lon
coords = {}
with open(gaz_file, newline="", encoding="latin1") as file:
    reader = csv.DictReader(file, delimiter="|")
    for row in reader:
        if row["USPS"].strip() != "TX":
            continue
        geoid = row["GEOID"].strip()
        coords[geoid] = (float(row["INTPTLAT"]), float(row["INTPTLONG"]))

#step 2: go through our cities, keep the ones with 5,000+ people,
#and attach the coordinates we just stored
rows = []
with open(cities_file, newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for city in reader:
        population = int(city["population"])
        if population < 5000:
            continue

        geoid = "48" + city["census_place_id"]   # 48 = Texas
        if geoid not in coords:
            print("No coordinates found for", city["city_name"])
            continue

        lat, lon = coords[geoid]
        rows.append({
            "city_id": city["city_id"],
            "city_name": city["city_name"],
            "population": population,
            "latitude": lat,
            "longitude": lon,
        })

#step 3: save the result
with open(output_file, "w", newline="", encoding="utf-8") as file:
    fieldnames = ["city_id", "city_name", "population", "latitude", "longitude"]
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Saved {len(rows)} cities with coordinates to {output_file}")