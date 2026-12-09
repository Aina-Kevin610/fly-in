from pprint import pprint

from utils import *
from shortest_path import PathFinding


class Simulation:
    def __init__(self, graph: Graph):
        self.graph = graph
        self.finder = PathFinding(self.graph)
        self.finder.resolve()
        self.paths = self.finder.get_paths()

    def drone_fly(self, drone_id: int) -> None:
        turn = 0
        


    def run(self):
        for drone in self.graph.drone:
            self.drone_fly(drone.id)
