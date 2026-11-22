
import osmnx as ox
import pandas as pd

# Load road network
G = ox.load_graphml("data/rajshahi_roads.graphml")

# Load ambulance database
df = pd.read_csv("data/ambulances.csv")

print("CONNECTING AMBULANCES TO ROAD NETWORK")
print("--------------------------------------")

for index, ambulance in df.iterrows():

    # Find nearest road intersection
    node = ox.distance.nearest_nodes(
        G,
        X=ambulance["longitude"],
        Y=ambulance["latitude"]
    )

    # Get intersection coordinates
    node_data = G.nodes[node]

    # Calculate distance
    distance = ox.distance.great_circle(
        ambulance["latitude"],
        ambulance["longitude"],
        node_data["y"],
        node_data["x"]
    )

    # Save road connection
    df.loc[index, "nearest_node"] = node
    df.loc[index, "snap_distance_m"] = round(distance, 2)

    print("\nAmbulance:", ambulance["ambulance_id"])
    print("Nearest road node:", node)
    print("Distance to road:", round(distance, 2), "meters")

# Save updated database
df.to_csv("data/ambulances.csv", index=False)

print("\nAmbulance-road connections saved!")
