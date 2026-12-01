
from supabase_client import supabase


# Load all emergency requests
def load_requests():
    response = (
        supabase.table("emergency_requests")
        .select("*")
        .execute()
    )

    return response.data


# Submit a new emergency request
def submit_request(request_id, latitude, longitude, severity):

    if severity not in ["Critical", "High", "Normal"]:
        print("Invalid severity!")
        return

    existing = (
        supabase.table("emergency_requests")
        .select("request_id")
        .eq("request_id", request_id)
        .execute()
    )

    if existing.data:
        print("Request ID already exists!")
        return

    new_request = {
        "request_id": request_id,
        "latitude": latitude,
        "longitude": longitude,
        "severity": severity,
        "status": "Pending"
    }

    supabase.table("emergency_requests").insert(
        new_request
    ).execute()

    print("Emergency request submitted successfully!")


# Get pending requests by priority
def get_pending_requests():

    requests = load_requests()

    priority = {
        "Critical": 1,
        "High": 2,
        "Normal": 3
    }

    pending = [
        request for request in requests
        if request["status"] == "Pending"
    ]

    pending.sort(
        key=lambda request: priority.get(
            request["severity"], 4
        )
    )

    return pending
