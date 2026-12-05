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
    
    print("\nRoad Connnnections: First Five Only")
    for road in roads[:5]:  #displays only the first 5 roads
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
