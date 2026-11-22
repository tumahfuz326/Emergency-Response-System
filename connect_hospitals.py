
import osmnx as ox
import pandas as pd

# Load road network
G = ox.load_graphml("data/rajshahi_roads.graphml")

# Load hospital database
df = pd.read_csv("data/hospitals.csv")

print("CONNECTING HOSPITALS TO ROAD NETWORK")
print("------------------------------------")

for index, hospital in df.iterrows():

    # Find nearest road intersection
    node = ox.distance.nearest_nodes(
        G,
        X=hospital["longitude"],
        Y=hospital["latitude"]
    )

    # Get intersection coordinates
    node_data = G.nodes[node]

    # Calculate distance from hospital to intersection
    distance = ox.distance.great_circle(
        hospital["latitude"],
        hospital["longitude"],
        node_data["y"],
        node_data["x"]
    )

    df.loc[index, "nearest_node"] = node
    df.loc[index, "snap_distance_m"] = round(distance, 2)

    print("\nHospital:", hospital["name"])
    print("Nearest road node:", node)
    print("Distance to road:", round(distance, 2), "meters")

# Save updated database
df.to_csv("data/hospitals.csv", index=False)

print("\nHospital-road connections saved!")
