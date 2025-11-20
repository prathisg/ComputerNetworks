
import networkx as nx
import heapq
from collections import deque
import time
import matplotlib.pyplot as plt


# ------------------------------
# Link-State Advertisement (LSA)
# ------------------------------
class LSA:
    def __init__(self, origin, neighbors):
        self.origin = origin
        self.neigh_dict = dict(neighbors)
        self._setrepr = frozenset((n, self.neigh_dict[n]) for n in sorted(self.neigh_dict.keys()))

    def key(self):
        return (self.origin, self._setrepr)

    def __repr__(self):
        return f"LSA({self.origin} -> {self.neigh_dict})"


# ------------------------------
# Router Class (OSPF Node)
# ------------------------------
class Router:
    def __init__(self, name):
        self.name = name
        self.local_adj = {}       # direct neighbors
        self.lsdb = {}            # link-state database
        self.forward_queue = deque()  # LSAs to forward

    # Step 1: Originate own LSA
    def originate_lsa(self):
        lsa = LSA(self.name, self.local_adj)
        k = lsa.key()
        if k not in self.lsdb:
            self.lsdb[k] = lsa
            self.forward_queue.append(lsa)

    # Step 2: Receive an LSA
    def receive_lsa(self, lsa):
        k = lsa.key()
        if k not in self.lsdb:
            self.lsdb[k] = lsa
            self.forward_queue.append(lsa)
            return True
        return False

    # Step 3: Build the network graph from all LSAs
    def build_graph_from_lsdb(self):
        G = nx.Graph()
        for (_, _), lsa in self.lsdb.items():
            u = lsa.origin
            G.add_node(u)
            for v, cost in lsa.neigh_dict.items():
                G.add_edge(u, v, weight=cost)
        return G

    # Step 4: Run Dijkstra
    def compute_routing_table(self):
        G = self.build_graph_from_lsdb()
        dist = {n: float('inf') for n in G.nodes()}
        prev = {n: None for n in G.nodes()}
        dist[self.name] = 0
        pq = [(0, self.name)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v in G.neighbors(u):
                w = G[u][v]['weight']
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))

        # Build final routing table
        routing = {}
        for dest in sorted(G.nodes()):
            if dist[dest] == float('inf'):
                routing[dest] = (None, None)
                continue
            if dest == self.name:
                routing[dest] = (0, self.name)
                continue
            cur = dest
            while prev[cur] != self.name:
                cur = prev[cur]
            routing[dest] = (dist[dest], cur)
        return routing

    def pretty_routing_table(self):
        rt = self.compute_routing_table()
        lines = []
        lines.append(f"Router {self.name} routing table (Dijkstra):")
        lines.append(f"{'Destination':12} {'Cost':6} {'NextHop':8}")
        for dest, (cost, nh) in rt.items():
            cost_str = str(cost) if cost is not None else "inf"
            nh_str = nh if nh is not None else "-"
            lines.append(f"{dest:12} {cost_str:6} {nh_str:8}")
        return "\n".join(lines)


# ------------------------------
# Helper functions
# ------------------------------
def build_initial_routers(graph):
    routers = {}
    for n in graph.nodes():
        r = Router(n)
        for nb in graph.neighbors(n):
            r.local_adj[nb] = graph[n][nb]['weight']
        routers[n] = r
    for r in routers.values():
        r.originate_lsa()
    return routers


def flood_lsas(routers, graph, max_rounds=10, verbose=True):
    nodes = list(routers.keys())
    for r in range(1, max_rounds + 1):
        if verbose:
            print(f"\n--- Flood Round {r} ---")
        any_new = False
        forwarded = {n: [] for n in nodes}

        # Step 1: Forward LSAs
        for n in nodes:
            router = routers[n]
            while router.forward_queue:
                lsa = router.forward_queue.popleft()
                for nb in graph.neighbors(n):
                    forwarded[nb].append(lsa)

        # Step 2: Receive LSAs
        for nb in nodes:
            for lsa in forwarded[nb]:
                received_new = routers[nb].receive_lsa(lsa)
                if received_new:
                    any_new = True

        if verbose:
            for n in nodes:
                print(f"{n}: LSDB size = {len(routers[n].lsdb)}")

        if not any_new:
            if verbose:
                print(f"No new LSAs in round {r} -> LSDBs converged.")
            break
        time.sleep(0.3)
    return routers


# ------------------------------
# Main Simulation (Example)
# ------------------------------
def example_topology_and_run():
    """
    Example topology:
        A --1-- B --2-- C
        |       \
        4        3
        |         \
        D --1-- E
    """

    edges = [
        ("A", "B", 1),
        ("B", "C", 2),
        ("A", "D", 4),
        ("D", "E", 1),
        ("B", "E", 3)
    ]

    # Step 1: Build Graph
    G = nx.Graph()
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)

    # Optional: visualize topology
    pos = nx.spring_layout(G, seed=7)
    edge_labels = nx.get_edge_attributes(G, 'weight')
    nx.draw(G, pos, with_labels=True, node_color='lightblue', node_size=1200, font_size=10, font_weight='bold')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
    plt.title("OSPF Network Topology")
    plt.show()

    # Step 2: Build routers & flood LSAs
    routers = build_initial_routers(G)
    routers = flood_lsas(routers, G, max_rounds=10, verbose=True)

    # Step 3: Compute and display routing tables
    print("\n--- Final Routing Tables ---\n")
    for n in sorted(routers.keys()):
        print(routers[n].pretty_routing_table())
        print("-" * 50)


if __name__ == "__main__":
    example_topology_and_run()
