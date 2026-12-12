"""Graph structures and errors for the Fly-in simulation."""

from typing import Any
from math import inf


class GraphError(Exception):
    """Raise when graph construction or routing fails."""

    def __init__(self, *args: str):
        """Initialize a graph error."""
        super().__init__(*args)


class Drone:
    """Represent one drone."""

    def __init__(self, id: int = 0) -> None:
        """Initialize a Drone object."""
        self.id = id if id else 0
        self.x = 0
        self.y = 0


class Zone:
    """Represent one zone in the graph."""

    def __init__(self, name: str,
                 positions: tuple[int, int],
                 metadata: dict[str, str | int]
                 ) -> None:
        """Initialize a zone."""
        self.name = name
        self.x1 = positions[0]
        self.y1 = positions[1]
        self.color = metadata["color"]
        self.type = metadata["zone"]
        self.priority = 0 if self.type == "priority" else 1
        self.max_drones = metadata["max_drones"]
        self.dist = [inf, inf]
        self.prev: list[tuple["Zone", int] | None] = [None, None]


class Connection:
    """Represent one connection in the graph."""

    def __init__(self, connection_data: dict[str, Any]) -> None:
        """Initialize a connection."""
        self.start = connection_data["start"]
        self.end = connection_data["end"]
        self.max_link_capacity = connection_data["max_link_capacity"]


class Graph:
    """Represent the complete Fly-in graph."""

    def __init__(self, parsed_map: dict[str, Any]) -> None:
        """Initialize a graph from parsed map data."""
        self.parsed_map = parsed_map
        self.drone: list[Drone] = [
            Drone(id=i) for i in range(int(parsed_map["nb_drones"]))
        ]
        self.zone: list[Zone] = [Zone(
            zone["name"], (zone["x"], zone["y"]), zone["metadata"])
                                 for zone in parsed_map["hubs"]]
        self.connections: list[Connection] = [Connection(conn)
                                              for conn in
                                              parsed_map["connections"]]

    def representation(self) -> dict[Zone, list[Zone]]:
        """Build an adjacency representation and remove blocked zones."""
        adjacency_list: dict[Zone, list[Zone]] = {}
        zone_by_name: dict[str, Zone] = {
            zone.name: zone for zone in self.zone
        }

        for connection in self.connections:
            start_zone = zone_by_name.get(connection.start)
            end_zone = zone_by_name.get(connection.end)
            if start_zone is None or end_zone is None:
                continue

            if start_zone not in adjacency_list:
                adjacency_list[start_zone] = []
            if end_zone not in adjacency_list:
                adjacency_list[end_zone] = []

            adjacency_list[start_zone].append(end_zone)
            adjacency_list[end_zone].append(start_zone)

        for hub in self.zone:
            if hub.type == "blocked":
                for neighbors in adjacency_list.values():
                    if hub in neighbors:
                        neighbors.remove(hub)
                adjacency_list.pop(hub, None)

        start_zone = zone_by_name.get(self.parsed_map["start"])
        goal_zone = zone_by_name.get(self.parsed_map["end"])

        if start_zone is None or goal_zone is None:
            raise GraphError("Inaccessible mandatory zone")
        if (
            not adjacency_list.get(start_zone)
            or not adjacency_list.get(goal_zone)
        ):
            raise GraphError("Inaccessible mandatory zone")
        return adjacency_list
