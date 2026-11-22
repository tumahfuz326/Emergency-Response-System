
import osmnx as ox
import networkx as nx

# Load our road network
G = ox.load_graphml("data/rajshahi_roads.graphml")

# Display graph information
print("RAJSHAHI ROAD NETWORK INFORMATION")
print("----------------------------------")

print("Total intersections:", G.number_of_nodes())

print("Total road connections:", G.number_of_edges())

print("Is the graph directed:", nx.is_directed(G))

# Display some nodes
print("\nFirst 5 intersections:")

for node, data in list(G.nodes(data=True))[:5]:
    print(node, data)

# Display some roads
print("\nFirst 5 road connections:")

for u, v, data in list(G.edges(data=True))[:5]:
    print("From:", u)
    print("To:", v)
    print("Distance:", data.get("length"), "meters")
    print()
