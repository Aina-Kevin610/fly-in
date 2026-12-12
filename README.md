*This project has been created as part of the 42 curriculum by airandri.*

# Fly-in

## Description

Fly-in is a drone-routing program that operates on a network of zones connected by links. It reads a map, searches for up to two paths between the start zone and the end zone, and plans drone movements while respecting zone and connection capacities.

The project supports normal, priority, restricted, and blocked zones. It provides an animated Pygame visualization and also prints movements and the total number of turns in the terminal.

## Instructions

**Requirements:** Python 3.10 or later, Pygame, and a graphical environment.

From the repository root:

```sh
make install
make run MAPS=maps/maps/easy/01_linear_path.txt
```

`MAPS` can point to any map in the repository. Without this variable, `make run` uses `maps/maps/easy/01_linear_path.txt`.

Launch a map directly:

```sh
venv/bin/python3 fly_in.py maps/maps/easy/01_linear_path.txt
```

Without an argument, the program uses the default linear map:

```sh
venv/bin/python3 fly_in.py
```

Check Python type annotations:

```sh
venv/bin/mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
```

In the Pygame window:

- `Space` or `P`: pause or resume the simulation.
- `R`: reload the map and restart.
- `Escape`, `Q`, or the `Quit` button: exit.
- The `Pause/Resume`, `Reload`, and `Quit` buttons are also available with the mouse.

The simulation ends when every drone has reached the `end_hub` zone.

## Input format

A map must begin with the number of drones:

```text
nb_drones: 2
```

Zones use one of the following prefixes:

```text
start_hub: start 0 0 [zone=normal color=green max_drones=1]
hub: waypoint 1 0 [zone=normal color=blue max_drones=1]
end_hub: goal 2 0 [zone=normal color=red max_drones=1]
```

Available metadata:

- `zone=normal`, `zone=priority`, `zone=restricted`, or `zone=blocked`.
- `color=<color name>` for Pygame visualization.
- `max_drones=<positive integer>` for zone capacity. The default is `1`.

Connections use:

```text
connection: start-waypoint [max_link_capacity=1]
```

`max_link_capacity` must be a positive integer. The default is `1`. Comments beginning with `#` are ignored.

There must be exactly one `start_hub` and one `end_hub`. A connection cannot reference an undeclared zone or connect a zone to itself.

## Algorithm explanation

### Path finding

The search uses Dijkstra-like relaxation over `(zone, rank)` states. Two ranks can be retained per zone, allowing up to two candidate paths.

The movement cost for entering a zone is:

- 1 turn for a normal or priority zone.
- 2 turns for a restricted zone.
- blocked zones are removed from the graph.

Priority zones are used to break equal-cost ties. The search avoids revisiting a zone that is already in the current path.

### Assignment and scheduling

Drones are distributed across candidate routes according to their estimated cost and the load already assigned to each route. On every turn:

1. drones in transit arrive at their restricted destination;
2. connection usage is limited by `max_link_capacity`;
3. destinations must respect zone capacity;
4. a start zone is released when a drone leaves it;
5. a drone that arrives during a turn cannot leave again in the same turn.

The `start_hub` and `end_hub` zones have unlimited capacity. Each drone prints a movement only when it actually moves. The simulation stops as soon as every drone is delivered.

## Visual representation

The Pygame window displays a resizable map on a gray background:

- zones are drawn as circles using their configured colors;
- zone names are displayed below the circles;
- connections are represented by lines;
- each connection's maximum capacity is displayed in the middle of the link;
- every drone is represented by a numbered circle;
- movements are animated between previous and target positions.

The top panel displays the current turn, the number of delivered drones, and the `RUNNING`, `PAUSED`, or `COMPLETE` state. A drone entering a restricted zone is shown halfway along the connection during transit and then in the destination zone on the following turn.

At each turn, the terminal prints movements in `D<ID>-<zone>` format. For a restricted zone, the format is `D<ID>-<source_zone>-<destination_zone>`.

## Input and output example

### Input

Excerpt from `maps/maps/easy/01_linear_path.txt`:

```text
nb_drones: 2

start_hub: start 0 0 [color=green]
hub: waypoint1 1 0 [color=blue]
hub: waypoint2 2 0 [color=blue]
end_hub: goal 3 0 [color=red]

connection: start-waypoint1
connection: waypoint1-waypoint2
connection: waypoint2-goal
```

### Expected output

```sh
venv/bin/python3 fly_in.py maps/maps/easy/01_linear_path.txt
```

```text
=== FLY-IN ===
maps/maps/easy/01_linear_path.txt
D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal
Turns: 4
```

Each line before `Turns: 4` represents one turn. D1 follows the route first, while D2 starts on the following turn. When every drone arrives, the window displays the total turn count.

## Measured performance

| Map | Turns |
|---|---:|
| Easy: linear path | 4 |
| Easy: simple fork | 4 |
| Easy: basic capacity | 4 |
| Medium: dead-end trap | 8 |
| Medium: circular loop | 16 |
| Medium: priority puzzle | 7 |
| Hard: maze nightmare | 13 |
| Hard: capacity hell | 16 |
| Hard: ultimate challenge | 27 |
| Challenger: impossible dream | 43 |

## Code quality

The project uses classes for drones, zones, connections, graphs, and simulation. The graph implementation is custom and does not use prohibited libraries such as NetworkX. Parsed map data is separated from Pygame visualization and simulation scheduling.

## Resources

- [Python 3 documentation](https://docs.python.org/3/)
- [Pygame documentation](https://www.pygame.org/docs/)
- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
