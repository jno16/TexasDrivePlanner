import contextlib
import io
import unittest
from pathlib import Path

from data_loader import load_data
from graph import build_graph
from vehicles import assign_vehicles
import routing_dijkstra
import routing_floyd
import routing_bellman

DESIGNS = {
    "Dijkstra": routing_dijkstra,
    "Floyd-Warshall": routing_floyd,
    "Bellman-Ford": routing_bellman,
}


def road(start, end, miles):
    return {"start": start, "end": end, "distance": miles}


def chain_map():
    """A-B-C-D with a long direct road A-D, plus a separate island X-Y."""
    return build_graph([
        road("A", "B", 10), road("B", "C", 10), road("C", "D", 10),
        road("A", "D", 50), road("X", "Y", 5),
    ])


class RoutingDesignTests(unittest.TestCase):
    """Every routing design must pass every one of these tests."""

    def test_multi_stop_route_beats_direct_road(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "D")
                self.assertEqual(path, ["A", "B", "C", "D"])
                self.assertEqual(miles, 30)

    def test_same_start_and_end(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                self.assertEqual(design.shortest_path(chain_map(), "A", "A"), (["A"], 0))

    def test_unreachable_city(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "Y")
                self.assertIsNone(path)
                self.assertEqual(miles, float("inf"))

    def test_unknown_city(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "A", "ZZZ")
                self.assertIsNone(path)

    def test_roads_work_both_directions(self):
        for name, design in DESIGNS.items():
            with self.subTest(design=name):
                path, miles = design.shortest_path(chain_map(), "D", "A")
                self.assertEqual(path, ["D", "C", "B", "A"])
                self.assertEqual(miles, 30)


class VehicleTests(unittest.TestCase):
    def test_high_priority_trip_is_assigned_first(self):
        graph = build_graph([road("A", "B", 10), road("B", "C", 20), road("C", "D", 30)])
        trips = [
            {"trip_id": "T1", "origin": "A", "destination": "B", "priority": "Low"},
            {"trip_id": "T2", "origin": "B", "destination": "C", "priority": "High"},
            {"trip_id": "T3", "origin": "C", "destination": "D", "priority": "Medium"},
        ]
        vehicles = assign_vehicles(trips, graph)
        first_vehicle_trips = [t["trip_id"] for t in vehicles[0]["trips"]]
        self.assertEqual(first_vehicle_trips[0], "T2")
        assigned = [t["trip_id"] for v in vehicles for t in v["trips"]]
        self.assertEqual(sorted(assigned), ["T1", "T2", "T3"])

    def test_trip_with_no_route_is_skipped(self):
        graph = chain_map()
        trips = [
            {"trip_id": "T1", "origin": "A", "destination": "D", "priority": "High"},
            {"trip_id": "T2", "origin": "A", "destination": "Y", "priority": "High"},
        ]
        with contextlib.redirect_stdout(io.StringIO()):   # hide the "skipping" message
            vehicles = assign_vehicles(trips, graph)
        assigned = [t["trip_id"] for v in vehicles for t in v["trips"]]
        self.assertEqual(assigned, ["T1"])


class RealDataTests(unittest.TestCase):
    def setUp(self):
        folder = Path(__file__).parent
        self.city_names, self.cities, self.roads, self.trips = load_data(folder)
        self.graph = build_graph(self.roads)

    def test_every_planned_trip_has_a_route(self):
        for trip in self.trips:
            path, miles = routing_dijkstra.shortest_path(self.graph, trip["origin"], trip["destination"])
            self.assertIsNotNone(path, trip["trip_id"])

    def test_all_designs_agree_on_every_trip(self):
        for trip in self.trips:
            answers = [d.shortest_path(self.graph, trip["origin"], trip["destination"])[1]
                       for d in DESIGNS.values()]
            self.assertAlmostEqual(max(answers), min(answers), places=3, msg=trip["trip_id"])


if __name__ == "__main__":
    unittest.main()