from graph import build_graph
from routing_dijkstra import shortest_path

roads = [
    {"start": "A", "end": "B", "distance": 10},
    {"start": "B", "end": "C", "distance": 10},
    {"start": "C", "end": "D", "distance": 10},
    {"start": "A", "end": "D", "distance": 50},
]

graph = build_graph(roads)
print(shortest_path(graph, "A", "D"))