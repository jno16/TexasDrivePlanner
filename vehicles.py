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
    #process delivery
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