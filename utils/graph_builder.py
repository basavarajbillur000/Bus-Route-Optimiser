
import networkx as nx


def build_bus_network():

    # Create an undirected weighted graph
    graph = nx.Graph()

    # All 11 bus stops
    bus_stops = [
        "Majestic",
        "Shivajinagar",
        "Corporation",
        "Lalbagh",
        "Silk Board",
        "BTM",
        "Koramangala",
        "Banashankari",
        "Jayanagar",
        "JP Nagar",
        "Malleshwaram",
        "Electronic City"
        
    ]

    # Add bus stops as nodes
    graph.add_nodes_from(bus_stops)

    # Connections between bus stops (distance in kilometres)
    connections = [

        # Northern and central Bengaluru
        ("Majestic", "Shivajinagar", 3.2),
        ("Shivajinagar", "Corporation", 2.5),
        ("Corporation", "Lalbagh", 1.8),
        ("Majestic", "Malleshwaram", 3.8),
        ("Malleshwaram", "Shivajinagar", 5.2),

        # Central to southern Bengaluru
        ("Majestic", "Lalbagh", 4.5),
        ("Lalbagh", "Silk Board", 6.0),
        ("Corporation", "Silk Board", 5.0),
        ("Shivajinagar", "Silk Board", 7.5),

        # Southern Bengaluru
        ("Silk Board", "BTM", 2.2),
        ("BTM", "Koramangala", 4.0),
        ("Koramangala", "Jayanagar", 5.5),
        ("BTM", "Jayanagar", 3.5),
        ("Jayanagar", "Silk Board", 4.0),
        ("Koramangala", "Electronic City", 10.0),
        ("Electronic City", "Silk Board", 12.0),
        ("Electronic City", "BTM", 11.0),
        ("Electronic City", "JP Nagar", 13.0),
        ("Electronic City", "Koramangala", 10.0),
        ("Electronic City", "Jayanagar", 15.0),
        ("Electronic City", "Banashankari", 14.0),

        # Further southern connections
        ("Jayanagar", "Banashankari", 4.6),
        ("Banashankari", "JP Nagar", 4.2),
        ("Jayanagar", "JP Nagar", 4.8),
        ("JP Nagar", "BTM", 5.0),
        ("Koramangala", "JP Nagar", 7.0),

        # Additional alternative connections
        ("Banashankari", "Silk Board", 7.5),
        ("Majestic", "BTM", 9.0),
        ("Malleshwaram", "Corporation", 4.5)
    ]

    # Add edges with distance as weight
    for source, destination, distance in connections:

        graph.add_edge(
            source,
            destination,
            weight=distance
        )

    return graph


if __name__ == "__main__":

    graph = build_bus_network()

    print("CITY BUS NETWORK CREATED")
    print("========================")

    print("Total bus stops:", graph.number_of_nodes())
    print("Total connections:", graph.number_of_edges())

    print("Is graph connected:", nx.is_connected(graph))

    print("\nALL BUS STOPS")

    for stop in graph.nodes:
        print("-", stop)

    print("\nALL CONNECTIONS")

    for source, destination, data in graph.edges(data=True):

        print(
            f"{source} <-> {destination} "
            f"| Distance: {data['weight']} km"
        )
