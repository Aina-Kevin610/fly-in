from typing import Any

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

    def find_zone(self, zone: str) -> Zone:
        g= iter(self.graph)
        for _ in range(len(self.graph)):
            z = next(g)
            if z.name.lower() == zone.lower():
                return z
        print("No start hub found")


    def resolve(self) -> None:
        current = self.find_zone("start")
        priority_score = {zone: inf for zone in self.graph}
        current.dist = 0
        priority_score[current] = 0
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
                s = 2 if z.type == "restricted" else 1
                new_dist = s + current.dist
                new_priority_score = priority_score[current] - (1 if z.priority == 0 else 0)
                if (new_dist, new_priority_score) < (z.dist, priority_score[z]):
                    z.dist = new_dist
                    priority_score[z] = new_priority_score
                    z.prev = current
            if self.not_visited:
                current = min(
                    self.not_visited,
                    key=lambda z: (z.dist, priority_score[z])
                )
