
from supabase_client import supabase


# Load ambulance database
def load_ambulances():
    response = (
        supabase.table("ambulances")
        .select("*")
        .execute()
    )

    return response.data


# Get only available ambulances
def get_available_ambulances():

    ambulances = load_ambulances()

    return [
        ambulance for ambulance in ambulances
        if ambulance["status"] == "available"
    ]


# Register a new ambulance
def register_ambulance(ambulance_id, latitude, longitude):

    existing = (
        supabase.table("ambulances")
        .select("ambulance_id")
        .eq("ambulance_id", ambulance_id)
        .execute()
    )

    if existing.data:
        print("Ambulance ID already exists!")
        return

    new_ambulance = {
        "ambulance_id": ambulance_id,
        "latitude": latitude,
        "longitude": longitude,
        "status": "available"
    }

    supabase.table("ambulances").insert(
        new_ambulance
    ).execute()

    print("Ambulance registered successfully!")


# Update ambulance status
def update_status(ambulance_id, new_status):

    if new_status not in ["available", "busy"]:
        print("Invalid status!")
        return

    existing = (
        supabase.table("ambulances")
        .select("ambulance_id")
        .eq("ambulance_id", ambulance_id)
        .execute()
    )

    if not existing.data:
        print("Ambulance not found!")
        return

    (
        supabase.table("ambulances")
        .update({"status": new_status})
        .eq("ambulance_id", ambulance_id)
        .execute()
    )

    print("Ambulance status updated successfully!")
