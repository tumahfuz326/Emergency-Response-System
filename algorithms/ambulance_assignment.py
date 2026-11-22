
import pandas as pd
from algorithms.dijkstra import dijkstra


# Find the nearest available ambulance
def find_nearest_ambulance(G, emergency):

    # Load ambulance database
    ambulances = pd.read_csv("data/ambulances.csv")

    # Select available ambulances
    available = ambulances[
        ambulances["status"] == "available"
    ]

    if available.empty:
        print("No available ambulances!")
        return None

    emergency_node = int(emergency["nearest_node"])

    best_ambulance = None
    minimum_distance = float("inf")

    # Check every available ambulance
    for index, ambulance in available.iterrows():

        ambulance_node = int(ambulance["nearest_node"])

        # Run Dijkstra
        distances, previous = dijkstra(
            G,
            ambulance_node
        )

        # Get distance to emergency
        distance = distances.get(
            emergency_node,
            float("inf")
        )

        print(
            ambulance["ambulance_id"],
            "Distance:",
            round(distance, 2),
            "meters"
        )

        # Select minimum distance
        if distance < minimum_distance:
            minimum_distance = distance
            best_ambulance = ambulance["ambulance_id"]

    if best_ambulance is None or minimum_distance == float("inf"):
        print("No reachable ambulance found!")
        return None

    return best_ambulance, minimum_distance


# Assign the nearest ambulance to an emergency
def assign_ambulance(G, request_id):

    # Load databases
    ambulances = pd.read_csv("data/ambulances.csv")
    requests = pd.read_csv("data/emergency_requests.csv")

    # Find emergency request
    request = requests[
        requests["request_id"] == request_id
    ]

    if request.empty:
        print("Emergency request not found!")
        return

    request_index = request.index[0]

    # Check request status
    if requests.loc[request_index, "status"] != "Pending":
        print("Emergency request is not pending!")
        return

    emergency = request.iloc[0]

    print("\nFINDING NEAREST AVAILABLE AMBULANCE")
    print("-----------------------------------")

    # Find nearest ambulance
    result = find_nearest_ambulance(G, emergency)

    if result is None:
        print("Ambulance assignment failed!")
        return

    ambulance_id, distance = result

    # Update ambulance status
    ambulances.loc[
        ambulances["ambulance_id"] == ambulance_id,
        "status"
    ] = "busy"

    # Update emergency status
    requests.loc[
        request_index,
        "status"
    ] = "Assigned"

    # Store assigned ambulance ID
    requests.loc[
        request_index,
        "assigned_ambulance"
    ] = ambulance_id

    # Save updated databases
    ambulances.to_csv(
        "data/ambulances.csv",
        index=False
    )

    requests.to_csv(
        "data/emergency_requests.csv",
        index=False
    )

    print("\nAMBULANCE ASSIGNED SUCCESSFULLY!")
    print("--------------------------------")
    print("Request ID:", request_id)
    print("Assigned Ambulance:", ambulance_id)
    print("Shortest Distance:", round(distance, 2), "meters")
