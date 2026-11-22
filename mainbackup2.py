
import streamlit as st
import folium
import osmnx as ox
import pandas as pd
import math

from streamlit_folium import st_folium
from io import StringIO
from contextlib import redirect_stdout

from modules.emergency_manager import submit_request
from algorithms.ambulance_assignment import assign_ambulance
from algorithms.hospital_selection import find_nearest_hospital


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Emergency Response System",
    page_icon="🚑",
    layout="wide"
)

st.title("🚑 Intelligent Emergency Response System")
st.caption("Emergency Response Optimization - Rajshahi City")


# ==========================================
# FILE PATHS
# ==========================================

AMBULANCE_FILE = "data/ambulances.csv"
HOSPITAL_FILE = "data/hospitals.csv"
REQUEST_FILE = "data/emergency_requests.csv"
GRAPH_FILE = "data/rajshahi_roads.graphml"


# ==========================================
# LOAD ROAD NETWORK
# ==========================================

@st.cache_resource
def load_graph():
    return ox.load_graphml(GRAPH_FILE)


G = load_graph()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def calculate_distance(lat1, lon1, lat2, lon2):

    radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    return 2 * radius * math.asin(math.sqrt(a))


def get_next_request_id():

    requests = pd.read_csv(REQUEST_FILE)

    if requests.empty:
        return "E001"

    numbers = []

    for request_id in requests["request_id"]:
        try:
            numbers.append(int(request_id[1:]))
        except (ValueError, TypeError):
            continue

    next_number = max(numbers, default=0) + 1

    return f"E{next_number:03d}"


# ==========================================
# LOAD DATABASES
# ==========================================

ambulances = pd.read_csv(AMBULANCE_FILE)
hospitals = pd.read_csv(HOSPITAL_FILE)
requests = pd.read_csv(REQUEST_FILE)


# ==========================================
# DASHBOARD METRICS
# ==========================================

st.subheader("System Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Ambulances",
    len(ambulances)
)

col2.metric(
    "Available Ambulances",
    len(ambulances[ambulances["status"] == "available"])
)

col3.metric(
    "Total Hospitals",
    len(hospitals)
)

col4.metric(
    "Pending Emergencies",
    len(requests[requests["status"] == "Pending"])
)

st.divider()


# ==========================================
# INTERACTIVE MAP
# ==========================================

st.subheader("📍 Select Emergency Location")

st.write(
    "Click anywhere on the map to select "
    "the emergency location."
)

DEFAULT_LAT = 24.3745
DEFAULT_LON = 88.6042

if "selected_location" not in st.session_state:
    st.session_state.selected_location = None

selected = st.session_state.selected_location

if selected is not None:
    map_center = [
        selected["lat"],
        selected["lng"]
    ]
    zoom = 16
else:
    map_center = [
        DEFAULT_LAT,
        DEFAULT_LON
    ]
    zoom = 13


m = folium.Map(
    location=map_center,
    zoom_start=zoom,
    tiles="OpenStreetMap",
    control_scale=True
)


# Hospital markers
for _, hospital in hospitals.iterrows():

    folium.Marker(
        location=[
            hospital["latitude"],
            hospital["longitude"]
        ],
        popup=hospital["name"],
        tooltip="Hospital",
        icon=folium.Icon(
            color="blue",
            icon="plus-sign"
        )
    ).add_to(m)


# Ambulance markers
for _, ambulance in ambulances.iterrows():

    color = (
        "green"
        if ambulance["status"] == "available"
        else "gray"
    )

    folium.Marker(
        location=[
            ambulance["latitude"],
            ambulance["longitude"]
        ],
        popup=(
            f"Ambulance: {ambulance['ambulance_id']} "
            f"<br>Status: {ambulance['status']}"
        ),
        tooltip=ambulance["ambulance_id"],
        icon=folium.Icon(
            color=color,
            icon="info-sign"
        )
    ).add_to(m)


# Selected emergency marker
if selected is not None:

    folium.Marker(
        location=[
            selected["lat"],
            selected["lng"]
        ],
        popup="Selected Emergency Location",
        tooltip="Emergency Location",
        icon=folium.Icon(
            color="red",
            icon="info-sign"
        )
    ).add_to(m)


# Display map
map_data = st_folium(
    m,
    width=1100,
    height=550,
    returned_objects=["last_clicked"],
    key="emergency_location_map"
)


# Capture map click
if map_data and map_data.get("last_clicked"):

    clicked = map_data["last_clicked"]

    new_location = {
        "lat": clicked["lat"],
        "lng": clicked["lng"]
    }

    if new_location != st.session_state.selected_location:

        st.session_state.selected_location = new_location
        st.rerun()


# Display selected location
selected = st.session_state.selected_location

if selected is not None:

    st.success("Emergency location selected!")

    col1, col2 = st.columns(2)

    col1.metric(
        "Latitude",
        f"{selected['lat']:.6f}"
    )

    col2.metric(
        "Longitude",
        f"{selected['lng']:.6f}"
    )

    if st.button("Clear Selected Location"):

        st.session_state.selected_location = None
        st.rerun()

else:

    st.info("Click on the map to select a location.")


st.divider()


# ==========================================
# EMERGENCY SUBMISSION
# ==========================================

st.subheader("🚨 Submit Emergency Request")

severity = st.selectbox(
    "Emergency Severity",
    ["Critical", "High", "Normal"]
)


if st.button(
    "Submit Emergency",
    type="primary",
    disabled=(selected is None)
):

    latitude = selected["lat"]
    longitude = selected["lng"]

    # Find nearest road node
    nearest_node = ox.distance.nearest_nodes(
        G,
        X=longitude,
        Y=latitude
    )

    node_data = G.nodes[nearest_node]

    snap_distance = calculate_distance(
        latitude,
        longitude,
        node_data["y"],
        node_data["x"]
    )

    request_id = get_next_request_id()

    # Submit emergency
    submit_request(
        request_id,
        latitude,
        longitude,
        severity
    )

    # Update nearest road node
    updated_requests = pd.read_csv(REQUEST_FILE)

    request_index = updated_requests[
        updated_requests["request_id"] == request_id
    ].index[0]

    updated_requests.loc[
        request_index,
        "nearest_node"
    ] = nearest_node

    updated_requests.loc[
        request_index,
        "snap_distance_m"
    ] = round(snap_distance, 2)

    updated_requests.to_csv(
        REQUEST_FILE,
        index=False
    )

    st.session_state.selected_location = None

    st.success(
        f"Emergency request {request_id} submitted successfully!"
    )

    st.rerun()


st.divider()


# ==========================================
# AMBULANCE ASSIGNMENT
# ==========================================

st.subheader("🚑 Automatic Ambulance Assignment")

requests = pd.read_csv(REQUEST_FILE)

pending_requests = requests[
    requests["status"] == "Pending"
].copy()


# Emergency priority
priority_order = {
    "Critical": 1,
    "High": 2,
    "Normal": 3
}

pending_requests["priority"] = (
    pending_requests["severity"].map(priority_order)
)

pending_requests = pending_requests.sort_values(
    "priority"
)


if not pending_requests.empty:

    request_options = pending_requests[
        "request_id"
    ].tolist()

    selected_request = st.selectbox(
        "Select Emergency Request",
        request_options
    )

    if st.button("Assign Nearest Ambulance"):

        output = StringIO()

        with redirect_stdout(output):

            assign_ambulance(
                G,
                selected_request
            )

        result = output.getvalue()

        st.session_state.assignment_output = result

        # Find nearest hospital after successful assignment
        if "AMBULANCE ASSIGNED SUCCESSFULLY" in result:

            updated_requests = pd.read_csv(REQUEST_FILE)

            emergency = updated_requests[
                updated_requests["request_id"] == selected_request
            ].iloc[0]

            hospital_output = StringIO()

            with redirect_stdout(hospital_output):

                hospital_result = find_nearest_hospital(
                    G,
                    emergency
                )

            st.session_state.hospital_output = (
                hospital_output.getvalue()
            )

            st.session_state.hospital_result = hospital_result

        st.rerun()

else:

    st.info("No pending emergency requests.")


# ==========================================
# DISPLAY AMBULANCE RESULT
# ==========================================

if "assignment_output" in st.session_state:

    st.text(
        st.session_state.assignment_output
    )

    if "AMBULANCE ASSIGNED SUCCESSFULLY" in (
        st.session_state.assignment_output
    ):

        st.success("Ambulance assigned successfully!")


# ==========================================
# DISPLAY HOSPITAL RESULT
# ==========================================

if "hospital_result" in st.session_state:

    st.divider()

    st.subheader("🏥 Nearest Available Hospital")

    hospital_result = st.session_state.hospital_result

    if hospital_result is not None:

        hospital_name, distance = hospital_result

        st.success("Hospital selected successfully!")

        col1, col2 = st.columns(2)

        col1.metric(
            "Selected Hospital",
            hospital_name
        )

        col2.metric(
            "Road Distance",
            f"{distance / 1000:.2f} km"
        )

        with st.expander("View Hospital Distance Calculations"):

            st.text(
                st.session_state.hospital_output
            )

    else:

        st.warning(
            "No available or reachable hospital found."
        )

        st.text(
            st.session_state.hospital_output
        )


st.divider()


# ==========================================
# EMERGENCY DATABASE
# ==========================================

st.subheader("📋 Emergency Requests")

requests = pd.read_csv(REQUEST_FILE)

st.dataframe(
    requests,
    use_container_width=True,
    hide_index=True
)


# ==========================================
# PROJECT ALGORITHMS
# ==========================================

st.divider()

st.subheader("Algorithms Used")

st.write("""
- Dijkstra's Algorithm - Shortest road distance
- Greedy Algorithm - Ambulance assignment
- Dynamic Programming - Resource allocation
- BFS - Road network exploration
- Emergency Severity Priority - Request prioritization
""")
