from routing_dijkstra import shortest_path

def plan_trips(trips, graph, city_names):
    #store results
    results = []

    for trip in trips:
        trip_id = trip["trip_id"]
        origin = trip["origin"]
        destination = trip["destination"]
        priority = trip["priority"]

        #find the shortest path for each trip
        path, distance = shortest_path(graph, origin, destination)
        

        if path is None:
            route_text = "No route found."
            distance_text = "N/A"
        else:
            route_names = [city_names[city_id] for city_id in path]
            route_text = " -> ".join(route_names)
            distance_text = f"{distance:.1f} miles"

        #save delivery result
        results.append({
            "trip_id": trip_id,
            "priority": priority,
            "route": route_text,
            "distance": distance_text
        })
    return results