
import sys
import os
from pathlib import Path
from datetime import datetime, timezone
import math
import heapq

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# ==========================================
# IMPORTS
# ==========================================

import streamlit as st
import folium
import osmnx as ox

from streamlit_folium import st_folium
from dotenv import load_dotenv
from streamlit_cookies_manager import EncryptedCookieManager

from supabase_client import supabase


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Ambulance User App",
    page_icon="🚑",
    layout="wide"
)


# ==========================================
# MODERN UI DESIGN
# ==========================================


st.markdown("""
<style>

/* Main background */
.stApp {
    background: linear-gradient(
        135deg,
        #eaf4ff 0%,
        #dceeff 50%,
        #edf6ff 100%
    ) !important;
    color: #26364b !important;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

/* General text */
.stApp,
.stApp p,
.stApp label,
.stApp li,
.stApp span {
    color: #26364b;
}

/* Headings */
h1, h2, h3, h4 {
    color: #142d4e !important;
    font-weight: 700 !important;
}

/* Blue hero box - ALL TEXT WHITE */
.hero {
    background: linear-gradient(
        120deg,
        #12345a,
        #1768ac
    ) !important;
    padding: 28px 32px;
    border-radius: 18px;
    margin-bottom: 25px;
    box-shadow: 0 5px 18px rgba(15, 40, 75, 0.12);
    color: #ffffff !important;
}

.hero * {
    color: #ffffff !important;
}

.hero h1 {
    font-size: 30px;
    margin-bottom: 8px;
}

.hero p {
    font-size: 15px;
    margin-bottom: 0;
}

/* White cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 17px !important;
    padding: 1rem !important;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.045);
}

/* Metrics */
div[data-testid="stMetric"] {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 14px;
    padding: 16px;
}

div[data-testid="stMetricLabel"] {
    color: #53677f !important;
}

div[data-testid="stMetricValue"] {
    color: #142d4e !important;
    font-weight: 700 !important;
}

/* Buttons */
.stButton > button {
    border-radius: 10px !important;
    border: 1px solid #c7d9ed !important;
    background: #ffffff !important;
    color: #173b63 !important;
    font-weight: 600 !important;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #1768ac !important;
    color: #1768ac !important;
    background: #f0f7ff !important;
}

/* Primary buttons */
.stButton > button[kind="primary"] {
    background: #1768ac !important;
    color: #ffffff !important;
    border: none !important;
}

.stButton > button[kind="primary"]:hover {
    background: #12548d !important;
    color: #ffffff !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea {
    background: #ffffff !important;
    color: #26364b !important;
    border: 1px solid #cbdced !important;
    border-radius: 9px !important;
}

/* Input placeholders */
.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #64748b !important;
}

/* Select boxes */
.stSelectbox div[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #26364b !important;
    border-color: #cbdced !important;
}

/* Dropdown options */
div[data-baseweb="popover"],
div[data-baseweb="menu"],
div[role="option"] {
    color: #26364b !important;
}

/* Expanders */
details {
    background: #ffffff !important;
    border: 1px solid #d5e4f3 !important;
    border-radius: 12px !important;
}

/* Alerts */
div[data-testid="stAlert"] {
    border-radius: 12px;
}

/* Tables */
.stDataFrame {
    border: 1px solid #d5e4f3;
    border-radius: 12px;
}

/* Divider */
hr {
    border-color: #cbdced !important;
}

/* Captions outside blue boxes */
.stCaption,
[data-testid="stCaptionContainer"] {
    color: #64748b !important;
}

/* Map instruction text */
.stApp p {
    color: #26364b;
}

/* Make map instruction white when placed inside a blue box */
.blue-box,
.blue-box * {
    color: #ffffff !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #ffffff !important;
}

section[data-testid="stSidebar"] * {
    color: #26364b !important;
}

/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: #ffffff !important;
    color: #173b63 !important;
    border: 1px solid #cbdced !important;
}
/* Only the three requested messages */
.stApp [data-testid="stCaptionContainer"]:has(p) p,
.stApp [data-testid="stAlert"] p,
.stApp [data-testid="stInfo"] p {
    color: #ffffff !important;
}


</style>
""", unsafe_allow_html=True)



# ==========================================
# HERO HEADER
# ==========================================

st.markdown("""
<div class="hero">
    <h1>🚑 Ambulance Dashboard</h1>
    <p>Emergency Response Optimization System</p>
</div>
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
    prefix="ambulance_emergency_",
    password=COOKIE_PASSWORD
)

if not cookies.ready():
    st.stop()


# ==========================================
# LOAD ROAD NETWORK
# ==========================================

@st.cache_resource
def load_road_network():

    graph_path = PROJECT_ROOT / "data" / "rajshahi_roads.graphml"

    return ox.load_graphml(filepath=str(graph_path))


# ==========================================
# DIJKSTRA ALGORITHM
# ==========================================

def dijkstra(G, source):

    adj = {node: [] for node in G.nodes}

    for u, v, data in G.edges(data=True):

        distance = float(data.get("length", 1))

        adj[u].append((v, distance))

    distances = {
        node: float("inf")
        for node in G.nodes
    }

    previous = {}

    distances[source] = 0

    pq = [(0, source)]

    while pq:

        current_distance, current_node = heapq.heappop(pq)

        if current_distance > distances[current_node]:
            continue

        for neighbor, weight in adj[current_node]:

            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:

                distances[neighbor] = new_distance

                previous[neighbor] = current_node

                heapq.heappush(
                    pq,
                    (new_distance, neighbor)
                )

    return distances, previous


# ==========================================
# ROUTE FUNCTIONS
# ==========================================

def get_route_coordinates(G, start_node, end_node):

    start_node = int(start_node)

    end_node = int(end_node)

    distances, previous = dijkstra(G, start_node)

    if distances.get(
        end_node,
        float("inf")
    ) == float("inf"):

        return [], float("inf")

    path = []

    current = end_node

    while current is not None:

        path.append(current)

        if current == start_node:
            break

        current = previous.get(current)

    if not path or path[-1] != start_node:

        return [], float("inf")

    path.reverse()

    coordinates = [
        [
            float(G.nodes[node]["y"]),
            float(G.nodes[node]["x"])
        ]
        for node in path
    ]

    return coordinates, distances[end_node]


def get_nearest_node(G, latitude, longitude):

    return int(
        ox.distance.nearest_nodes(
            G,
            X=float(longitude),
            Y=float(latitude)
        )
    )


# ==========================================
# SESSION STATE
# ==========================================

if "ambulance_user" not in st.session_state:
    st.session_state.ambulance_user = None

if "ambulance_id" not in st.session_state:
    st.session_state.ambulance_id = None

if "ambulance_location" not in st.session_state:
    st.session_state.ambulance_location = None

if "ambulance_token" not in st.session_state:
    st.session_state.ambulance_token = None


# ==========================================
# RESTORE LOGIN SESSION
# ==========================================

if st.session_state.ambulance_user is None:

    saved_access_token = cookies.get("access_token")

    saved_refresh_token = cookies.get("refresh_token")

    if saved_access_token and saved_refresh_token:

        try:

            response = supabase.auth.set_session(
                saved_access_token,
                saved_refresh_token
            )

            if response.user and response.session:

                user = response.user

                token = response.session.access_token

                supabase.postgrest.auth(token)

                ambulance_response = (
                    supabase.table("ambulances")
                    .select("*")
                    .eq("user_id", user.id)
                    .execute()
                )

                if ambulance_response.data:

                    st.session_state.ambulance_user = user

                    st.session_state.ambulance_token = token

                    st.session_state.ambulance_id = (
                        ambulance_response.data[0]["ambulance_id"]
                    )

                    cookies["access_token"] = (
                        response.session.access_token
                    )

                    cookies["refresh_token"] = (
                        response.session.refresh_token
                    )

                    cookies.save()

                else:

                    st.session_state.ambulance_user = None

                    st.session_state.ambulance_token = None

                    cookies["access_token"] = ""

                    cookies["refresh_token"] = ""

                    cookies.save()

        except Exception:

            cookies["access_token"] = ""

            cookies["refresh_token"] = ""

            cookies.save()

            st.session_state.ambulance_user = None

            st.session_state.ambulance_id = None

            st.session_state.ambulance_token = None


# ==========================================
# LOGIN PAGE
# ==========================================

if st.session_state.ambulance_user is None:

    st.markdown("""
    <div style="
        background: white;
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #d5e4f3;
        margin-bottom: 20px;
    ">
        <h2 style="color: #000000; margin-bottom: 5px;">
            Ambulance Login
        </h2>
        <p style="color: #000000; margin-bottom: 0;">
            Sign in to access your ambulance dashboard.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):

        email = st.text_input(
            "Email",
            placeholder="Enter your email"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password"
        )

        if st.button(
            "Login",
            type="primary",
            use_container_width=True
        ):

            try:

                response = supabase.auth.sign_in_with_password({

                    "email": email,

                    "password": password

                })

                user = response.user

                token = response.session.access_token

                supabase.postgrest.auth(token)

                ambulance_response = (
                    supabase.table("ambulances")
                    .select("*")
                    .eq("user_id", user.id)
                    .execute()
                )

                if not ambulance_response.data:

                    st.error(
                        "No ambulance is linked to this account."
                    )

                    supabase.auth.sign_out()

                else:

                    st.session_state.ambulance_user = user

                    st.session_state.ambulance_token = token

                    st.session_state.ambulance_id = (
                        ambulance_response.data[0]["ambulance_id"]
                    )

                    cookies["access_token"] = (
                        response.session.access_token
                    )

                    cookies["refresh_token"] = (
                        response.session.refresh_token
                    )

                    cookies.save()

                    st.rerun()

            except Exception as e:

                st.error("Login failed.")

                st.code(str(e))

    st.stop()


# ==========================================
# AUTHENTICATED AMBULANCE USER
# ==========================================

user = st.session_state.ambulance_user

ambulance_id = st.session_state.ambulance_id

supabase.postgrest.auth(
    st.session_state.ambulance_token
)


# ==========================================
# LOGOUT
# ==========================================

with st.sidebar:

    st.markdown("## 🚑 Ambulance Panel")

    st.write(f"**Ambulance:** {ambulance_id}")

    st.divider()

    if st.button(
        "Logout",
        use_container_width=True
    ):

        try:

            supabase.auth.sign_out()

        finally:

            supabase.postgrest.auth(None)

            st.session_state.ambulance_user = None

            st.session_state.ambulance_id = None

            st.session_state.ambulance_location = None

            st.session_state.ambulance_token = None

            cookies["access_token"] = ""

            cookies["refresh_token"] = ""

            cookies.save()

            st.rerun()


# ==========================================
# LOAD ROAD NETWORK
# ==========================================

try:

    G = load_road_network()

except Exception as e:

    st.error(f"Could not load road network: {e}")

    st.stop()


# ==========================================
# LOAD AMBULANCE INFORMATION
# ==========================================

try:

    ambulance_response = (
        supabase.table("ambulances")
        .select("*")
        .eq("user_id", user.id)
        .execute()
    )

    if not ambulance_response.data:

        st.error("Ambulance record not found.")

        st.stop()

    ambulance = ambulance_response.data[0]

except Exception as e:

    st.error(
        f"Could not load ambulance information: {e}"
    )

    st.stop()


# ==========================================
# AMBULANCE OVERVIEW
# ==========================================

st.header("Ambulance Overview")

col1, col2 = st.columns(2)

col1.metric(
    "Ambulance ID",
    ambulance_id
)

col2.metric(
    "Current Status",
    ambulance["status"].title()
)


# ==========================================
# LOAD ASSIGNED EMERGENCIES
# ==========================================

try:

    emergency_response = (
        supabase.table("emergency_requests")
        .select("*")
        .eq("assigned_ambulance", ambulance_id)
        .neq("status", "Completed")
        .execute()
    )

    emergencies = emergency_response.data

except Exception as e:

    st.error(
        f"Could not load assigned emergencies: {e}"
    )

    emergencies = []


# ==========================================
# GET MANAGER-ASSIGNED HOSPITAL
# ==========================================

def get_assigned_hospital(request_id):

    assignment_response = (
        supabase.table("assignments")
        .select("hospital_id")
        .eq("request_id", request_id)
        .eq("ambulance_id", ambulance_id)
        .execute()
    )

    if not assignment_response.data:

        return None

    hospital_id = assignment_response.data[0]["hospital_id"]

    hospital_response = (
        supabase.table("hospitals")
        .select("*")
        .eq("hospital_id", hospital_id)
        .execute()
    )

    if not hospital_response.data:

        return None

    return hospital_response.data[0]


# ==========================================
# PREPARE ROUTE INFORMATION
# ==========================================

route_items = []

for emergency in emergencies:

    try:

        hospital = get_assigned_hospital(
            emergency["request_id"]
        )

        if hospital is None:

            continue

        ambulance_node = ambulance.get("nearest_node")

        if ambulance_node is None:

            ambulance_node = get_nearest_node(
                G,
                ambulance["latitude"],
                ambulance["longitude"]
            )

        emergency_node = emergency.get("nearest_node")

        if emergency_node is None:

            emergency_node = get_nearest_node(
                G,
                emergency["latitude"],
                emergency["longitude"]
            )

        hospital_node = hospital.get("nearest_node")

        if hospital_node is None:

            hospital_node = get_nearest_node(
                G,
                hospital["latitude"],
                hospital["longitude"]
            )

        ambulance_route, ambulance_distance = get_route_coordinates(
            G,
            ambulance_node,
            emergency_node
        )

        hospital_route, hospital_distance = get_route_coordinates(
            G,
            emergency_node,
            hospital_node
        )

        route_items.append({

            "emergency": emergency,

            "hospital": hospital,

            "ambulance_route": ambulance_route,

            "hospital_route": hospital_route,

            "ambulance_distance": ambulance_distance,

            "hospital_distance": hospital_distance

        })

    except Exception as e:

        st.warning(
            f"Could not calculate route for "
            f"{emergency['request_id']}: {e}"
        )


# ==========================================
# LOCATION UPDATE MAP
# ==========================================

st.divider()

st.header("📍 Update Ambulance Location")

st.write(
    "Click on the map to select your ambulance's current location."
)

current_lat = float(ambulance["latitude"])

current_lon = float(ambulance["longitude"])

m = folium.Map(
    location=[current_lat, current_lon],
    zoom_start=14,
    tiles="OpenStreetMap",
    control_scale=True
)


# ==========================================
# SAVED AMBULANCE MARKER
# ==========================================

folium.Marker(
    [current_lat, current_lon],
    popup="Last Saved Ambulance Location",
    tooltip="Ambulance Location",
    icon=folium.Icon(
        color="green",
        icon="info-sign"
    )
).add_to(m)


# ==========================================
# SELECTED LOCATION MARKER
# ==========================================

if st.session_state.ambulance_location:

    selected_lat, selected_lon = (
        st.session_state.ambulance_location
    )

    folium.Marker(
        [selected_lat, selected_lon],
        popup="New Ambulance Location",
        tooltip="Selected Location",
        icon=folium.Icon(color="red")
    ).add_to(m)


# ==========================================
# DISPLAY ASSIGNED ROUTES
# ==========================================

for item in route_items:

    emergency = item["emergency"]

    hospital = item["hospital"]

    if item["ambulance_route"]:

        folium.PolyLine(
            locations=item["ambulance_route"],
            color="green",
            weight=6,
            opacity=0.8,
            tooltip="Ambulance to Emergency"
        ).add_to(m)

    if item["hospital_route"]:

        folium.PolyLine(
            locations=item["hospital_route"],
            color="blue",
            weight=6,
            opacity=0.8,
            tooltip="Emergency to Hospital"
        ).add_to(m)

    folium.Marker(
        [
            float(emergency["latitude"]),
            float(emergency["longitude"])
        ],
        popup=f"Emergency: {emergency['request_id']}",
        tooltip="Assigned Emergency",
        icon=folium.Icon(
            color="red",
            icon="warning-sign"
        )
    ).add_to(m)

    folium.Marker(
        [
            float(hospital["latitude"]),
            float(hospital["longitude"])
        ],
        popup=hospital["hospital_name"],
        tooltip="Assigned Hospital",
        icon=folium.Icon(
            color="purple",
            icon="plus-sign"
        )
    ).add_to(m)


# ==========================================
# DISPLAY MAP
# ==========================================

map_data = st_folium(
    m,
    width=None,
    height=550,
    returned_objects=["last_clicked"],
    key="ambulance_location_map"
)


# ==========================================
# CAPTURE MAP CLICK
# ==========================================

if map_data and map_data.get("last_clicked"):

    clicked = map_data["last_clicked"]

    new_location = (
        float(clicked["lat"]),
        float(clicked["lng"])
    )

    if new_location != st.session_state.ambulance_location:

        st.session_state.ambulance_location = new_location

        st.rerun()


# ==========================================
# SAVE AMBULANCE LOCATION
# ==========================================

if st.session_state.ambulance_location:

    lat, lon = st.session_state.ambulance_location

    st.success("New location selected!")

    col1, col2 = st.columns(2)

    col1.metric("Latitude", round(lat, 6))

    col2.metric("Longitude", round(lon, 6))

    if st.button(
        "💾 Save My Location",
        type="primary",
        use_container_width=True
    ):

        try:

            nearest_node = ox.distance.nearest_nodes(
                G,
                X=lon,
                Y=lat
            )

            node_lat = float(
                G.nodes[nearest_node]["y"]
            )

            node_lon = float(
                G.nodes[nearest_node]["x"]
            )

            earth_radius = 6371000

            lat1 = math.radians(lat)

            lat2 = math.radians(node_lat)

            delta_lat = math.radians(node_lat - lat)

            delta_lon = math.radians(node_lon - lon)

            a = (
                math.sin(delta_lat / 2) ** 2
                + math.cos(lat1)
                * math.cos(lat2)
                * math.sin(delta_lon / 2) ** 2
            )

            distance = (
                2 * earth_radius
                * math.atan2(
                    math.sqrt(a),
                    math.sqrt(1 - a)
                )
            )

            update_data = {

                "latitude": float(lat),

                "longitude": float(lon),

                "nearest_node": int(nearest_node),

                "snap_distance_m": round(distance, 2),

                "last_updated": datetime.now(
                    timezone.utc
                ).isoformat()

            }

            response = (
                supabase.table("ambulances")
                .update(update_data)
                .eq("user_id", user.id)
                .execute()
            )

            if response.data:

                st.success(
                    "Ambulance location saved successfully!"
                )

                st.session_state.ambulance_location = None

                st.rerun()

            else:

                st.error(
                    "Location update was not confirmed."
                )

        except Exception as e:

            st.error(
                "Could not save ambulance location."
            )

            st.code(str(e))

else:

    st.info(
        "Click anywhere on the map to select a location."
    )


st.write(
    "Last saved location update:",
    ambulance.get("last_updated") or "Not updated yet"
)


# ==========================================
# ASSIGNED EMERGENCIES AND HOSPITALS
# ==========================================

st.divider()

st.header("🚨 Assigned Emergencies")

if emergencies:

    for emergency in emergencies:

        with st.container(border=True):

            st.subheader(emergency["request_id"])

            col1, col2 = st.columns(2)

            with col1:

                st.write(
                    "**Emergency Type**",
                    emergency["emergency_type"]
                )

                st.write(
                    "**Severity**",
                    emergency["severity"]
                )

            with col2:

                st.write(
                    "**Status**",
                    emergency["status"]
                )

                st.write(
                    "**Location**",
                    f"{emergency['latitude']}, "
                    f"{emergency['longitude']}"
                )

            try:

                hospital = get_assigned_hospital(
                    emergency["request_id"]
                )

                if hospital:

                    st.divider()

                    st.subheader(
                        "🏥 Manager-Assigned Hospital"
                    )

                    st.write(
                        "**Hospital Name:**",
                        hospital["hospital_name"]
                    )

                    st.write(
                        "**Hospital Location:**",
                        f"{hospital['latitude']}, "
                        f"{hospital['longitude']}"
                    )

                else:

                    st.warning(
                        "No hospital assignment found for this emergency."
                    )

            except Exception as e:

                st.error(
                    f"Could not load hospital assignment: {e}"
                )

            # ==========================================
            # COMPLETE EMERGENCY
            # ==========================================

            st.divider()

            if st.button(
                "✅ Complete Emergency",
                key=f"complete_{emergency['request_id']}",
                type="primary",
                use_container_width=True
            ):

                try:

                    emergency_update = (
                        supabase.table("emergency_requests")
                        .update({
                            "status": "Completed"
                        })
                        .eq(
                            "request_id",
                            emergency["request_id"]
                        )
                        .execute()
                    )

                    if not emergency_update.data:

                        st.error(
                            "Emergency status update was not confirmed."
                        )

                        st.stop()

                    ambulance_update = (
                        supabase.table("ambulances")
                        .update({
                            "status": "available"
                        })
                        .eq(
                            "user_id",
                            user.id
                        )
                        .execute()
                    )

                    if not ambulance_update.data:

                        st.error(
                            "Emergency was completed, but ambulance "
                            "availability update was not confirmed."
                        )

                        st.stop()

                    st.success(
                        "Emergency completed! Ambulance is now available."
                    )

                    st.rerun()

                except Exception as e:

                    st.error(
                        "Could not complete emergency."
                    )

                    st.code(str(e))

else:

    st.info(
        "No active emergency assigned to this ambulance."
    )


# ==========================================
# ROUTE INFORMATION
# ==========================================

st.divider()

st.header("🗺️ Assigned Route Information")

if route_items:

    for item in route_items:

        emergency = item["emergency"]

        hospital = item["hospital"]

        st.subheader(
            f"Emergency: {emergency['request_id']}"
        )

        col1, col2 = st.columns(2)

        ambulance_distance = item["ambulance_distance"]

        hospital_distance = item["hospital_distance"]

        col1.metric(
            "Ambulance → Emergency",
            (
                f"{ambulance_distance / 1000:.2f} km"
                if math.isfinite(ambulance_distance)
                else "Route unavailable"
            )
        )

        col2.metric(
            "Emergency → Hospital",
            (
                f"{hospital_distance / 1000:.2f} km"
                if math.isfinite(hospital_distance)
                else "Route unavailable"
            )
        )

        st.write(
            "**Assigned Hospital:**",
            hospital["hospital_name"]
        )

        if not item["ambulance_route"]:

            st.warning(
                "Ambulance-to-emergency route unavailable."
            )

        if not item["hospital_route"]:

            st.warning(
                "Emergency-to-hospital route unavailable."
            )

    st.markdown("🟢 **Ambulance → Emergency**")

    st.markdown("🔵 **Emergency → Hospital**")

else:

    st.info(
        "Assigned routes will appear here after the manager "
        "assigns an ambulance and hospital."
    )


# ==========================================
# REFRESH
# ==========================================

st.divider()

if st.button(
    "🔄 Refresh Ambulance Dashboard",
    use_container_width=True
):

    st.rerun()
