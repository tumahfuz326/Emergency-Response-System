
import osmnx as ox
import os

ox.settings.log_console = True
ox.settings.timeout = 180

print("Downloading Rajshahi urban road network...")

# Approximate bounding box
# west, south, east, north


bbox = (
    88.533333,
    24.333333,
    88.666667,
    24.430000
)

G = ox.graph_from_bbox(
    bbox=bbox,
    network_type="drive"
)

os.makedirs("data", exist_ok=True)

ox.save_graphml(
    G,
    filepath="data/rajshahi_roads.graphml"
)

print("\nDownload successful!")
print("Intersections:", len(G.nodes))
print("Road connections:", len(G.edges))
