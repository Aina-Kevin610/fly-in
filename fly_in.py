import sys
from parsing import Parser
from utils import Graph
from shortest_path import PathFinding
from pprint import pprint


def main() -> None:
    print("=== FLY-IN ===")
    try:
        file_to_parse = sys.argv[1]
        print(file_to_parse)
        parser = Parser(file_to_parse)
        parsed_map = parser.parse()
        graph = Graph(parsed_map)
        pcc = PathFinding(graph)
        pcc.resolve([x for x in graph.zone if x.name == "start"][0])
        path = pcc.get_shortest_path([x for x in graph.zone if x.name == "goal"][0])
        # print([(x.name, x.dist, x.prev.name) for x in graph.zone if x.prev != None])
        print([x.name for x in path])
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
