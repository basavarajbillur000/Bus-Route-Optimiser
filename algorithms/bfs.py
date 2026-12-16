
from collections import deque


def bfs_shortest_route(graph, source, destination):

    # Queue stores the paths we need to explore
    queue = deque([[source]])

    # Track visited bus stops
    visited = {source}

    # Explore until the queue becomes empty
    while queue:

        # Remove the first path from the queue
        path = queue.popleft()

        # Get the current bus stop
        current_stop = path[-1]

        # Check whether destination is reached
        if current_stop == destination:
            return path

        # Explore neighbouring bus stops
        for neighbour in graph.neighbors(current_stop):

            if neighbour not in visited:

                visited.add(neighbour)

                # Create a new path
                new_path = path + [neighbour]

                queue.append(new_path)

    return None


if __name__ == "__main__":
    import utils.graph_builder

    graph = utils.graph_builder.build_bus_network()

    source = "Majestic"
    destination = "Electronic City"

    route = bfs_shortest_route(
        graph,
        source,
        destination
    )

    print("BFS ROUTE")
    print("---------")
    print("I LOVE YOU ANII")

    if route:
        print(" -> ".join(route))
        print("Number of stops:", len(route))
    else:
        print("No route found")
