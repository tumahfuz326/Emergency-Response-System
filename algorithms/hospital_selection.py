
import pandas as pd
from algorithms.dijkstra import dijkstra


# Find the nearest available hospital
def find_nearest_hospital(G, emergency):

    # Load hospital database
    hospitals = pd.read_csv("data/hospitals.csv")

    # Select hospitals with emergency services and available beds
    available = hospitals[
        (hospitals["emergency_available"] == True) &
        (hospitals["available_beds"] > 0)
    ]

    if available.empty:
        print("No available hospitals!")
        return None

    emergency_node = int(emergency["nearest_node"])

    # Run Dijkstra from emergency location
    distances, previous = dijkstra(G, emergency_node)

    best_hospital = None
    minimum_distance = float("inf")

    print("\nHOSPITAL DISTANCES")
    print("------------------")

    # Check every available hospital
    for index, hospital in available.iterrows():

        hospital_node = int(hospital["nearest_node"])

        distance = distances.get(
            hospital_node,
            float("inf")
        )

        print(
            hospital["name"],
            "Distance:",
            round(distance, 2),
            "meters"
        )

        if distance < minimum_distance:
            minimum_distance = distance
            best_hospital = hospital["name"]

    if best_hospital is None or minimum_distance == float("inf"):
        print("No reachable hospital found!")
        return None

    return best_hospital, minimum_distance
