
import sys
import os
from pathlib import Path

# ==========================================
# PROJECT PATH
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ==========================================
# IMPORTS
# ==========================================

import streamlit as st
import folium
import osmnx as ox
import pandas as pd
import math

from streamlit_folium import st_folium
from io import StringIO
from contextlib import redirect_stdout

from dotenv import load_dotenv
from streamlit_cookies_manager import EncryptedCookieManager

from supabase_client import supabase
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


# ==========================================
# MODERN UI STYLING
# ==========================================

st.markdown("""
<style>

/* GLOBAL BACKGROUND */

.stApp {
    background: linear-gradient(
        135deg,
        #eaf4ff 0%,
        #dceeff 50%,
        #edf6ff 100%
    ) !important;
    color: #000000 !important;
}

.block-container {
    max-width: 1400px;
    padding: 2rem 3rem 3rem 3rem;
}

/* GENERAL TEXT */

.stApp p,
.stApp label,
.stApp li,
.stApp small,
.stApp [data-testid="stMarkdownContainer"] p {
    color: #000000 !important;
}

/* HEADINGS */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5 {
    color: #15345b !important;
    font-weight: 750 !important;
}

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #ffffff !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #000000 !important;
}

/* WHITE CARDS */

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 17px !important;
    padding: 1rem !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.045);
}

div[data-testid="stVerticalBlockBorderWrapper"] > div {
    background: #ffffff !important;
}

/* TEXT INPUTS */

.stTextInput input {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}

.stTextInput input::placeholder {
    color: #555555 !important;
    opacity: 1 !important;
}

.stTextInput label,
.stSelectbox label,
.stRadio label,
.stNumberInput label {
    color: #000000 !important;
    font-weight: 600 !important;
}

/* SELECT BOXES */

.stApp div[data-baseweb="select"] {
    background-color: #ffffff !important;
}

.stApp div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important;
}

.stApp div[data-baseweb="select"] span {
    color: #000000 !important;
}

.stApp div[data-baseweb="select"] svg {
    fill: #000000 !important;
}

/* DROPDOWN MENU */

div[data-baseweb="popover"],
div[data-baseweb="menu"],
div[role="listbox"] {
    background-color: #ffffff !important;
}

div[role="option"] {
    background-color: #ffffff !important;
    color: #000000 !important;
}

div[role="option"] * {
    color: #000000 !important;
}

/* RADIO BUTTONS AND CHECKBOXES */

.stRadio div[role="radiogroup"] label,
.stCheckbox label {
    color: #000000 !important;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    min-height: 45px;
    border-radius: 11px !important;
    font-weight: 650 !important;
    transition: all 0.2s ease;
}

/* PRIMARY BUTTONS */

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
}

.stButton > button[kind="primary"] *,
.stFormSubmitButton > button[kind="primary"] * {
    color: #ffffff !important;
}

.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background: #1d4ed8 !important;
    box-shadow: 0 5px 14px rgba(37, 99, 235, 0.2);
}

/* SECONDARY BUTTONS */

.stButton > button[kind="secondary"],
.stFormSubmitButton > button[kind="secondary"] {
    background: #ffffff !important;
    color: #000000 !important;
    border: 1px solid #cbd5e1 !important;
}

.stButton > button[kind="secondary"] *,
.stFormSubmitButton > button[kind="secondary"] * {
    color: #000000 !important;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: #ffffff !important;
    padding: 1rem;
    border: 1px solid #dce8f5;
    border-radius: 13px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] *,
div[data-testid="stMetricLabel"] {
    color: #000000 !important;
}

/* DATAFRAMES AND TABLES */

div[data-testid="stDataFrame"] {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 12px !important;
    overflow: hidden;
}

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 13px;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary * {
    color: #15345b !important;
    font-weight: 600;
}

/* ALERTS */

div[data-testid="stAlert"] {
    background-color: #26364b !important;
    border: 1px solid #26364b !important;
    border-radius: 12px;
}

div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: #ffffff !important;
}

/* CAPTIONS */

.stCaption,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #404040 !important;
}

/* DIVIDERS */

hr {
    border-color: #cbdff2 !important;
}

/* MAP */

iframe {
    border-radius: 13px;
}

/* AMBULANCE ASSIGNMENT RESULT */

div[data-testid="stCodeBlock"] {
    background-color: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 12px !important;
    margin-top: 10px;
    margin-bottom: 15px;
}

div[data-testid="stCodeBlock"] pre,
div[data-testid="stCodeBlock"] code {
    color: #000000 !important;
    background-color: #ffffff !important;
    white-space: pre-wrap !important;
    overflow-wrap: anywhere !important;
    font-size: 14px !important;
    font-family: monospace !important;
}

/* MOBILE RESPONSIVENESS */

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================
# ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(PROJECT_ROOT / ".env")

COOKIE_PASSWORD = os.getenv("COOKIE_PASSWORD")

if not COOKIE_PASSWORD:
    st.error("COOKIE_PASSWORD not found in .env!")
    st.stop()


# ==========================================
# COOKIE MANAGER
# ==========================================

cookies = EncryptedCookieManager(
    prefix="manager_emergency_",
    password=COOKIE_PASSWORD
)

if not cookies.ready():
    st.stop()


# ==========================================
# PAGE HEADER
# ==========================================

st.title("🚑 Intelligent Emergency Response System")
st.caption("Emergency Response Optimization - Rajshahi City")


# ==========================================
# MANAGER SESSION STATE
# ==========================================

if "manager_access_token" not in st.session_state:
    st.session_state.manager_access_token = None


# ==========================================
# RESTORE MANAGER SESSION
# ==========================================

if st.session_state.manager_access_token is None:

    saved_access_token = cookies.get("access_token")
    saved_refresh_token = cookies.get("refresh_token")

    if saved_access_token and saved_refresh_token:

        try:

            response = supabase.auth.set_session(
                saved_access_token,
                saved_refresh_token
            )

            if response.session:

                st.session_state.manager_access_token = (
                    response.session.access_token
                )

                cookies["access_token"] = (
                    response.session.access_token
                )

                cookies["refresh_token"] = (
                    response.session.refresh_token
                )

                cookies.save()

        except Exception:

            cookies["access_token"] = ""
            cookies["refresh_token"] = ""

            cookies.save()

            st.session_state.manager_access_token = None


# ==========================================
# MANAGER LOGIN
# ==========================================

if st.session_state.manager_access_token is None:

    st.subheader("Manager Login")

    with st.form("manager_login_form"):

        email = st.text_input("Manager email")

        password = st.text_input(
            "Password",
            type="password"
        )

        login_clicked = st.form_submit_button("Login")

    if login_clicked:

        try:

            response = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })

            st.session_state.manager_access_token = (
                response.session.access_token
            )

            cookies["access_token"] = (
                response.session.access_token
            )

            cookies["refresh_token"] = (
                response.session.refresh_token
            )

            cookies.save()

            st.rerun()

        except Exception:

            st.error(
                "Login failed. Please check your email and password."
            )

    st.info(
        "Please log in with your manager account to open the dashboard."
    )

    st.stop()


# ==========================================
# REAPPLY MANAGER AUTHENTICATION
# ==========================================

supabase.postgrest.auth(
    st.session_state.manager_access_token
)


# ==========================================
# REFRESH AND LOGOUT
# ==========================================

if st.sidebar.button("🔄 Refresh Dashboard"):
    st.rerun()


if st.sidebar.button("Logout"):

    try:
        supabase.auth.sign_out()

    finally:

        st.session_state.manager_access_token = None

        cookies["access_token"] = ""
        cookies["refresh_token"] = ""

        cookies.save()

        st.rerun()


# ==========================================
# FILE PATHS
# ==========================================

GRAPH_FILE = str(
    PROJECT_ROOT / "data" / "rajshahi_roads.graphml"
)


# ==========================================
# LOAD ROAD NETWORK
# ==========================================

@st.cache_resource
def load_graph():
    return ox.load_graphml(GRAPH_FILE)


G = load_graph()


# ==========================================
# LOAD DATABASE TABLES
# ==========================================

def load_table(table_name):

    response = (
        supabase.table(table_name)
        .select("*")
        .execute()
    )

    return pd.DataFrame(response.data)


def load_dashboard_data():

    ambulances = load_table("ambulances")
    hospitals = load_table("hospitals")
    requests = load_table("emergency_requests")

    if "hospital_name" in hospitals.columns:

        hospitals = hospitals.rename(
            columns={"hospital_name": "name"}
        )

    return ambulances, hospitals, requests


try:

    ambulances, hospitals, requests = load_dashboard_data()

except Exception as error:

    st.error(
        f"Could not load dashboard data from Supabase: {error}"
    )

    st.stop()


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


def get_next_request_id(requests_df):

    if requests_df.empty or "request_id" not in requests_df.columns:
        return "E001"

    numbers = []

    for request_id in requests_df["request_id"]:

        try:
            numbers.append(int(str(request_id)[1:]))

        except (ValueError, TypeError):
            continue

    return f"E{max(numbers, default=0) + 1:03d}"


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

    return [
        [
            G.nodes[node]["y"],
            G.nodes[node]["x"]
        ]
        for node in path
    ]


def get_road_distance(start_node, end_node):

    distances, _ = dijkstra(G, int(start_node))

    return distances.get(
        int(end_node),
        float("inf")
    )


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
# DASHBOARD METRICS
# ==========================================

st.subheader("System Overview")

col1, col2, col3, col4 = st.columns(4)

available_count = (
    len(ambulances[ambulances["status"] == "available"])
    if not ambulances.empty else 0
)

pending_count = (
    len(requests[requests["status"] == "Pending"])
    if not requests.empty else 0
)

col1.metric("Total Ambulances", len(ambulances))
col2.metric("Available Ambulances", available_count)
col3.metric("Total Hospitals", len(hospitals))
col4.metric("Pending Emergencies", pending_count)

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


# HOSPITAL MARKERS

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


# AMBULANCE MARKERS

for _, ambulance in ambulances.iterrows():

    color = (
        "green"
        if ambulance["status"] == "available"
        else "gray"
    )

    last_updated = ambulance.get("last_updated")

    if pd.notna(last_updated):
        update_time = str(last_updated)
    else:
        update_time = "Not updated yet"

    nearest_node = ambulance.get("nearest_node")

    if pd.isna(nearest_node):
        nearest_node = "Not available"

    snap_distance = ambulance.get("snap_distance_m")

    if pd.isna(snap_distance):
        snap_distance = "Not available"

    folium.Marker(
        location=[
            float(ambulance["latitude"]),
            float(ambulance["longitude"])
        ],
        popup=f"""
            <b>Ambulance:</b> {ambulance['ambulance_id']}<br>
            <b>Status:</b> {ambulance['status']}<br>
            <b>Nearest Road Node:</b> {nearest_node}<br>
            <b>Snap Distance:</b> {snap_distance} m<br>
            <b>Last Updated:</b> {update_time}
        """,
        tooltip=ambulance["ambulance_id"],
        icon=folium.Icon(
            color=color,
            icon="info-sign"
        )
    ).add_to(m)


# SELECTED EMERGENCY MARKER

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


# DISPLAY CALCULATED ROUTES

if route_details is not None:

    ambulance_route = route_details["ambulance_route"]
    hospital_route = route_details["hospital_route"]

    if ambulance_route:

        folium.PolyLine(
            locations=ambulance_route,
            color="green",
            weight=6,
            opacity=0.8,
            tooltip="Ambulance to Emergency"
        ).add_to(m)

    if hospital_route:

        folium.PolyLine(
            locations=hospital_route,
            color="blue",
            weight=6,
            opacity=0.8,
            tooltip="Emergency to Hospital"
        ).add_to(m)

    folium.Marker(
        location=route_details["emergency_location"],
        popup="Emergency Location",
        tooltip="Emergency",
        icon=folium.Icon(
            color="red",
            icon="warning-sign"
        )
    ).add_to(m)

    folium.Marker(
        location=route_details["hospital_location"],
        popup=route_details["hospital_name"],
        tooltip="Selected Hospital",
        icon=folium.Icon(
            color="purple",
            icon="plus-sign"
        )
    ).add_to(m)

    folium.Marker(
        location=route_details["ambulance_location"],
        popup=route_details["ambulance_id"],
        tooltip="Assigned Ambulance",
        icon=folium.Icon(
            color="green",
            icon="info-sign"
        )
    ).add_to(m)


# MAP DISPLAY

map_data = st_folium(
    m,
    width=None,
    height=550,
    returned_objects=["last_clicked"],
    key="emergency_location_map"
)


# CAPTURE MAP CLICK

if map_data and map_data.get("last_clicked"):

    clicked = map_data["last_clicked"]

    new_location = {
        "lat": clicked["lat"],
        "lng": clicked["lng"]
    }

    if new_location != st.session_state.selected_location:

        st.session_state.selected_location = new_location

        st.rerun()


# DISPLAY SELECTED LOCATION

selected = st.session_state.selected_location

if selected is not None:

    st.success("Emergency location selected!")

    col1, col2 = st.columns(2)

    col1.metric("Latitude", f"{selected['lat']:.6f}")
    col2.metric("Longitude", f"{selected['lng']:.6f}")

    if st.button("Clear Selected Location"):

        st.session_state.selected_location = None

        st.rerun()

else:

    st.info("Click on the map to select a location.")


# ==========================================
# AMBULANCE LOCATION UPDATE TABLE
# ==========================================

st.divider()

st.subheader("🚑 Ambulance Location Updates")

if not ambulances.empty:

    location_columns = [
        "ambulance_id",
        "latitude",
        "longitude",
        "status",
        "nearest_node",
        "snap_distance_m",
        "last_updated"
    ]

    available_columns = [
        column
        for column in location_columns
        if column in ambulances.columns
    ]

    st.dataframe(
        ambulances[available_columns],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No ambulance records found.")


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

    try:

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

        request_id = get_next_request_id(requests)

        submit_request(
            request_id,
            latitude,
            longitude,
            severity
        )

        supabase.table("emergency_requests").update({

            "nearest_node": int(nearest_node),
            "snap_distance_m": round(snap_distance, 2)

        }).eq(
            "request_id",
            request_id
        ).execute()

        st.session_state.route_details = None
        st.session_state.assignment_output = None
        st.session_state.hospital_output = None
        st.session_state.hospital_result = None
        st.session_state.selected_location = None

        st.success(
            f"Emergency request {request_id} submitted successfully!"
        )

        st.rerun()

    except Exception as error:

        st.error(
            f"Could not submit emergency request: {error}"
        )

st.divider()


# ==========================================
# AMBULANCE ASSIGNMENT
# ==========================================

st.subheader("🚑 Automatic Ambulance Assignment")

try:

    requests = load_table("emergency_requests")

except Exception as error:

    st.error(
        f"Could not load emergency requests: {error}"
    )

    requests = pd.DataFrame()


if not requests.empty:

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

    pending_requests = pending_requests.sort_values("priority")

    if not pending_requests.empty:

        request_options = (
            pending_requests["request_id"].tolist()
        )

        selected_request = st.selectbox(
            "Select Emergency Request",
            request_options
        )

        if st.button("Assign Nearest Ambulance"):

            output = StringIO()

            try:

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

                if "AMBULANCE ASSIGNED SUCCESSFULLY" in result:

                    updated_requests = load_table(
                        "emergency_requests"
                    )

                    updated_ambulances = load_table(
                        "ambulances"
                    )

                    updated_hospitals = load_table(
                        "hospitals"
                    )

                    emergency_rows = updated_requests[
                        updated_requests["request_id"]
                        == selected_request
                    ]

                    if emergency_rows.empty:

                        raise ValueError(
                            "Assigned emergency request was not found."
                        )

                    emergency = emergency_rows.iloc[0]

                    ambulance_id = emergency["assigned_ambulance"]

                    ambulance_rows = updated_ambulances[
                        updated_ambulances["ambulance_id"]
                        == ambulance_id
                    ]

                    if ambulance_rows.empty:

                        raise ValueError(
                            "Assigned ambulance was not found."
                        )

                    ambulance = ambulance_rows.iloc[0]

                    hospital_output = StringIO()

                    with redirect_stdout(hospital_output):

                        hospital_result = find_nearest_hospital(
                            G,
                            emergency
                        )

                    st.session_state.hospital_output = (
                        hospital_output.getvalue()
                    )

                    st.session_state.hospital_result = (
                        hospital_result
                    )

                    if hospital_result is not None:

                        hospital_name, hospital_distance = (
                            hospital_result
                        )

                        hospital_rows = updated_hospitals[
                            updated_hospitals["hospital_name"]
                            == hospital_name
                        ]

                        if not hospital_rows.empty:

                            hospital = hospital_rows.iloc[0]

                            supabase.table("assignments").insert({

                                "request_id": selected_request,
                                "ambulance_id": ambulance_id,
                                "hospital_id": str(
                                    hospital["hospital_id"]
                                ),
                                "status": "Assigned"

                            }).execute()

                            ambulance_node = int(
                                ambulance["nearest_node"]
                            )

                            emergency_node = int(
                                emergency["nearest_node"]
                            )

                            hospital_node = int(
                                hospital["nearest_node"]
                            )

                            ambulance_route = get_route_coordinates(
                                ambulance_node,
                                emergency_node
                            )

                            hospital_route = get_route_coordinates(
                                emergency_node,
                                hospital_node
                            )

                            ambulance_distance = get_road_distance(
                                ambulance_node,
                                emergency_node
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

                                "ambulance_distance": ambulance_distance,
                                "hospital_distance": hospital_distance

                            }

                st.rerun()

            except Exception as error:

                st.error(
                    f"Assignment process failed: {error}"
                )

                if output.getvalue():
                    st.text(output.getvalue())

    else:

        st.info("No pending emergency requests.")

else:

    st.info("No emergency requests found.")


# ==========================================
# DISPLAY ASSIGNMENT RESULT
# ==========================================

if st.session_state.assignment_output is not None:

    st.subheader("Ambulance Assignment Result")

    st.code(
        st.session_state.assignment_output,
        language=None,
        wrap_lines=True
    )

    if "AMBULANCE ASSIGNED SUCCESSFULLY" in (
        st.session_state.assignment_output
    ):

        st.success(
            "Ambulance assigned successfully!"
        )


# ==========================================
# DISPLAY HOSPITAL RESULT
# ==========================================

if st.session_state.hospital_result is not None:

    st.divider()

    st.subheader("🏥 Nearest Available Hospital")

    hospital_name, distance = (
        st.session_state.hospital_result
    )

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

    ambulance_distance = details["ambulance_distance"]

    col1.metric(
        "Ambulance to Emergency",
        (
            f"{ambulance_distance / 1000:.2f} km"
            if math.isfinite(ambulance_distance)
            else "Route unavailable"
        )
    )

    col2.metric(
        "Emergency to Hospital",
        f"{details['hospital_distance'] / 1000:.2f} km"
    )

    if not details["ambulance_route"]:

        st.warning(
            "Ambulance route could not be displayed."
        )

    if not details["hospital_route"]:

        st.warning(
            "Hospital route could not be displayed."
        )

st.divider()


# ==========================================
# EMERGENCY DATABASE
# ==========================================

st.subheader("📋 Emergency Requests")

try:

    requests = load_table("emergency_requests")

    st.dataframe(
        requests,
        use_container_width=True,
        hide_index=True
    )

except Exception as error:

    st.error(
        f"Could not display emergency requests: {error}"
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
