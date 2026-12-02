not_visited = []

current = min(
        not_visited,
        key=lambda z: (z.dist, z.priority)
    )