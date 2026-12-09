from math import inf
import heapq
from utils import Drone


class PathFinding:
    def __init__(self, graph):
        self.graph = graph
        self.paths = []

    def find_zone(self, zone: str) -> Drone | None:
        g = iter(self.graph)
        for _ in range(len(self.graph)):
            z = next(g)
            if z.name.lower() == zone.lower():
                return z
        print("No start hub found")

    def resolve(self):
        start = self.find_zone("start")
        end = self.find_zone("end")

        best = {
            zone: []
            for zone in self.graph
        }

        queue = [(0, 0, [start])]
        counter = 0

        while queue:
            dist, _, path = heapq.heappop(queue)
            current = path[-1]

            if len(best[current]) >= 2:
                if dist > best[current][1][0]:
                    continue

            if len(best[current]) < 2:
                best[current].append((dist, path))
            elif not any(p == path for _, p in best[current]):
                if dist < best[current][1][0]:
                    best[current][1] = (dist, path)
                else:
                    continue
            else:
                continue

            best[current].sort(key=lambda x: x[0])

            if current == end:
                continue

            for neighbor in self.graph[current]:
                if neighbor in path:
                    continue

                cost = 2 if neighbor.type == "restricted" else 1
                new_dist = dist + cost

                counter += 1
                heapq.heappush(
                    queue,
                    (new_dist, counter, path + [neighbor])
                )

        self.paths = [
            path
            for _, path in best[end]
        ]

        return self.paths