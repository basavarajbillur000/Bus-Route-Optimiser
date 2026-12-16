
import osmnx as ox
import networkx as nx
from pathlib import Path


def build_real_road_network():

    print("Downloading Bengaluru road network...")

    # Approximate centre of our selected region
    center = (12.9100, 77.6100)

    # Download real driving roads
    osm_graph = ox.graph_from_point(
        center,
        dist=18000,
        dist_type="bbox",
        network_type="drive",
        simplify=True
    )

    print("Download complete!")

    # Convert OSMnx MultiDiGraph into DiGraph
    # Keep the shortest parallel edge
    graph = nx.DiGraph()

    graph.add_nodes_from(osm_graph.nodes(data=True))

    for u, v, key, data in osm_graph.edges(
        keys=True,
        data=True
    ):
        distance = data["length"] / 1000

        if (
            not graph.has_edge(u, v)
            or distance < graph[u][v]["weight"]
        ):
            graph.add_edge(
                u,
                v,
                weight=distance
            )

    # Create data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)

    # Save original OSM graph
    ox.save_graphml(
        osm_graph,
        filepath=data_dir / "bengaluru_roads.graphml"
    )

    # Save simplified algorithm graph
    nx.write_graphml(
        graph,
        data_dir / "bengaluru_algorithm_graph.graphml"
    )

    # Display network statistics
    print("\nNETWORK STATISTICS")
    print("------------------")
    print("Nodes:", graph.number_of_nodes())
    print("Edges:", graph.number_of_edges())
    print("Directed:", graph.is_directed())

    # Generate road network visualization
    fig, ax = ox.plot_graph(
        osm_graph,
        node_size=0,
        edge_color="#303846",
        edge_linewidth=0.7,
        bgcolor="#F4F6F9",
        figsize=(16, 16),
        show=False,
        close=False
    )

    ax.set_title(
        "BENGALURU REAL ROAD NETWORK",
        fontsize=20,
        fontweight="bold",
        pad=20
    )

    # Save visualization
    fig.savefig(
        data_dir / "bengaluru_real_roads.png",
        dpi=300,
        bbox_inches="tight",
        facecolor="#F4F6F9"
    )

    print("\nRoad map saved successfully!")

    return graph


if __name__ == "__main__":
    build_real_road_network()

