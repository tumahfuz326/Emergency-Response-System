
import pandas as pd

FILE_PATH = "data/ambulances.csv"


# Load ambulance database
def load_ambulances():
    return pd.read_csv(FILE_PATH)


# Get only available ambulances
def get_available_ambulances():
    df = load_ambulances()
    return df[df["status"] == "available"]


# Register a new ambulance
def register_ambulance(ambulance_id, latitude, longitude):

    df = load_ambulances()

    if ambulance_id in df["ambulance_id"].values:
        print("Ambulance ID already exists!")
        return

    new_ambulance = {
        "ambulance_id": ambulance_id,
        "latitude": latitude,
        "longitude": longitude,
        "status": "available"
    }

    df.loc[len(df)] = new_ambulance
    df.to_csv(FILE_PATH, index=False)

    print("Ambulance registered successfully!")


# Update ambulance status
def update_status(ambulance_id, new_status):

    if new_status not in ["available", "busy"]:
        print("Invalid status!")
        return

    df = load_ambulances()

    if ambulance_id not in df["ambulance_id"].values:
        print("Ambulance not found!")
        return

    df.loc[df["ambulance_id"] == ambulance_id, "status"] = new_status

    df.to_csv(FILE_PATH, index=False)

    print("Ambulance status updated successfully!")

