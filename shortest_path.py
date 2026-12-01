from utils import Graph, Zone
from math import inf


class PathFinding:
    def __init__(self, graph: Graph):
        self.graph = graph.representation()
        self.visited = []
        self.not_visited = [x for x in self.graph.keys()]

    def resolve(self, start: Zone):
        current = start
        current.dist = 0
        while self.not_visited != []:
            print("Current:", current.name)
            print("Not visited:", [z.name for z in self.not_visited])
            print("neighbor:", [x.name for x in self.graph[current]], "\n")
            self.visited.append(current)
            self.not_visited.remove(current)
            for z in self.graph[current]:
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
                key=lambda z: z.dist
            )
        