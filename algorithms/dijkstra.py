
import heapq


def dijkstra_shortest_route(graph, source, destination):

    # Check whether source and destination exist
    if source not in graph or destination not in graph:
        raise ValueError("Source or destination does not exist!")

    # Store shortest known distances
    distances = {
        stop: float("inf")
        for stop in graph.nodes
    }

    # Store the previous stop in the optimal path
    previous = {
        stop: None
        for stop in graph.nodes
    }

    # Distance from source to itself is zero
    distances[source] = 0

    # Create a priority queue
    priority_queue = []

    # Insert starting stop
    heapq.heappush(priority_queue, (0, source))

    # Process stops until the queue is empty
    while priority_queue:

        # Get the stop with the smallest distance
        current_distance, current_stop = heapq.heappop(
            priority_queue
        )

        # Ignore outdated queue entries
        if current_distance > distances[current_stop]:
            continue

        # Stop when destination is reached optimally
        if current_stop == destination:
            break

        # Explore neighbouring stops
        for neighbour in graph.neighbors(current_stop):

            # Get distance of the connecting road
            edge_distance = graph[current_stop][neighbour]["weight"]

            # Calculate new cumulative distance
            new_distance = current_distance + edge_distance

            # Check if we found a shorter route
            if new_distance < distances[neighbour]:

                # Update shortest distance
                distances[neighbour] = new_distance

                # Remember the previous stop
                previous[neighbour] = current_stop

                # Add updated distance to priority queue
                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbour)
                )

    # Check if destination is reachable
    if distances[destination] == float("inf"):
        return None, float("inf")

    # Reconstruct the shortest path
    route = []
    current = destination

    while current is not None:
        route.append(current)
        current = previous[current]

    # Reverse to get source-to-destination order
    route.reverse()

    return route, distances[destination]


if __name__ == "__main__":

    from utils.graph_builder import build_bus_network

    graph = build_bus_network()

    source = "Majestic"
    destination = "Electronic City"

    route, total_distance = dijkstra_shortest_route(
        graph,
        source,
        destination
    )

    print("\nDIJKSTRA SHORTEST ROUTE")
    print("----------------------")

    if route:
        print(" -> ".join(route))
        print("Bus stops visited:", len(route))
        print("Number of connections:", len(route) - 1)
        print("Total distance:", total_distance, "km")
    else:
        print("No route found!")
