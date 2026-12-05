# MADE WITH MAJORITY CLAUDE AI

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
