from utils import *
from shortest_path import PathFinding


class Simulation:
    def __init__(self, graph: Graph):
        self.graph = graph
        self.path_finding = PathFinding(self.graph)

    def run(self):
        for drone in self.graph.drone:
            print(f"drone {drone.id}", end=" ")
            self.path_finding.resolve()
            print([x.name for x in self.path_finding.get_shortest_path()])