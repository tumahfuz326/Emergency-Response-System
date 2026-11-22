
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
from algorithms.dijkstra import dijkstra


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

    return f"E{max(numbers, default=0) + 1:03d}"


# ==========================================
# DIJKSTRA ROUTE RECONSTRUCTION
# ==========================================

def get_route_coordinates(start_node, end_node):

    start_node = int(start_node)
    end_node = int(end_node)

    distances, previous = dijkstra(G, start_node)

    if distances.get(end_node, float("inf")) == float("inf"):
        return []

    path = []
    current = end_node

    while current is not None:

        path.append(current)

        if current == start_node:
            break

        current = previous.get(current)

    if not path or path[-1] != start_node:
        return []

    path.reverse()

    coordinates = []

    for node in path:

        coordinates.append([
            G.nodes[node]["y"],
            G.nodes[node]["x"]
        ])

    return coordinates


# ==========================================
# SESSION STATE
# ==========================================

if "selected_location" not in st.session_state:
    st.session_state.selected_location = None

if "assignment_output" not in st.session_state:
    st.session_state.assignment_output = None

if "hospital_output" not in st.session_state:
    st.session_state.hospital_output = None

if "hospital_result" not in st.session_state:
    st.session_state.hospital_result = None

if "route_details" not in st.session_state:
    st.session_state.route_details = None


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

st.subheader("📍 Rajshahi Emergency Map")

st.write(
    "Click anywhere on the map to select an emergency location."
)

DEFAULT_LAT = 24.3745
DEFAULT_LON = 88.6042

selected = st.session_state.selected_location
route_details = st.session_state.route_details

if selected is not None:

    map_center = [
        selected["lat"],
        selected["lng"]
    ]

elif route_details is not None:

    map_center = route_details["emergency_location"]

else:

    map_center = [
        DEFAULT_LAT,
        DEFAULT_LON
    ]


m = folium.Map(
    location=map_center,
    zoom_start=14,
    tiles="OpenStreetMap",
    control_scale=True
)


# ==========================================
# HOSPITAL MARKERS
# ==========================================

for _, hospital in hospitals.iterrows():

    folium.Marker(
        location=[
            hospital["latitude"],
            hospital["longitude"]
        ],
        popup=hospital["name"],
        tooltip=hospital["name"],
        icon=folium.Icon(
            color="blue",
            icon="plus-sign"
        )
    ).add_to(m)


# ==========================================
# AMBULANCE MARKERS
# ==========================================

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


# ==========================================
# SELECTED EMERGENCY MARKER
# ==========================================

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


# ==========================================
# DISPLAY ROUTES
# ==========================================

if route_details is not None:

    ambulance_route = route_details["ambulance_route"]
    hospital_route = route_details["hospital_route"]

    # Ambulance to emergency
    if ambulance_route:

        folium.PolyLine(
            locations=ambulance_route,
            color="green",
            weight=6,
            opacity=0.8,
            tooltip="Ambulance to Emergency"
        ).add_to(m)

    # Emergency to hospital
    if hospital_route:

        folium.PolyLine(
            locations=hospital_route,
            color="blue",
            weight=6,
            opacity=0.8,
            tooltip="Emergency to Hospital"
        ).add_to(m)

    # Emergency marker
    folium.Marker(
        location=route_details["emergency_location"],
        popup="Emergency Location",
        tooltip="Emergency",
        icon=folium.Icon(
            color="red",
            icon="warning-sign"
        )
    ).add_to(m)

    # Selected hospital marker
    folium.Marker(
        location=route_details["hospital_location"],
        popup=route_details["hospital_name"],
        tooltip="Selected Hospital",
        icon=folium.Icon(
            color="purple",
            icon="plus-sign"
        )
    ).add_to(m)

    # Assigned ambulance marker
    folium.Marker(
        location=route_details["ambulance_location"],
        popup=route_details["ambulance_id"],
        tooltip="Assigned Ambulance",
        icon=folium.Icon(
            color="green",
            icon="info-sign"
        )
    ).add_to(m)


# ==========================================
# MAP DISPLAY
# ==========================================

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


# ==========================================
# DISPLAY SELECTED LOCATION
# ==========================================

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


# ==========================================
# ROUTE LEGEND
# ==========================================

if route_details is not None:

    st.markdown("### Map Route Legend")

    col1, col2 = st.columns(2)

    col1.markdown("🟢 **Ambulance → Emergency**")
    col2.markdown("🔵 **Emergency → Hospital**")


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

    submit_request(
        request_id,
        latitude,
        longitude,
        severity
    )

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

    # Clear old route when a new emergency is submitted
    st.session_state.route_details = None
    st.session_state.assignment_output = None
    st.session_state.hospital_output = None
    st.session_state.hospital_result = None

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

        st.session_state.hospital_result = None
        st.session_state.hospital_output = None
        st.session_state.route_details = None

        # Continue only after successful assignment
        if "AMBULANCE ASSIGNED SUCCESSFULLY" in result:

            updated_requests = pd.read_csv(REQUEST_FILE)
            updated_ambulances = pd.read_csv(AMBULANCE_FILE)

            emergency = updated_requests[
                updated_requests["request_id"] == selected_request
            ].iloc[0]

            ambulance_id = emergency["assigned_ambulance"]

            ambulance = updated_ambulances[
                updated_ambulances["ambulance_id"] == ambulance_id
            ].iloc[0]

            # Find nearest hospital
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

            # Build routes only if a hospital was found
            if hospital_result is not None:

                hospital_name, hospital_distance = hospital_result

                hospital_row = hospitals[
                    hospitals["name"] == hospital_name
                ]

                if not hospital_row.empty:

                    hospital = hospital_row.iloc[0]

                    ambulance_node = int(ambulance["nearest_node"])
                    emergency_node = int(emergency["nearest_node"])
                    hospital_node = int(hospital["nearest_node"])

                    ambulance_route = get_route_coordinates(
                        ambulance_node,
                        emergency_node
                    )

                    hospital_route = get_route_coordinates(
                        emergency_node,
                        hospital_node
                    )

                    st.session_state.route_details = {

                        "request_id": selected_request,

                        "ambulance_id": ambulance_id,

                        "hospital_name": hospital_name,

                        "ambulance_route": ambulance_route,

                        "hospital_route": hospital_route,

                        "ambulance_location": [
                            ambulance["latitude"],
                            ambulance["longitude"]
                        ],

                        "emergency_location": [
                            emergency["latitude"],
                            emergency["longitude"]
                        ],

                        "hospital_location": [
                            hospital["latitude"],
                            hospital["longitude"]
                        ],

                        "ambulance_distance": (
                            ambulance_route
                        ),

                        "hospital_distance": (
                            hospital_distance
                        )
                    }

        st.rerun()

else:

    st.info("No pending emergency requests.")


# ==========================================
# DISPLAY ASSIGNMENT RESULT
# ==========================================

if st.session_state.assignment_output is not None:

    st.subheader("Ambulance Assignment Result")

    st.text(st.session_state.assignment_output)

    if "AMBULANCE ASSIGNED SUCCESSFULLY" in (
        st.session_state.assignment_output
    ):

        st.success("Ambulance assigned successfully!")


# ==========================================
# DISPLAY HOSPITAL RESULT
# ==========================================

if st.session_state.hospital_result is not None:

    st.divider()

    st.subheader("🏥 Nearest Available Hospital")

    hospital_name, distance = st.session_state.hospital_result

    col1, col2 = st.columns(2)

    col1.metric(
        "Selected Hospital",
        hospital_name
    )

    col2.metric(
        "Road Distance",
        f"{distance / 1000:.2f} km"
    )

    st.success("Hospital selected successfully!")

    with st.expander("View Hospital Distance Calculations"):

        st.text(st.session_state.hospital_output)


# ==========================================
# ROUTE INFORMATION
# ==========================================

if st.session_state.route_details is not None:

    st.divider()

    st.subheader("🗺️ Calculated Routes")

    details = st.session_state.route_details

    col1, col2 = st.columns(2)

    col1.metric(
        "Ambulance to Emergency",
        f"{details['ambulance_distance'][-1][0]:.6f}, "
        f"{details['ambulance_distance'][-1][1]:.6f}"
        if details["ambulance_distance"]
        else "Route unavailable"
    )

    col2.metric(
        "Emergency to Hospital",
        f"{details['hospital_distance'] / 1000:.2f} km"
    )

    if not details["ambulance_route"]:
        st.warning("Ambulance route could not be displayed.")

    if not details["hospital_route"]:
        st.warning("Hospital route could not be displayed.")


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
- Dijkstra's Algorithm - Shortest road routes
- Greedy Algorithm - Ambulance assignment
- Dynamic Programming - Resource allocation
- BFS - Road network exploration
- Emergency Severity Priority - Request prioritization
""")
