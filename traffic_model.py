import networkx as nx


class TrafficNetwork:

    def __init__(self):
        self.scenario_name = ""
        self.zone_type = ""
        self.graph = nx.Graph()
        self.num_intersections = 0
        self.intersection_names = {}
        self.vehicle_counts = {}
        self.local_weights = {}
        self.interaction_weights = {}
        self.emergency_path = []
        self.emergency_penalty = 0.0

    @classmethod
    def default_network(cls):
        network = cls()
        network.scenario_name = "Emergency corridor signal planning"
        network.zone_type = "Hospital Corridor"
        network.num_intersections = 4

        positions = {0: (0, 1), 1: (1, 1), 2: (0, 0), 3: (1, 0)}
        network.intersection_names = {
            0: "City Hospital Junction",
            1: "Market Square",
            2: "Fire Station Road",
            3: "School Crossing",
        }
        for node, pos in positions.items():
            network.graph.add_node(
                node,
                pos=pos,
                name=network.intersection_names[node],
            )

        network.vehicle_counts = {
            0: {"ns": 35, "ew": 60},
            1: {"ns": 55, "ew": 30},
            2: {"ns": 45, "ew": 45},
            3: {"ns": 25, "ew": 55},
        }

        network.local_weights = {
            0:  0.5,
            1: -0.3,
            2:  0.0,
            3:  0.4,
        }

        network.interaction_weights = {
            (0, 1): 0.8,
            (0, 2): 0.5,
            (1, 3): 0.6,
            (2, 3): 0.7,
        }

        for (i, j), w in network.interaction_weights.items():
            network.graph.add_edge(i, j, weight=w)

        network.emergency_path = [2, 0]
        network.emergency_penalty = 2.0

        return network

    @classmethod
    def from_constraints(
        cls,
        zone_type,
        vehicle_counts,
        emergency_path=None,
        emergency_penalty=None,
    ):
        network = cls.default_network()
        network.scenario_name = f"{zone_type} smart signal planning"
        network.zone_type = zone_type
        network.vehicle_counts = vehicle_counts

        zone_profiles = {
            "Hospital Corridor": {"coupling": 1.15, "penalty": 2.5},
            "Market Zone": {"coupling": 1.25, "penalty": 1.8},
            "School Zone": {"coupling": 1.05, "penalty": 2.2},
            "Residential Zone": {"coupling": 0.9, "penalty": 1.5},
        }
        profile = zone_profiles.get(zone_type, zone_profiles["Hospital Corridor"])

        max_total = max(
            1,
            max(counts["ns"] + counts["ew"] for counts in vehicle_counts.values()),
        )

        network.local_weights = {}
        for intersection, counts in vehicle_counts.items():
            ns_count = counts["ns"]
            ew_count = counts["ew"]
            network.local_weights[intersection] = round((ew_count - ns_count) / max_total, 2)

        base_edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
        network.interaction_weights = {}
        network.graph.remove_edges_from(list(network.graph.edges()))
        for i, j in base_edges:
            total_i = vehicle_counts[i]["ns"] + vehicle_counts[i]["ew"]
            total_j = vehicle_counts[j]["ns"] + vehicle_counts[j]["ew"]
            congestion = (total_i + total_j) / (2 * max_total)
            weight = round(profile["coupling"] * (0.35 + 0.65 * congestion), 2)
            network.interaction_weights[(i, j)] = weight
            network.graph.add_edge(i, j, weight=weight)

        network.emergency_path = emergency_path or []
        network.emergency_penalty = (
            emergency_penalty if emergency_penalty is not None else profile["penalty"]
        )

        return network

    def intersection_label(self, intersection):
        return self.intersection_names.get(intersection, f"Intersection {intersection}")

    @staticmethod
    def signal_label(bit):
        return "NS green |0>" if bit == "0" else "EW green |1>"

    def describe(self):
        print("=" * 58)
        print("  SMART TRAFFIC SIGNAL SCENARIO")
        print("=" * 58)
        print(f"  Use case       : {self.scenario_name}")
        print(f"  Zone type      : {self.zone_type}")
        print(f"  Intersections : {self.num_intersections}")
        print(f"  Roads (edges) : {list(self.interaction_weights.keys())}")
        print()
        print("  Intersections")
        print("  " + "-" * 13)
        for i in range(self.num_intersections):
            print(f"    {i}: {self.intersection_label(i)}")
        print()
        print("  Vehicle counts")
        print("  " + "-" * 14)
        for i, counts in self.vehicle_counts.items():
            print(
                f"    {i} {self.intersection_label(i)} : "
                f"NS={counts['ns']}  EW={counts['ew']}"
            )
        print()
        print("  Local demand weights  h_i")
        print("  " + "-" * 28)
        for i, h in self.local_weights.items():
            demand = "EW demand" if h > 0 else ("NS demand" if h < 0 else "balanced")
            print(f"    {i} {self.intersection_label(i)} : h = {h:+.2f} ({demand})")
        print()
        print("  Interaction weights  J_ij")
        print("  " + "-" * 29)
        for (i, j), J in self.interaction_weights.items():
            mode = "prefer opposite" if J > 0 else "prefer same"
            print(f"    Road ({i},{j}) :  J = {J:+.2f}  ({mode})")
        print()
        if self.emergency_path:
            path_names = " -> ".join(
                self.intersection_label(i) for i in self.emergency_path
            )
            print(f"  Emergency vehicle path : {self.emergency_path}")
            print(f"  Route in city map      : {path_names}")
            print(f"  Emergency penalty (L)  : {self.emergency_penalty}")
            print(f"  Required signal        : NS green |0>")
        else:
            print("  No emergency vehicle active.")
        print("=" * 58)
