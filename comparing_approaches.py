import random
import time
from pathlib import Path

from data_loader import load_data
from graph import build_graph
import routing_dijkstra
import routing_floyd
import routing_bellman

RANDOM_PAIRS = 200

project_folder = Path(__file__).parent
city_names, qualifying, roads, trips = load_data(project_folder)
graph = build_graph(roads)

approaches = {
    "Dijkstra": routing_dijkstra,
    "Floyd-Warshall": routing_floyd,
    "Bellman-Ford": routing_bellman,
}

#the 12 planned trips, plus random city pairs for a fairer test
pairs = [(t["origin"], t["destination"]) for t in trips]
chooser = random.Random(42)            
city_ids = [city["city_id"] for city in qualifying]
while len(pairs) < len(trips) + RANDOM_PAIRS:
    a, b = chooser.sample(city_ids, 2)
    pairs.append((a, b))

answers = {}
print(f"{len(pairs)} routes per approach ({len(trips)} trips + {RANDOM_PAIRS} random pairs)\n")
print(f"{'Approach':16}{'setup (s)':>12}{'per route (ms)':>17}{'total (s)':>12}")

for name, approach in approaches.items():
    # setup = first call
    start_time = time.perf_counter()
    approach.shortest_path(graph, pairs[0][0], pairs[0][1])
    setup = time.perf_counter() - start_time

    start_time = time.perf_counter()
    answers[name] = [approach.shortest_path(graph, a, b) for a, b in pairs]
    total = time.perf_counter() - start_time

    print(f"{name:16}{setup:12.4f}{total / len(pairs) * 1000:17.4f}{total:12.4f}")

mismatches = 0
for number in range(len(pairs)):
    distances = [answers[name][number][1] for name in approaches]
    if max(distances) - min(distances) > 0.001:
        mismatches += 1
print(f"\nPairs where the approaches disagree: {mismatches} of {len(pairs)}")