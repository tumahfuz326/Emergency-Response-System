
import pandas as pd

FILE_PATH = "data/emergency_requests.csv"


# Load emergency requests
def load_requests():
    return pd.read_csv(FILE_PATH)


# Submit a new emergency request
def submit_request(request_id, latitude, longitude, severity):

    df = load_requests()

    if request_id in df["request_id"].values:
        print("Request ID already exists!")
        return

    if severity not in ["Critical", "High", "Normal"]:
        print("Invalid severity!")
        return

    new_request = {
        "request_id": request_id,
        "latitude": latitude,
        "longitude": longitude,
        "severity": severity,
        "status": "Pending"
    }

    df.loc[len(df)] = new_request
    df.to_csv(FILE_PATH, index=False)

    print("Emergency request submitted successfully!")


# Get pending requests by priority
def get_pending_requests():

    df = load_requests()

    priority = {
        "Critical": 1,
        "High": 2,
        "Normal": 3
    }

    df = df[df["status"] == "Pending"].copy()

    df["priority"] = df["severity"].map(priority)

    df = df.sort_values("priority")

    return df.drop(columns=["priority"])
