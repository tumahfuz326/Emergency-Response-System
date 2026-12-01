
from supabase_client import supabase
from algorithms.dijkstra import dijkstra


# Find the nearest available hospital
def find_nearest_hospital(G, emergency):

    # Load hospitals from Supabase
    response = (
        supabase.table("hospitals")
        .select("*")
        .eq("emergency_available", True)
        .gt("available_beds", 0)
        .execute()
    )

    available = response.data

    if not available:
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
    for hospital in available:

        hospital_node = int(hospital["nearest_node"])

        distance = distances.get(
            hospital_node,
            float("inf")
        )

        print(
            hospital["hospital_name"],
            "Distance:",
            round(distance, 2),
            "meters"
        )

        if distance < minimum_distance:
            minimum_distance = distance
            best_hospital = hospital["hospital_name"]

    if best_hospital is None or minimum_distance == float("inf"):
        print("No reachable hospital found!")
        return None

    return best_hospital, minimum_distance
