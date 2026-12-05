INFINITY = float('inf')

def shortest_path(graph, start, destination):
    #keep fixing every roads distance till nothing imporves
    if start == destination:
        return [start], 0
    if start not in graph or destination not in graph:
        return None, INFINITY

    distance = {city: INFINITY for city in graph}
    distance[start] = 0
    previous = {}

    for _ in range(len(graph) - 1):
        improved = False

        for city, roads in graph.items():
            distance_to_city = distance[city]
            if distance_to_city == INFINITY:
                continue
            for neighbor, road_distance in roads:
                if distance_to_city + road_distance < distance[neighbor]:
                    distance[neighbor] = distance_to_city + road_distance
                    previous[neighbor] = city
                    improved = True
        if not improved:
            break

    path = []
    current_city = destination
    while current_city != start:
        path.append(current_city)
        current_city = previous[current_city]
    path.append(start)
    path.reverse()
    return path, distance[destination]