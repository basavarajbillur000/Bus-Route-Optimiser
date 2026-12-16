
import streamlit as st
import osmnx as ox
import networkx as nx
import folium
import heapq
import time

from streamlit_folium import st_folium


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Bengaluru Route Optimiser",
    page_icon="🚌",
    layout="wide"
)

st.title("🚌 Bengaluru City Bus Route Optimiser")
st.caption("Real-world road network | BFS vs Dijkstra")

# ==========================================
# LOAD ROAD NETWORK
# ==========================================

@st.cache_resource
def load_network():

    osm_graph = ox.load_graphml(
        "data/bengaluru_roads.graphml"
    )

    graph = nx.DiGraph()

    graph.add_nodes_from(osm_graph.nodes(data=True))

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

    return osm_graph, graph


with st.spinner("Loading Bengaluru road network..."):
    osm_graph, graph = load_network()


# ==========================================
# ALGORITHM IMPLEMENTATIONS
# ==========================================

def run_bfs(start, destination):

    queue = [start]
    visited = {start}
    parent = {start: None}
    exploration = []

    head = 0

    while head < len(queue):

        current = queue[head]
        head += 1

        exploration.append(current)

        if current == destination:
            break

        for neighbor in graph.neighbors(current):

            if neighbor not in visited:

                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    if destination not in parent:
        return None, exploration

    route = []
    current = destination

    while current is not None:

        route.append(current)
        current = parent[current]

    route.reverse()

    return route, exploration


def run_dijkstra(start, destination):

    pq = [(0, start)]

    distances = {start: 0}
    parent = {}

    visited = set()
    exploration = []

    while pq:

        distance, current = heapq.heappop(pq)

        if current in visited:
            continue

        visited.add(current)
        exploration.append(current)

        if current == destination:
            break

        for neighbor in graph.neighbors(current):

            if neighbor in visited:
                continue

            weight = graph[current][neighbor]["weight"]

            new_distance = distance + weight

            if new_distance < distances.get(
                neighbor, float("inf")
            ):

                distances[neighbor] = new_distance
                parent[neighbor] = current

                heapq.heappush(
                    pq,
                    (new_distance, neighbor)
                )

    if destination not in distances:
        return None, exploration

    route = []
    current = destination

    while current != start:

        route.append(current)
        current = parent[current]

    route.append(start)
    route.reverse()

    return route, exploration


def calculate_distance(route):

    total = 0

    for i in range(len(route) - 1):

        total += graph[
            route[i]
        ][
            route[i + 1]
        ]["weight"]

    return total


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.header("Route Configuration")

source_name = st.sidebar.text_input(
    "Starting location",
    "Kempegowda Bus Station"
)

destination_name = st.sidebar.text_input(
    "Destination",
    "Electronic City"
)

algorithm_choice = st.sidebar.selectbox(
    "Select algorithm",
    ["Compare Both", "BFS", "Dijkstra"]
)

run_button = st.sidebar.button(
    "Find Optimal Route",
    type="primary",
    use_container_width=True
)

st.sidebar.divider()

st.sidebar.metric(
    "Road Network Nodes",
    f"{graph.number_of_nodes():,}"
)

st.sidebar.metric(
    "Road Connections",
    f"{graph.number_of_edges():,}"
)


# ==========================================
# DASHBOARD
# ==========================================

st.subheader("Network Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Nodes", f"{graph.number_of_nodes():,}")
c2.metric("Total Edges", f"{graph.number_of_edges():,}")
c3.metric("Network Type", "Directed Road Graph")


if run_button:

    try:

        with st.spinner("Finding nearest road intersections..."):

            source_location = ox.geocode(
                source_name + ", Bengaluru, India"
            )

            destination_location = ox.geocode(
                destination_name + ", Bengaluru, India"
            )

            source = ox.distance.nearest_nodes(
                osm_graph,
                X=source_location[1],
                Y=source_location[0]
            )

            destination = ox.distance.nearest_nodes(
                osm_graph,
                X=destination_location[1],
                Y=destination_location[0]
            )

        results = {}

        algorithms = ["BFS", "Dijkstra"]

        if algorithm_choice == "BFS":
            algorithms = ["BFS"]

        elif algorithm_choice == "Dijkstra":
            algorithms = ["Dijkstra"]

        for algorithm in algorithms:

            start_time = time.perf_counter()

            if algorithm == "BFS":

                route, exploration = run_bfs(
                    source,
                    destination
                )

            else:

                route, exploration = run_dijkstra(
                    source,
                    destination
                )

            elapsed = (
                time.perf_counter() - start_time
            ) * 1000

            if route is not None:

                results[algorithm] = {
                    "route": route,
                    "distance": calculate_distance(route),
                    "exploration": exploration,
                    "time": elapsed,
                    "segments": len(route) - 1
                }

        if not results:

            st.error("No route could be found.")

        else:

            st.session_state["results"] = results
            st.session_state["source"] = source
            st.session_state["destination"] = destination
            st.session_state["source_name"] = source_name
            st.session_state["destination_name"] = destination_name

    except Exception as error:

        st.error(f"Error: {error}")


# ==========================================
# DISPLAY RESULTS
# ==========================================

if "results" in st.session_state:

    results = st.session_state["results"]

    st.divider()
    st.subheader("Algorithm Performance")

    columns = st.columns(len(results))

    for column, (name, result) in zip(
        columns,
        results.items()
    ):

        with column:

            st.markdown(f"### {name}")

            st.metric(
                "Total Distance",
                f"{result['distance']:.2f} km"
            )

            st.metric(
                "Road Segments",
                f"{result['segments']:,}"
            )

            st.metric(
                "Nodes Explored",
                f"{len(result['exploration']):,}"
            )

            st.metric(
                "Execution Time",
                f"{result['time']:.3f} ms"
            )

# ======================================
# REAL-TIME ALGORITHM VISUALIZATION
# ======================================

st.divider()

st.subheader("Algorithm Exploration Visualizer")

selected_algorithm = st.selectbox(
    "Select algorithm to visualize",
    list(results.keys())
)

result = results[selected_algorithm]

exploration = result["exploration"]
route = result["route"]

source = st.session_state["source"]
destination = st.session_state["destination"]

total_nodes = len(exploration)

st.write(
    f"Algorithm: **{selected_algorithm}**"
)

st.write(
    f"Total nodes explored: **{total_nodes:,}**"
)

# Animation settings

frames = 20

progress_placeholder = st.empty()
map_placeholder = st.empty()

def draw_animation_frame(progress, frame):

    current_nodes = exploration[:progress]

    # Limit displayed markers for performance
    sample_limit = 700

    step = max(
        1,
        len(current_nodes) // sample_limit
    )

    sampled_nodes = current_nodes[::step]

    road_map = folium.Map(
        location=[
            (
                osm_graph.nodes[source]["y"]
                + osm_graph.nodes[destination]["y"]
            ) / 2,

            (
                osm_graph.nodes[source]["x"]
                + osm_graph.nodes[destination]["x"]
            ) / 2
        ],
        zoom_start=11,
        tiles="OpenStreetMap"
    )

    # Explored intersections

    for node in sampled_nodes:

        folium.CircleMarker(
            location=[
                osm_graph.nodes[node]["y"],
                osm_graph.nodes[node]["x"]
            ],
            radius=2,
            color="#2196F3",
            fill=True,
            fill_opacity=0.6,
            weight=0
        ).add_to(road_map)

    # Current exploration frontier

    if progress > 0:

        current = exploration[progress - 1]

        folium.CircleMarker(
            location=[
                osm_graph.nodes[current]["y"],
                osm_graph.nodes[current]["x"]
            ],
            radius=6,
            color="#FFD700",
            fill=True,
            fill_opacity=1
        ).add_to(road_map)

    # Starting location

    folium.Marker(
        [
            osm_graph.nodes[source]["y"],
            osm_graph.nodes[source]["x"]
        ],
        tooltip="START",
        icon=folium.Icon(color="green")
    ).add_to(road_map)

    # Destination

    folium.Marker(
        [
            osm_graph.nodes[destination]["y"],
            osm_graph.nodes[destination]["x"]
        ],
        tooltip="DESTINATION",
        icon=folium.Icon(color="red")
    ).add_to(road_map)

    # Display final route only when exploration completes

    if progress >= total_nodes:

        route_coordinates = [
            [
                osm_graph.nodes[node]["y"],
                osm_graph.nodes[node]["x"]
            ]
            for node in route
        ]

        folium.PolyLine(
            route_coordinates,
            color="red",
            weight=5,
            opacity=0.9
        ).add_to(road_map)

    with map_placeholder:

        st_folium(
            road_map,
            height=600,
            use_container_width=True,
            key="algorithm_animation_map",
            returned_objects=[]
        )



# ======================================
# PLAYBACK CONTROLS
# ======================================

if st.button(
    "▶ Play Algorithm Animation",
    type="primary"
):

    for frame in range(1, frames + 1):

        progress = int(
            total_nodes * frame / frames
        )

        progress_placeholder.progress(
            frame / frames,
            text=(
                f"{selected_algorithm}: "
                f"Exploring {progress:,} / "
                f"{total_nodes:,} nodes"
            )
        )

        draw_animation_frame(
            progress,
            frame
        )

        time.sleep(0.5)

    st.success(
        f"{selected_algorithm} exploration completed!"
    )

    st.metric(
        "Final Route Distance",
        f"{result['distance']:.2f} km"
    )

    st.metric(
        "Road Segments",
        result["segments"]
    )