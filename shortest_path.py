"""Dijkstra-like path finding for the Fly-in graph."""

from utils import Graph, GraphError, Zone
from math import inf


class PathFinding:
    """Find candidate paths between the graph's start and end zones."""

    def __init__(self, graph: Graph):
        """Initialize path-finding state for a graph."""
        self.graph = graph.representation()
        self.start_name = graph.parsed_map["start"]
        self.end_name = graph.parsed_map["end"]
        self.visited: list[tuple[Zone, int]] = []
        self.not_visited: list[tuple[Zone, int]] = [
            (z, r) for z in self.graph.keys() for r in (0, 1)
        ]

    def get_path(self, state: tuple[Zone, int] | None) -> list[Zone]:
        """Reconstruct a path from a destination state."""
        path = []
        while state:
            zone, rank = state
            path.append(zone)
            state = zone.prev[rank]
        return list(reversed(path))

    def get_paths(self) -> list[tuple[int, list[Zone]]]:
        """Return all finite candidate paths to the end zone."""
        goal = self.find_zone(self.end_name)
        return [
            (int(goal.dist[r]), self.get_path((goal, r)))
            for r in (0, 1)
            if goal.dist[r] != inf
        ]

    def find_zone(self, zone: str) -> Zone:
        """Find a zone by name, ignoring letter case."""
        for z in self.graph:
            if z.name.lower() == zone.lower():
                return z
        raise GraphError(f"No {zone} hub found")

    def relax(self, z: Zone, new_dist: float,
              origin: tuple[Zone, int]) -> None:
        """Relax a zone state's first or second distance rank."""
        if new_dist < z.dist[0]:
            z.dist[1], z.prev[1] = z.dist[0], z.prev[0]
            z.dist[0], z.prev[0] = new_dist, origin
        elif z.dist[0] <= new_dist < z.dist[1]:
            z.dist[1], z.prev[1] = new_dist, origin

    def resolve(self) -> None:
        """Resolve candidate paths from the start zone."""
        start = self.find_zone(self.start_name)
        start.dist[0] = 0
        current = (start, 0)
        while self.not_visited:
            zone, rank = current
            self.visited.append(current)
            self.not_visited.remove(current)
            path = self.get_path(current)
            for z in self.graph[zone]:
                if z in path:
                    continue
                s = 2 if z.type == "restricted" else 1
                self.relax(z, s + zone.dist[rank], current)
            if not self.not_visited:
                break
            current = min(
                self.not_visited,
                key=lambda st: (st[0].dist[st[1]], st[0].priority)
            )
            if current[0].dist[current[1]] == inf:
                break
