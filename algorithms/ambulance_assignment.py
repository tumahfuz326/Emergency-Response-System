
import osmnx as ox

from supabase_client import supabase
from algorithms.dijkstra import dijkstra


def find_nearest_ambulance(G, emergency):

    response = (
        supabase.table("ambulances")
        .select("*")
        .eq("status", "available")
        .execute()
    )

    available = response.data

    if not available:
        print("No available ambulances!")
        return None

    emergency_node = int(emergency["nearest_node"])

    best_ambulance = None
    minimum_distance = float("inf")

    for ambulance in available:

        if ambulance["nearest_node"] is None:
            print(
                ambulance["ambulance_id"],
                "has no road-network node. Skipping."
            )
            continue

        ambulance_node = int(ambulance["nearest_node"])

        distances, previous = dijkstra(G, ambulance_node)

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

        if distance < minimum_distance:
            minimum_distance = distance
            best_ambulance = ambulance["ambulance_id"]

    if best_ambulance is None:
        print("No reachable ambulance found!")
        return None

    return best_ambulance, minimum_distance


def assign_ambulance(G, request_id):

    response = (
        supabase.table("emergency_requests")
        .select("*")
        .eq("request_id", request_id)
        .execute()
    )

    if not response.data:
        print("Emergency request not found!")
        return

    emergency = response.data[0]

    if emergency["status"] != "Pending":
        print("Emergency request is not pending!")
        return

    # ==========================================
    # FIND EMERGENCY ROAD-NETWORK NODE
    # ==========================================

    if emergency["nearest_node"] is None:

        print("\nFINDING NEAREST ROAD NODE")
        print("-------------------------")

        emergency_node = ox.distance.nearest_nodes(
            G,
            X=float(emergency["longitude"]),
            Y=float(emergency["latitude"])
        )

        # Save the node in Supabase
        supabase.table("emergency_requests").update({
            "nearest_node": int(emergency_node)
        }).eq("request_id", request_id).execute()

        emergency["nearest_node"] = int(emergency_node)

        print("Emergency Road Node:", emergency_node)

    # ==========================================
    # FIND NEAREST AVAILABLE AMBULANCE
    # ==========================================

    print("\nFINDING NEAREST AVAILABLE AMBULANCE")
    print("-----------------------------------")

    result = find_nearest_ambulance(G, emergency)

    if result is None:
        print("Ambulance assignment failed!")
        return

    ambulance_id, distance = result

    # ==========================================
    # UPDATE AMBULANCE STATUS
    # ==========================================

    ambulance_update = (
        supabase.table("ambulances")
        .update({"status": "busy"})
        .eq("ambulance_id", ambulance_id)
        .eq("status", "available")
        .execute()
    )

    if not ambulance_update.data:
        print("Ambulance is no longer available!")
        return

    # ==========================================
    # UPDATE EMERGENCY STATUS
    # ==========================================

    emergency_update = (
        supabase.table("emergency_requests")
        .update({
            "status": "Assigned",
            "assigned_ambulance": ambulance_id
        })
        .eq("request_id", request_id)
        .eq("status", "Pending")
        .execute()
    )

    if not emergency_update.data:
        print("Emergency status update failed!")
        return

    print("\nAMBULANCE ASSIGNED SUCCESSFULLY!")
    print("--------------------------------")
    print("Request ID:", request_id)
    print("Assigned Ambulance:", ambulance_id)
    print("Shortest Distance:", round(distance, 2), "meters")
