# bgp_simulation.py
"""
Simplified BGP (Path-Vector Protocol) Simulation
Author: ChatGPT
Run: python3 bgp_simulation.py
Requires: networkx
"""

import networkx as nx
import copy
import time

class BGPNode:
    def __init__(self, name):
        self.name = name
        # routing table: dest -> AS_PATH (list)
        self.routes = {name: [name]}  # knows route to itself
        # neighbors learned from topology
        self.neighbors = []

    def advertise_routes(self):
        """
        Prepare BGP UPDATE messages for all neighbors.
        Returns dict neighbor -> list of (destination, path)
        """
        updates = {}
        for nb in self.neighbors:
            advertised = []
            for dest, path in self.routes.items():
                # Do not advertise routes containing the neighbor already
                if nb in path:
                    continue
                # Prepend self to path (simulate sending path via this AS)
                advertised.append((dest, [self.name] + path))
            updates[nb] = advertised
        return updates

    def process_updates(self, incoming_updates):
        """
        incoming_updates: list of (destination, path) received from all neighbors
        Returns True if any route changed
        """
        changed = False
        for dest, new_path in incoming_updates:
            # Loop prevention: ignore routes containing self
            if self.name in new_path:
                continue
            # If new or shorter path found, update
            if (dest not in self.routes) or (len(new_path) < len(self.routes[dest])):
                self.routes[dest] = new_path
                changed = True
        return changed

    def pretty_table(self):
        lines = [f"BGP Routing Table for {self.name}:"]
        lines.append(f"{'Destination':12} {'AS_PATH'}")
        for dest in sorted(self.routes.keys()):
            path_str = " -> ".join(self.routes[dest])
            lines.append(f"{dest:12} {path_str}")
        return "\n".join(lines)


def build_topology(edges):
    """
    Build an undirected AS-level graph.
    edges = list of tuples (AS1, AS2)
    """
    G = nx.Graph()
    for u, v in edges:
        G.add_edge(u, v)
    return G


def simulate_bgp(graph, max_rounds=20, verbose=True, sleep=0.0):
    nodes = list(graph.nodes())
    routers = {n: BGPNode(n) for n in nodes}

    # Initialize neighbors
    for n in nodes:
        routers[n].neighbors = list(graph.neighbors(n))

    if verbose:
        print("Initial routes (each AS knows only itself):")
        for n in nodes:
            print(routers[n].pretty_table())
            print("-" * 40)

    # Simulation rounds
    for r in range(1, max_rounds + 1):
        if verbose:
            print(f"\n--- BGP UPDATE Round {r} ---")
        any_change = False
        # Prepare updates from all routers
        updates_out = {n: routers[n].advertise_routes() for n in nodes}

        # Deliver updates to neighbors
        for n in nodes:
            incoming = []
            for nb in graph.neighbors(n):
                incoming.extend(updates_out[nb][n])  # updates sent by neighbor to this node
            changed = routers[n].process_updates(incoming)
            any_change = any_change or changed

        if verbose:
            for n in nodes:
                print(routers[n].pretty_table())
                print("-" * 40)

        if not any_change:
            if verbose:
                print(f"No changes in round {r} → BGP converged.")
            break

        if sleep > 0:
            time.sleep(sleep)

    else:
        print(f"Reached max rounds ({max_rounds}) without full convergence.")

    return routers


def example_topology_and_run():
    """
    Example AS-level topology:
           AS1 ---- AS2 ---- AS3
             \              /
              \            /
               ---- AS4 ---
    """
    edges = [("AS1", "AS2"), ("AS2", "AS3"), ("AS3", "AS4"), ("AS4", "AS1")]
    G = build_topology(edges)

    routers = simulate_bgp(G, max_rounds=10, verbose=True)

    print("\n--- Final Routing Tables ---\n")
    for n in sorted(routers.keys()):
        print(routers[n].pretty_table())
        print("-" * 50)

    return routers


if __name__ == "__main__":
    example_topology_and_run()
