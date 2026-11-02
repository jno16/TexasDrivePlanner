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
    with open(output_file, "W", newline="", encoding = "utf-8") as file:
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

    

