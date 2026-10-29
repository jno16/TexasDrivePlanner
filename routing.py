import heapq
from importlib.resources import path

def shortest_path(graph, start, destination):
    #store best known distance
    distances = {start: 0}
    previous = {}
    priority_queue = [(0, start)]  # (distance so far, current city)
    if start == destination:
        return [start], 0

    while priority_queue:
        current_distance, current_city = heapq.heappop(priority_queue)

        #skip outdated entry
        if current_distance > distances.get(current_city, float('inf')):
            continue
        #stop when reach destination
        if current_city == destination:
            break

        for neighbor, road_distance in graph.get(current_city, []):
            new_distance = current_distance + road_distance

            #update if found shorter path
            if new_distance < distances.get(neighbor, float('inf')):
                distances[neighbor] = new_distance
                previous[neighbor] = current_city

                heapq.heappush(
                    priority_queue, (new_distance, neighbor)
                )
        #id never reach destination, return None
        if destination not in distances:
            return None, float('inf')

        #redoes route by wokring backways
        path = []
        current_city = destination

        while current_city != start:
            path.append(current_city)
            current_city = previous[current_city]

        path.append(start)
        path.reverse()

        return path, distances[destination]
        