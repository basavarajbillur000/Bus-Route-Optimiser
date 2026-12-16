
import osmnx as ox
import networkx as nx
import heapq
import time
from collections import deque


# --------------------------------------------------
# 1. LOAD THE REAL BENGALURU ROAD NETWORK
# --------------------------------------------------

print("Loading Bengaluru road network...")

osm_graph = ox.load_graphml(
    "data/bengaluru_roads.graphml"
)

# Build a directed graph for our algorithms
graph = nx.DiGraph()
graph.graph.update(osm_graph.graph)

graph.add_nodes_from(osm_graph.nodes(data=True))

# Keep the shortest parallel edge in each direction
for u, v, key, data in osm_graph.edges(
    keys=True,
    data=True
):
    distance = float(data["length"]) / 1000

    if (
        not graph.has_edge(u, v)
        or distance < graph[u][v]["weight"]
    ):
        graph.add_edge(
            u,
            v,
            weight=distance
        )

print("Network loaded!")
print("Nodes:", graph.number_of_nodes())
print("Edges:", graph.number_of_edges())


# --------------------------------------------------
# 2. FIND NEAREST ROAD NODES
# --------------------------------------------------

def get_nearest_node(place_name):

    location = ox.geocode(
        place_name + ", Bengaluru, India"
    )

    latitude, longitude = location

    node = ox.distance.nearest_nodes(
        osm_graph,
        X=longitude,
        Y=latitude
    )

    return node


# --------------------------------------------------
# 3. BREADTH FIRST SEARCH
# --------------------------------------------------

def bfs(start, destination):

    queue = deque([start])

    visited = {start}
    parent = {start: None}

    explored = 0

    while queue:

        current = queue.popleft()
        explored += 1

        if current == destination:
            break

        for neighbor in graph.neighbors(current):

            if neighbor not in visited:

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    if destination not in parent:
        return None, explored

    # Reconstruct route
    route = []
    current = destination

    while current is not None:
        route.append(current)
        current = parent[current]

    route.reverse()

    return route, explored


# --------------------------------------------------
# 4. DIJKSTRA'S SHORTEST PATH
# --------------------------------------------------

def dijkstra(start, destination):

    priority_queue = [(0, start)]

    distances = {start: 0}
    parent = {}

    visited = set()
    explored = 0

    while priority_queue:

        current_distance, current = heapq.heappop(
            priority_queue
        )

        if current in visited:
            continue

        visited.add(current)
        explored += 1

        if current == destination:
            break

        for neighbor in graph.neighbors(current):

            if neighbor in visited:
                continue

            weight = graph[current][neighbor]["weight"]

            new_distance = current_distance + weight

            if new_distance < distances.get(
                neighbor, float("inf")
            ):

                distances[neighbor] = new_distance
                parent[neighbor] = current

                heapq.heappush(
                    priority_queue,
                    (new_distance, neighbor)
                )

    if destination not in distances:
        return None, float("inf"), explored

    # Reconstruct route
    route = []
    current = destination

    while current != start:
        route.append(current)
        current = parent[current]

    route.append(start)
    route.reverse()

    return route, distances[destination], explored


# --------------------------------------------------
# 5. SELECT SOURCE AND DESTINATION
# --------------------------------------------------

source_name = "Kempegowda Bus Station"
destination_name = "Electronic City"

print("\nFinding nearest road nodes...")

source = get_nearest_node(source_name)
destination = get_nearest_node(destination_name)

print("Source node:", source)
print("Destination node:", destination)


# --------------------------------------------------
# 6. RUN BFS
# --------------------------------------------------

start_time = time.perf_counter()

bfs_route, bfs_explored = bfs(
    source,
    destination
)

bfs_time = time.perf_counter() - start_time


# --------------------------------------------------
# 7. RUN DIJKSTRA
# --------------------------------------------------

start_time = time.perf_counter()

dijkstra_route, dijkstra_distance, dijkstra_explored = dijkstra(
    source,
    destination
)

dijkstra_time = time.perf_counter() - start_time


# --------------------------------------------------
# 8. CALCULATE BFS DISTANCE
# --------------------------------------------------

def calculate_distance(route):

    if route is None:
        return float("inf")

    total = 0

    for i in range(len(route) - 1):

        total += graph[
            route[i]
        ][
            route[i + 1]
        ]["weight"]

    return total


bfs_distance = calculate_distance(bfs_route)


# --------------------------------------------------
# 9. DISPLAY COMPARISON
# --------------------------------------------------

def display_results(name, route, distance, explored, elapsed):

    print(f"\n{name}")
    print("-" * 40)

    if route is None:
        print("No route found.")
        return

    print("Road segments:", len(route) - 1)
    print("Total distance:", round(distance, 2), "km")
    print("Nodes explored:", explored)
    print("Execution time:", round(elapsed * 1000, 3), "ms")


display_results(
    "BFS RESULT",
    bfs_route,
    bfs_distance,
    bfs_explored,
    bfs_time
)

display_results(
    "DIJKSTRA RESULT",
    dijkstra_route,
    dijkstra_distance,
    dijkstra_explored,
    dijkstra_time
)


# --------------------------------------------------
# 10. VISUALIZE DIJKSTRA ROUTE
# --------------------------------------------------

if dijkstra_route is not None:

    fig, ax = ox.plot_graph_route(
        osm_graph,
        dijkstra_route,
        route_color="#E63946",
        route_linewidth=3,
        node_size=0,
        bgcolor="#F4F6F9",
        edge_color="#AAB2BD",
        edge_linewidth=0.4,
        figsize=(14, 14),
        show=False,
        close=False
    )

    ax.set_title(
        "DIJKSTRA SHORTEST ROAD ROUTE",
        fontsize=18,
        fontweight="bold"
    )

    fig.savefig(
        "data/dijkstra_real_route.png",
        dpi=250,
        bbox_inches="tight"
    )

    print("\nRoute map saved!")
