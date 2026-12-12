"""Command-line entry point for the Fly-in drone simulation."""

import argparse
from render import PygameRenderer
from parsing import Parser
from utils import Graph
from simulation import Simulation


def main() -> None:
    """Parse the map and start the Pygame simulation.

    Raises:
        SystemExit: When map parsing or simulation fails.
    """
    argument_parser = argparse.ArgumentParser(
        description="Fly-in drone routing"
    )
    argument_parser.add_argument(
        "map_file",
        nargs="?",
        default="maps/maps/easy/01_linear_path.txt",
        help="map file to simulate",
    )

    arguments = argument_parser.parse_args()

    print("=== FLY-IN ===")
    try:
        file_to_parse = arguments.map_file
        print(file_to_parse)
        parser = Parser(file_to_parse)
        parsed_map = parser.parse()
        graph = Graph(parsed_map)
        simulation = Simulation(graph)
        simulation.run()
        PygameRenderer(
            graph,
            simulation,
        ).run()
    except (Exception, KeyboardInterrupt) as e:
        print(f"Error: {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (Exception, BaseException) as e:
        print(e)
