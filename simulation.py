from copy import deepcopy
from dataclasses import dataclass
import sys
from typing import TypedDict
from shortest_path import PathFinding
from utils import Graph, GraphError, Zone


class HubTurnState(TypedDict):
    name: str
    drones: list[int]
    occupied: int
    capacity: int | None


class ConnectionTurnState(TypedDict):
    start: str
    end: str
    drones: list[int]
    in_transit: int
    capacity: int
    used: int


class TurnState(TypedDict):
    turn: int
    hubs: list[HubTurnState]
    connections: list[ConnectionTurnState]


@dataclass
class DroneFlight:
    identifier: int
    path: list[Zone]
    path_index: int = 0
    transit_to: Zone | None = None
    delivered: bool = False


class Simulation:
    """Schedule all drones through the graph one turn at a time."""

    COLOR_CODES = {
        "black": 30,
        "red": 31,
        "green": 32,
        "yellow": 33,
        "blue": 34,
        "purple": 35,
        "violet": 35,
        "cyan": 36,
        "white": 37,
        "gray": 90,
        "grey": 90,
        "orange": 208,
        "gold": 220,
        "maroon": 124,
        "brown": 130,
        "darkred": 88,
        "crimson": 160,
    }

    def __init__(self, graph: Graph) -> None:
        """Initialize simulation state and compute candidate paths."""
        self.graph = graph
        self.finder = PathFinding(graph)
        self.finder.resolve()
        self.paths = self.finder.get_paths()
        if not self.paths:
            raise GraphError("No path connects the start and end zones")
        self.start_name = graph.parsed_map["start"]
        self.end_name = graph.parsed_map["end"]
        self.link_capacities = {
            tuple(sorted((connection.start, connection.end))):
            int(connection.max_link_capacity)
            for connection in graph.connections
        }
        self.flights = self._assign_paths()
        self.turn = 0
        self._last_link_usage: dict[tuple[str, str], int] = {}
        self._turn_data = [self.get_turn_state()]

    def _assign_paths(self) -> list[DroneFlight]:
        """Distribute drones across available routes by estimated load."""
        route_loads = [0] * len(self.paths)
        flights: list[DroneFlight] = []

        for drone in self.graph.drone:
            route_index = min(
                range(len(self.paths)),
                key=lambda index: (
                    self.paths[index][0] + route_loads[index],
                    route_loads[index],
                ),
            )
            route_loads[route_index] += 1
            flights.append(DroneFlight(
                drone.id + 1,
                self.paths[route_index][1],
            ))

        return flights

    def _zone_capacity(self, zone: Zone) -> int | None:
        """Return None for the unlimited start and end zones."""
        if zone.name in {self.start_name, self.end_name}:
            return None
        return int(zone.max_drones)

    @staticmethod
    def _link_key(start: Zone, end: Zone) -> tuple[str, str]:
        return min(start.name, end.name), max(start.name, end.name)

    def get_turn_state(self) -> TurnState:
        """Build a snapshot of hub occupancy and restricted-link transit."""
        hub_drones: dict[str, list[int]] = {
            zone.name: [] for zone in self.graph.zone
        }
        link_drones: dict[tuple[str, str], list[int]] = {
            tuple(sorted((connection.start, connection.end))): []
            for connection in self.graph.connections
        }

        for flight in self.flights:
            if flight.transit_to is not None:
                origin = flight.path[flight.path_index]
                key = self._link_key(origin, flight.transit_to)
                link_drones[key].append(flight.identifier)
            else:
                zone = flight.path[flight.path_index]
                hub_drones[zone.name].append(flight.identifier)

        hubs: list[HubTurnState] = [
            {
                "name": zone.name,
                "drones": hub_drones[zone.name],
                "occupied": len(hub_drones[zone.name]),
                "capacity": self._zone_capacity(zone),
            }
            for zone in self.graph.zone
        ]
        connections: list[ConnectionTurnState] = [
            {
                "start": connection.start,
                "end": connection.end,
                "drones": link_drones[
                    tuple(sorted((connection.start, connection.end)))
                ],
                "in_transit": len(link_drones[
                    tuple(sorted((connection.start, connection.end)))
                ]),
                "capacity": int(connection.max_link_capacity),
                "used": self._last_link_usage.get(
                    tuple(sorted((connection.start, connection.end))), 0
                ),
            }
            for connection in self.graph.connections
        ]
        return {"turn": self.turn, "hubs": hubs, "connections": connections}

    def get_data(self) -> dict[str, list[TurnState]]:
        """Return recorded hub and connection states for every turn."""
        return {"turns": deepcopy(self._turn_data)}

    @classmethod
    def _colorize(cls, movement: str, zone: Zone) -> str:
        """Color a movement for interactive terminals."""
        if not sys.stdout.isatty():
            return movement
        color = str(zone.color).lower()
        code = cls.COLOR_CODES.get(color)
        if code is None:
            code = 16 + sum(ord(character) for character in color) % 216
        return f"\033[38;5;{code}m{movement}\033[0m"

    def _advance_turn(self) -> list[tuple[int, str]]:
        """Advance transit arrivals and schedule feasible zone departures."""
        occupancy: dict[Zone, int] = {}
        reservations: dict[Zone, int] = {}
        link_usage: dict[tuple[str, str], int] = {}
        movements: list[tuple[int, str]] = []
        arrived_this_turn: set[int] = set()

        for flight in self.flights:
            if flight.delivered:
                continue
            if flight.transit_to is None:
                zone = flight.path[flight.path_index]
                occupancy[zone] = occupancy.get(zone, 0) + 1
            else:
                transit_target = flight.transit_to
                origin = flight.path[flight.path_index]
                key = self._link_key(origin, transit_target)
                link_usage[key] = link_usage.get(key, 0) + 1
                reservations[transit_target] = (
                    reservations.get(transit_target, 0) + 1
                )

        arriving = [
            flight for flight in self.flights
            if not flight.delivered and flight.transit_to is not None
        ]
        for flight in arriving:
            destination = flight.transit_to
            if destination is None:
                continue
            reservations[destination] -= 1
            movements.append((
                flight.identifier,
                self._colorize(
                    f"D{flight.identifier}-{destination.name}",
                    destination,
                ),
            ))
            arrived_this_turn.add(flight.identifier)
            flight.path_index += 1
            flight.transit_to = None
            if destination.name == self.end_name:
                flight.delivered = True
            else:
                occupancy[destination] = occupancy.get(destination, 0) + 1

        candidates = sorted(
            (
                flight for flight in self.flights
                if not flight.delivered and flight.transit_to is None
                and flight.identifier not in arrived_this_turn
                and flight.path_index < len(flight.path) - 1
            ),
            key=lambda flight: (-flight.path_index, flight.identifier),
        )

        for flight in candidates:
            origin = flight.path[flight.path_index]
            destination = flight.path[flight.path_index + 1]
            key = self._link_key(origin, destination)
            capacity = self.link_capacities[key]
            if link_usage.get(key, 0) >= capacity:
                continue

            occupancy[origin] = occupancy.get(origin, 0) - 1
            destination_capacity = self._zone_capacity(destination)
            if (
                destination_capacity is not None
                and occupancy.get(destination, 0)
                + reservations.get(destination, 0) >= destination_capacity
            ):
                occupancy[origin] += 1
                continue

            link_usage[key] = link_usage.get(key, 0) + 1
            if destination.type == "restricted":
                reservations[destination] = (
                    reservations.get(destination, 0) + 1
                )
                flight.transit_to = destination
                movement = (
                    f"D{flight.identifier}-{origin.name}-"
                    f"{destination.name}"
                )
            else:
                flight.path_index += 1
                if destination.name == self.end_name:
                    flight.delivered = True
                else:
                    occupancy[destination] = (
                        occupancy.get(destination, 0) + 1
                    )
                movement = f"D{flight.identifier}-{destination.name}"
            movements.append((
                flight.identifier,
                self._colorize(movement, destination),
            ))

        self._last_link_usage = link_usage
        return movements

    @property
    def finished(self) -> bool:
        """Return whether all drones have reached the destination."""
        return all(flight.delivered for flight in self.flights)

    def advance_turn(self) -> list[tuple[int, str]]:
        """Advance one simulation turn and return its movement labels."""
        if self.finished:
            return []
        movements = self._advance_turn()
        if not movements:
            raise GraphError("Simulation deadlock: no drone can move")
        self.turn += 1
        self._turn_data.append(self.get_turn_state())
        return movements

    def run(self, capacity_info: bool = False) -> int:
        """Run and print the simulation, returning the number of turns."""
        while not self.finished:
            movements = self.advance_turn()
            movements.sort(key=lambda movement: movement[0])
            print(" ".join(text for _, text in movements))
            if capacity_info:
                self.live()
        print(f"Turns: {self.turn}")
        return self.turn

    def live(self) -> None:
        """Print capacity usage for the most recently completed turn."""
        turn = self._turn_data[-1]
        print("==========================================================")
        print("turn :", turn["turn"])
        for connection in turn["connections"]:
            print(
                f"Connection {connection['start']}-{connection['end']}: "
                f"Capacity {connection['used']}/{connection['capacity']} used"
            )

        for hub in turn["hubs"]:
            capacity = (
                str(hub["capacity"])
                if hub["capacity"] is not None
                else "unlimited"
            )
            print(
                f"Zone {hub['name']}: {hub['occupied']}/{capacity} drones"
            )
