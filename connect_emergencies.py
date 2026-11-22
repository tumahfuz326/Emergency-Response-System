
import osmnx as ox
import pandas as pd

# Load road network
G = ox.load_graphml("data/rajshahi_roads.graphml")

# Load emergency requests
df = pd.read_csv("data/emergency_requests.csv")

print("CONNECTING EMERGENCIES TO ROAD NETWORK")
print("--------------------------------------")

for index, emergency in df.iterrows():

    # Find nearest road intersection
    node = ox.distance.nearest_nodes(
        G,
        X=emergency["longitude"],
        Y=emergency["latitude"]
    )

    # Get intersection coordinates
    node_data = G.nodes[node]

    # Calculate distance
    distance = ox.distance.great_circle(
        emergency["latitude"],
        emergency["longitude"],
        node_data["y"],
        node_data["x"]
    )

    # Save road connection
    df.loc[index, "nearest_node"] = node
    df.loc[index, "snap_distance_m"] = round(distance, 2)

    print("\nRequest:", emergency["request_id"])
    print("Nearest road node:", node)
    print("Distance to road:", round(distance, 2), "meters")

# Save updated database
df.to_csv("data/emergency_requests.csv", index=False)

print("\nEmergency-road connections saved!")
