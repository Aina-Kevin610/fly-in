import argparse

from parsing import Parser
from utils import Graph
from simulation import Simulation


def main() -> None:
    argument_parser = argparse.ArgumentParser(
        description="Fly-in drone routing"
    )
    argument_parser.add_argument(
        "map_file",
        nargs="?",
        default="maps/maps/easy/01_linear_path.txt",
        help="map file to simulate",
    )
    argument_parser.add_argument(
        "--text",
        action="store_true",
        help="run the simulation in the terminal without Pygame",
    )
    argument_parser.add_argument(
        "--capacity-info",
        action="store_true",
        help="show zone and connection capacity usage each turn",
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
        if arguments.text:
            simulation.run(capacity_info=arguments.capacity_info)
        else:
            from render import PygameRenderer

            PygameRenderer(
                graph,
                simulation,
                capacity_info=arguments.capacity_info,
            ).run()
    except (Exception, KeyboardInterrupt) as e:
        print(f"Error: {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
