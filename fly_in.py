import sys
from parsing import Parser
from utils import Graph
from shortest_path import PathFinding
from pprint import pprint
from simulation import Simulation

def main() -> None:
    print("=== FLY-IN ===")
    try:
        file_to_parse = sys.argv[1]
        print(file_to_parse)
        parser = Parser(file_to_parse)
        parsed_map = parser.parse()
        graph = Graph(parsed_map)
        finder = PathFinding(graph)
        finder.resolve()
        for dist, path in finder.get_paths():
            print(dist, " -> ".join(z.name for z in path))
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
