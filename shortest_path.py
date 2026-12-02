from utils import Graph, Zone, Drone
from math import inf


class PathFinding:
    def __init__(self, graph: Graph):
        self.graph = graph.representation()
        self.visited = []
        self.not_visited = [x for x in self.graph.keys()]

    def get_shortest_path(self) -> list[Zone]:
        path = []
        current = self.find_zone("goal")
        path.append(current)
        while current.prev:
            path.append(current.prev)
            current = current.prev
        return reversed(path)

    def find_zone(self, zone: str) -> Drone:
        g = iter(self.graph)
        for _ in range(len(self.graph)):
            z = next(g)
            if z.name.lower() == zone.lower():
                return z
        print("No start hub found")


    def resolve(self) -> None:
        current = self.find_zone("start")
        current.dist = 0
        while self.not_visited != []:
            # print("Current:", current.name)
            # print("Not visited:", [z.name for z in self.not_visited])
            # print("neighbor:", [x.name for x in self.graph[current]])
            # print("priority:", current.priority)
            # print("prev:", current.prev.name, "\n") if current.prev != None else print(f"None\n")
            self.visited.append(current)
            self.not_visited.remove(current)
            for z in self.graph[current]:
                if z in self.visited:
                    continue
                z.prev = current
                s = 2 if z.type == "restricted" else 1
                new_dist = s + current.dist
                if z.dist == inf:
                    if z.type == "restricted":
                        z.dist = new_dist
                    else:
                        z.dist = new_dist
                else:
                    if new_dist < z.dist:
                        z.dist = new_dist
            if self.not_visited:
                current = min(
                self.not_visited,
                key=lambda z: (z.dist, z.priority)
            )