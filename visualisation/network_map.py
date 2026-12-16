
import matplotlib.pyplot as plt
import networkx as nx

from utils.graph_builder import build_bus_network


def draw_network():

    # Build the bus network
    graph = build_bus_network()

    # Define positions for each bus stop
    positions = {
        "Majestic": (0, 8),
        "Shivajinagar": (3, 9),
        "Corporation": (5, 7),
        "Lalbagh": (3, 5),
        "Silk Board": (5, 2),
        "BTM": (3, 0),
        "Koramangala": (7, 0),
        "Banashankari": (1, -3),
        "Jayanagar": (4, -3),
        "JP Nagar": (7, -4),
        "Malleshwaram": (-3, 10),
        "Electronic City": (10, -2)
    }

    # Create figure
    plt.figure(figsize=(14, 9))

    # Draw connections
    nx.draw_networkx_edges(
        graph,
        positions,
        edge_color="gray",
        width=2
    )

    # Draw bus stops
    nx.draw_networkx_nodes(
        graph,
        positions,
        node_color="skyblue",
        node_size=1800,
        edgecolors="black"
    )

    # Draw bus stop names
    nx.draw_networkx_labels(
        graph,
        positions,
        font_size=9,
        font_weight="bold"
    )

    # Draw distance labels
    edge_labels = nx.get_edge_attributes(graph, "weight")

    edge_labels = {
        edge: f"{distance} km"
        for edge, distance in edge_labels.items()
    }

    nx.draw_networkx_edge_labels(
        graph,
        positions,
        edge_labels=edge_labels,
        font_size=8,
        font_color="red"
    )

    plt.title(
        "Bengaluru City Bus Network",
        fontsize=18,
        fontweight="bold"
    )

    plt.axis("off")
    plt.tight_layout()

    plt.savefig(
        "bus_network.png",
        dpi=300,
        bbox_inches="tight"
    )

print("Network map saved successfully!")
    

    


if __name__ == "__main__":
    draw_network()
