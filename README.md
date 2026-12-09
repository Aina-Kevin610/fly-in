*This project has been created as part of the 42 curriculum by airandri.*

# Fly-in

## Description

Fly-in routes a fleet of drones through a network of connected zones. It parses a map, finds low-cost routes from the declared start zone to the end zone, and schedules drone movements while respecting zone and connection capacities.

## Instructions

Requires Python 3.10 or later.

```sh
make install
make run MAPS=maps/maps/easy/01_linear_path.txt
make debug MAPS=maps/maps/easy/01_linear_path.txt
make lint
```

The `MAPS` variable accepts a path to any supported map file. The default is `maps/maps/easy/01_linear_path.txt`.

## Algorithm

The pathfinder uses Dijkstra-style relaxation with two distance labels per zone to retain up to two low-cost, loop-free candidate paths. Entering a restricted zone costs two turns; other enterable zones cost one. Priority zones break ties in favor of preferred routes.

The scheduler assigns drones to candidate paths using route cost and current assignment load. Each turn it considers drones from the end of their routes backward, applies connection limits, accounts for departures freeing zone capacity, and reserves destination capacity for restricted-zone transit. A drone entering a restricted connection arrives on the following turn and cannot move again during that arrival turn. Start and end zones have unlimited occupancy.

Route selection and scheduling are greedy heuristics, not a proof of globally optimal scheduling for arbitrary maps.

## Visual Representation

Each output line represents one simulation turn. Movements are printed as `D<ID>-<zone>`; a drone entering a restricted zone is shown as `D<ID>-<source>-<destination>` while it is in transit. In an interactive terminal, movements are colored using each destination zone's color metadata. Output redirected to a file remains plain text.

Example for the linear map:

```text
D1-waypoint1
D1-waypoint2 D2-waypoint1
D1-goal D2-waypoint2
D2-goal
```

## Performance

Measured against the maps in this repository:

| Map | Turns |
| --- | ---: |
| Easy: linear path | 4 |
| Easy: simple fork | 5 |
| Easy: basic capacity | 4 |
| Medium: dead-end trap | 8 |
| Medium: circular loop | 16 |
| Medium: priority puzzle | 7 |
| Hard: maze nightmare | 13 |
| Hard: capacity hell | 16 |
| Hard: ultimate challenge | 27 |
| Challenger: impossible dream | 43 |

## Resources

- [Python 3 documentation](https://docs.python.org/3/)
- [Dijkstra's algorithm](https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm)
- [flake8 documentation](https://flake8.pycqa.org/)
- [mypy documentation](https://mypy.readthedocs.io/)

AI assistance was used to investigate the destination-name mismatch, implement and refine the turn scheduler, and check the parser and project against the supplied maps. The generated changes and results were reviewed through runtime checks, flake8, and mypy; contributors should understand and take responsibility for the implementation.
