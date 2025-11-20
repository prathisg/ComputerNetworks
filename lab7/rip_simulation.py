# rip_simulation.py

import networkx as nx
import copy
import time

INFINITY = 10**9

class Router:
    def __init__(self, name):
        self.name = name
        # distance vector: dest -> cost
        self.dist = {}
        # next hop: dest -> neighbor (None if self)
        self.next_hop = {}

    def initialize(self, all_nodes, neighbors_cost):
        """
        all_nodes: list of node names in the network
        neighbors_cost: dict neighbor->cost for direct neighbors (cost of link)
        """
        for n in all_nodes:
            self.dist[n] = INFINITY
            self.next_hop[n] = None
        # distance to self = 0
        self.dist[self.name] = 0
        self.next_hop[self.name] = self.name

        # populate direct neighbors
        for nb, cost in neighbors_cost.items():
            # neighbor is directly reachable with cost
            self.dist[nb] = cost
            self.next_hop[nb] = nb

    def get_distance_vector(self):
        # Return a shallow copy of distance vector (dest -> cost)
        return dict(self.dist)

    def update_from_neighbor(self, neighbor_name, neighbor_vector, link_cost):
        """
        neighbor_vector: dict dest -> cost at neighbor
        link_cost: cost of R -> neighbor link
        Returns True if this router's routing table changed
        """
        changed = False
        # For each destination D known by neighbor
        for dest, nb_cost_to_dest in neighbor_vector.items():
            # skip if neighbor doesn't know route (effectively INFINITY)
            if nb_cost_to_dest >= INFINITY:
                continue
            proposed_cost = link_cost + nb_cost_to_dest
            # bellman-ford relaxation
            if proposed_cost < self.dist.get(dest, INFINITY):
                self.dist[dest] = proposed_cost
                # next hop to reach dest is via neighbor_name
                self.next_hop[dest] = neighbor_name
                changed = True
        return changed

    def pretty_table(self):
        lines = []
        lines.append(f"Router {self.name} routing table:")
        lines.append(f"{'Destination':12} {'Cost':6} {'NextHop':8}")
        for dest in sorted(self.dist.keys()):
            cost = self.dist[dest]
            cost_str = str(cost) if cost < INFINITY else "inf"
            nh = self.next_hop[dest] if self.next_hop[dest] is not None else "-"
            lines.append(f"{dest:12} {cost_str:6} {nh:8}")
        return "\n".join(lines)

def build_topology(edges):
    """
    edges: list of tuples (u, v, cost)
    Returns networkx Graph
    """
    G = nx.Graph()
    for u, v, cost in edges:
        G.add_edge(u, v, weight=cost)
    return G

def simulate_rip(graph, max_rounds=50, verbose=True, sleep=0.0):
    """
    graph: networkx graph with nodes as router names and 'weight' attribute on edges.
    Returns dict router_name -> Router object after convergence.
    """
    nodes = list(graph.nodes())
    # create routers
    routers = {n: Router(n) for n in nodes}
    # initialize routers with knowledge of direct neighbors
    for n in nodes:
        neighbors = dict()
        for nb in graph.neighbors(n):
            neighbors[nb] = graph[n][nb].get('weight', 1)
        routers[n].initialize(nodes, neighbors)

    if verbose:
        print("Initial routing tables (only self and direct neighbors known):\n")
        for n in nodes:
            print(routers[n].pretty_table())
            print("-" * 40)

    # Simulation rounds
    for r in range(1, max_rounds + 1):
        if verbose:
            print(f"\n--- Round {r} ---")
        # Each router sends its vector to neighbors.
        # To simulate synchronous rounds, first gather all vectors (snapshot)
        snapshot = {n: routers[n].get_distance_vector() for n in nodes}

        any_change = False
        # Process updates: each router processes all neighbor vectors
        for n in nodes:
            # for each neighbor of n
            for nb in graph.neighbors(n):
                link_cost = graph[n][nb].get('weight', 1)
                neighbor_vector = snapshot[nb]
                changed = routers[n].update_from_neighbor(nb, neighbor_vector, link_cost)
                any_change = any_change or changed

        if verbose:
            for n in nodes:
                print(routers[n].pretty_table())
                print("-" * 40)
            if not any_change:
                print(f"No changes in round {r} -> Converged.")
            else:
                print(f"Changes occurred in round {r}.")
        # optional pause to watch rounds (set sleep >0 if desired)
        if sleep > 0:
            time.sleep(sleep)
        if not any_change:
            break
    else:
        if verbose:
            print(f"Reached max rounds ({max_rounds}) without full convergence.")

    return routers

def example_topology_and_run():
    """
    Build an example topology and run simulation.
    We'll build a small graph of 5 routers:
        A --1-- B --1-- C
         \            /
          3          1
           \        /
             D --1-- E
    Edges listed below with costs.
    """
    edges = [
        ("A", "B", 1),
        ("B", "C", 1),
        ("C", "E", 1),
        ("E", "D", 1),
        ("A", "D", 3)
    ]
    G = build_topology(edges)
    routers = simulate_rip(G, max_rounds=20, verbose=True)
    return routers

if __name__ == "__main__":
    example_topology_and_run()
