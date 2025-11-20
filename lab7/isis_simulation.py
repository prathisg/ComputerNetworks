# isis_simulation.py
"""
IS-IS (Intermediate System to Intermediate System) simulation
Author: ChatGPT
Run: python3 isis_simulation.py
Requires: networkx
"""

import networkx as nx
import heapq
from collections import deque

class LSP:
    """Link-State PDU: advertises neighbors and link costs."""
    def __init__(self, system_id, neighbors):
        self.system_id = system_id
        self.neighbors = dict(neighbors)  # {neighbor: cost}

    def key(self):
        # Unique key based on origin and neighbor set
        return (self.system_id, frozenset(self.neighbors.items()))

    def __repr__(self):
        return f"LSP({self.system_id}: {self.neighbors})"

class ISISRouter:
    """Single-level IS-IS router (Level-1)."""
    def __init__(self, system_id):
        self.system_id = system_id
        self.neighbors = {}  # neighbor -> cost
        self.lsdb = {}       # key -> LSP
        self.queue = deque() # LSPs to flood

    def originate_lsp(self):
        lsp = LSP(self.system_id, self.neighbors)
        k = lsp.key()
        if k not in self.lsdb:
            self.lsdb[k] = lsp
            self.queue.append(lsp)

    def receive_lsp(self, lsp):
        k = lsp.key()
        if k not in self.lsdb:
            self.lsdb[k] = lsp
            self.queue.append(lsp)
            return True
        return False

    def pop_flood(self):
        if self.queue:
            return self.queue.popleft()
        return None

    def build_topology(self):
        """Reconstruct graph from LSDB."""
        G = nx.Graph()
        for (_, _), lsp in self.lsdb.items():
            u = lsp.system_id
            for v, w in lsp.neighbors.items():
                G.add_edge(u, v, weight=w)
        return G

    def run_spf(self):
        """Shortest Path First (Dijkstra)."""
        G = self.build_topology()
        dist = {n: float('inf') for n in G.nodes()}
        prev = {n: None for n in G.nodes()}
        dist[self.system_id] = 0
        pq = [(0, self.system_id)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v in G.neighbors(u):
                nd = d + G[u][v]['weight']
                if nd < dist[v]:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
        # Next-hop extraction
        routing = {}
        for dest in sorted(G.nodes()):
            if dest == self.system_id:
                routing[dest] = (0, self.system_id)
                continue
            if dist[dest] == float('inf'):
                routing[dest] = (None, None)
                continue
            # Trace back to find next hop
            cur, pred = dest, prev[dest]
            while pred and pred != self.system_id:
                cur, pred = pred, prev[cur]
            routing[dest] = (dist[dest], cur)
        return routing

    def print_table(self):
        rt = self.run_spf()
        lines = [f"IS-IS Routing Table for {self.system_id}:"]
        lines.append(f"{'Destination':12} {'Cost':6} {'NextHop':8}")
        for dest, (cost, nh) in rt.items():
            cost_str = str(cost) if cost is not None else "inf"
            nh_str = nh if nh else "-"
            lines.append(f"{dest:12} {cost_str:6} {nh_str:8}")
        return "\n".join(lines)

def build_topology(edges):
    G = nx.Graph()
    for u, v, w in edges:
        G.add_edge(u, v, weight=w)
    return G

def flood_lsps(routers, graph, max_rounds=10, verbose=True):
    for r in range(1, max_rounds + 1):
        if verbose:
            print(f"\n--- Flood Round {r} ---")
        any_new = False
        forwarded = {n: [] for n in routers}
        # send out queued LSPs
        for n in routers:
            router = routers[n]
            while True:
                lsp = router.pop_flood()
                if not lsp:
                    break
                for nb in graph.neighbors(n):
                    forwarded[nb].append(lsp)
        # receive
        for nb in routers:
            for lsp in forwarded[nb]:
                if routers[nb].receive_lsp(lsp):
                    any_new = True
        if verbose:
            for n in routers:
                print(f"{n}: LSDB size = {len(routers[n].lsdb)}")
        if not any_new:
            print(f"Converged after round {r}.")
            break
    return routers

def example_topology_and_run():
    """
    Example topology:
        A --2-- B --3-- C
         \            /
          \--1-- D --2/
    """
    edges = [
        ("A", "B", 2),
        ("B", "C", 3),
        ("A", "D", 1),
        ("D", "C", 2)
    ]
    G = build_topology(edges)
    routers = {n: ISISRouter(n) for n in G.nodes()}
    # initialize neighbors
    for n in G.nodes():
        for nb in G.neighbors(n):
            routers[n].neighbors[nb] = G[n][nb]['weight']
        routers[n].originate_lsp()

    routers = flood_lsps(routers, G, verbose=True)

    print("\n--- Final Routing Tables ---\n")
    for n in sorted(routers):
        print(routers[n].print_table())
        print("-" * 50)
    return routers

if __name__ == "__main__":
    example_topology_and_run()
