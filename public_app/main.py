
import sys
import os
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import folium

from dotenv import load_dotenv
from supabase import create_client
from streamlit_folium import st_folium
from streamlit_cookies_manager import EncryptedCookieManager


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

/* ==========================================
   GLOBAL BACKGROUND - SOFT BLUE
========================================== */

.stApp {
    background: linear-gradient(
        135deg,
        #eaf4ff 0%,
        #dceeff 50%,
        #edf6ff 100%
    ) !important;
    color: #ffffff !important;
}

.block-container {
    max-width: 1400px;
    padding: 2rem 3rem 3rem 3rem;
}

/* ==========================================
   GENERAL TEXT - BLACK
========================================== */

.stApp p,
.stApp label,
.stApp li,
.stApp small,
.stApp [data-testid="stMarkdownContainer"] p {
    color: #000000 !important;
}

/* Headings */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp h5 {
    color: #15345b !important;
    font-weight: 750 !important;
}

/* ==========================================
   HERO HEADER
========================================== */

.hero-card {
    background: linear-gradient(
        120deg,
        #102b4e,
        #2874b9
    ) !important;

    padding: 2.4rem 2.5rem;
    border-radius: 22px;
    margin-bottom: 2rem;

    box-shadow: 0 10px 30px rgba(21, 52, 91, 0.13);
}

.stApp .hero-card h2,
.stApp .hero-card h2 *,
.stApp .hero-card p,
.stApp .hero-card p * {
    color: #ffffff !important;
}

.hero-card h2 {
    font-size: 2rem;
    margin-bottom: 0.6rem;
}

.hero-card p {
    line-height: 1.7;
}

/* ==========================================
   TITLES AND SUBTITLES
========================================== */

.main-title {
    font-size: 2.2rem;
    font-weight: 800;
    color: #15345b !important;
    margin-bottom: 0.3rem;
}

.subtitle {
    color: #404040 !important;
    font-size: 0.98rem;
    margin-bottom: 1.4rem;
}

.section-heading {
    color: #15345b !important;
    font-size: 1.45rem;
    font-weight: 750;
    margin-top: 1rem;
    margin-bottom: 0.3rem;
}

/* ==========================================
   WHITE CARDS
========================================== */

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

/* ==========================================
   TEXT INPUTS
========================================== */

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
.stRadio label {
    color: #000000 !important;
    font-weight: 600 !important;
}

/* ==========================================
   SELECT BOXES
========================================== */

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

/* Dropdown menu */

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

/* ==========================================
   RADIO BUTTONS
========================================== */

.stRadio div[role="radiogroup"] label {
    color: #000000 !important;
}

/* ==========================================
   BUTTONS
========================================== */

.stButton > button {
    min-height: 45px;
    border-radius: 11px !important;
    font-weight: 650 !important;
    transition: all 0.2s ease;
}

/* Primary buttons */

.stButton > button[kind="primary"] {
    background: #2563eb !important;
    color: #ffffff !important;
    border: none !important;
}

.stButton > button[kind="primary"] *,
.stButton > button[kind="primary"] p,
.stButton > button[kind="primary"] span {
    color: #ffffff !important;
}

.stButton > button[kind="primary"]:hover {
    background: #1d4ed8 !important;
    box-shadow: 0 5px 14px rgba(37, 99, 235, 0.2);
}

/* Secondary buttons */

.stButton > button[kind="secondary"] {
    background: #ffffff !important;
    color: #000000 !important;
    border: 1px solid #cbd5e1 !important;
}

.stButton > button[kind="secondary"] *,
.stButton > button[kind="secondary"] p,
.stButton > button[kind="secondary"] span {
    color: #000000 !important;
}

/* ==========================================
   METRICS
========================================== */

div[data-testid="stMetric"] {
    background: #f8fbff !important;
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

/* ==========================================
   EXPANDERS
========================================== */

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

/* ==========================================
   ALERTS
========================================== */

div[data-testid="stAlert"] {
    background-color: #e8f2ff !important;
    border: 1px solid #bfd7f2 !important;
    border-radius: 12px;
}
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] div,
div[data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    color: #ffffff !important;
}

/* ==========================================
   CAPTIONS AND HELPER TEXT
========================================== */

.stCaption,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p {
    color: #404040 !important;
}

/* ==========================================
   DIVIDERS
========================================== */

hr {
    border-color: #cbdff2 !important;
}

/* ==========================================
   FOOTER
========================================== */

.footer-text {
    text-align: center;
    color: #404040 !important;
    font-size: 0.85rem;
    line-height: 1.8;
    padding-top: 2rem;
}

/* ==========================================
   MAP
========================================== */

iframe {
    border-radius: 13px;
}

/* ==========================================
   MOBILE RESPONSIVENESS
========================================== */

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .hero-card {
        padding: 1.5rem;
    }

    .hero-card h2 {
        font-size: 1.6rem;
    }

    .main-title {
        font-size: 1.8rem;
    }

}

</style>
""", unsafe_allow_html=True)


# ==========================================
# ENVIRONMENT VARIABLES
# ==========================================

load_dotenv(PROJECT_ROOT / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
COOKIE_PASSWORD = os.getenv("COOKIE_PASSWORD")

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase credentials not found!")
    st.stop()

if not COOKIE_PASSWORD:
    st.error("COOKIE_PASSWORD not found in .env file!")
    st.stop()


# ==========================================
# COOKIE MANAGER
# ==========================================

cookies = EncryptedCookieManager(
    prefix="public_emergency_",
    password=COOKIE_PASSWORD
)

if not cookies.ready():
    st.stop()


# ==========================================
# SUPABASE CONNECTION
# ==========================================

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_KEY
)


# ==========================================
# SESSION STATE
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "selected_location" not in st.session_state:
    st.session_state.selected_location = None


# ==========================================
# RESTORE LOGIN SESSION
# ==========================================

if st.session_state.user is None:

    saved_access_token = cookies.get("access_token")
    saved_refresh_token = cookies.get("refresh_token")

    if saved_access_token and saved_refresh_token:

        try:

            response = supabase.auth.set_session(
                saved_access_token,
                saved_refresh_token
            )

            if response.user and response.session:

                st.session_state.user = response.user

                st.session_state.access_token = (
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

            st.session_state.user = None
            st.session_state.access_token = None


# ==========================================
# AUTHENTICATION
# ==========================================

def login_user(email, password):

    response = supabase.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    user = response.user
    session = response.session

    if not user or not session:
        raise Exception("Could not create login session.")

    st.session_state.user = user
    st.session_state.access_token = session.access_token

    cookies["access_token"] = session.access_token
    cookies["refresh_token"] = session.refresh_token

    cookies.save()

    supabase.postgrest.auth(session.access_token)


def register_user(email, password):

    response = supabase.auth.sign_up({
        "email": email,
        "password": password
    })

    return response


def logout_user():

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.user = None
    st.session_state.access_token = None
    st.session_state.selected_location = None

    cookies["access_token"] = ""
    cookies["refresh_token"] = ""

    cookies.save()

    supabase.postgrest.auth(SUPABASE_KEY)


# ==========================================
# APPLICATION HEADER
# ==========================================

st.markdown("""
<div class="hero-card">
    <h2>🚑 Emergency Response System</h2>
    <p>
        A smarter way to report emergencies and coordinate emergency
        response across Rajshahi City.
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# LOGIN / REGISTRATION
# ==========================================

if st.session_state.user is None:

    st.markdown(
        '<div class="main-title">Welcome</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Access your public emergency portal securely.</p>',
        unsafe_allow_html=True
    )

    left_col, center_col, right_col = st.columns([1, 1.5, 1])

    with center_col:

        with st.container(border=True):

            st.markdown("### 🔐 User Account")

            auth_option = st.radio(
                "Choose an option",
                ["Login", "Register"],
                horizontal=True
            )

            email = st.text_input(
                "Email Address",
                placeholder="Enter your email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            if auth_option == "Register":

                if st.button(
                    "Create Account",
                    use_container_width=True
                ):

                    if not email or not password:

                        st.warning(
                            "Enter your email and password."
                        )

                    elif len(password) < 8:

                        st.warning(
                            "Password must be at least 8 characters."
                        )

                    else:

                        try:

                            result = register_user(email, password)

                            if result.session is not None:

                                st.success(
                                    "Account created successfully! Please log in."
                                )

                            else:

                                st.success(
                                    "Registration successful. "
                                    "Check your email to confirm your account, "
                                    "then log in."
                                )

                        except Exception as e:

                            st.error("Registration failed.")
                            st.code(str(e))

            else:

                if st.button(
                    "Login",
                    type="primary",
                    use_container_width=True
                ):

                    if not email or not password:

                        st.warning(
                            "Enter your email and password."
                        )

                    else:

                        try:

                            login_user(email, password)

                            st.success("Login successful!")

                            st.rerun()

                        except Exception as e:

                            st.error("Login failed.")
                            st.code(str(e))

    st.markdown("""
    <div class="footer-text">
        Emergency Response System · Rajshahi City
    </div>
    """, unsafe_allow_html=True)

    st.stop()


# ==========================================
# AUTHENTICATED USER
# ==========================================

supabase.postgrest.auth(
    st.session_state.access_token
)

user = st.session_state.user


# ==========================================
# USER HEADER
# ==========================================

col1, col2 = st.columns([4, 1])

with col1:

    st.markdown("### Welcome to your dashboard")

    st.markdown(
        f'<p style="color:#000000; font-weight:600;">'
        f'Logged in as {user.email}</p>',
        unsafe_allow_html=True
    )

with col2:

    if st.button("Logout", use_container_width=True):

        logout_user()
        st.rerun()


st.divider()


# ==========================================
# EMERGENCY REPORTING
# ==========================================

st.markdown(
    '<div class="section-heading">🚨 Report an Emergency</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Provide the emergency details below.</p>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.subheader("Emergency Details")

    col1, col2 = st.columns(2)

    with col1:

        emergency_type = st.selectbox(
            "Emergency Type",
            [
                "Medical Emergency",
                "Road Accident",
                "Fire Emergency",
                "Other"
            ]
        )

    with col2:

        severity = st.selectbox(
            "Severity",
            ["Critical", "High", "Normal"]
        )


# ==========================================
# LOCATION SELECTION
# ==========================================

st.markdown(
    '<div class="section-heading">📍 Emergency Location</div>',
    unsafe_allow_html=True
)

st.caption(
    "Select the emergency location by clicking on the map."
)

with st.container(border=True):

    st.subheader("Select Location on Map")

    m = folium.Map(
        location=[24.3745, 88.6011],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )

    if st.session_state.selected_location:

        lat, lon = st.session_state.selected_location

        folium.Marker(
            [lat, lon],
            popup="Emergency Location",
            tooltip="Selected Location",
            icon=folium.Icon(color="red")
        ).add_to(m)

    map_data = st_folium(
        m,
        width=None,
        height=500,
        key="public_map"
    )

    if map_data and map_data.get("last_clicked"):

        clicked = map_data["last_clicked"]

        new_location = (
            float(clicked["lat"]),
            float(clicked["lng"])
        )

        if new_location != st.session_state.selected_location:

            st.session_state.selected_location = new_location

            st.rerun()

    if st.session_state.selected_location:

        lat, lon = st.session_state.selected_location

        st.success("Emergency location selected!")

        col1, col2 = st.columns(2)

        col1.metric(
            "Latitude",
            round(lat, 6)
        )

        col2.metric(
            "Longitude",
            round(lon, 6)
        )

    else:

         st.markdown("""
<div style="
    background-color: #26364b;
    color: white;
    padding: 12px 16px;
    border-radius: 10px;
    font-weight: 600;
">
    Please click on the map to select an emergency location.
</div>
""", unsafe_allow_html=True)

# ==========================================
# SUBMIT EMERGENCY
# ==========================================

st.markdown(
    '<div class="section-heading">📨 Submit Request</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    st.write(
        "Review your emergency details and submit your request."
    )

    if st.button(
        "🚨 Submit Emergency Request",
        type="primary",
        use_container_width=True
    ):

        if not st.session_state.selected_location:

            st.error(
                "Please select a location first."
            )

        else:

            lat, lon = st.session_state.selected_location

            request_id = (
                "PUB-" + uuid.uuid4().hex[:8].upper()
            )

            emergency_data = {

                "request_id": request_id,

                "user_id": user.id,

                "emergency_type": emergency_type,

                "latitude": float(lat),

                "longitude": float(lon),

                "severity": severity,

                "status": "Pending",

                "assigned_ambulance": None,

                "nearest_node": None,

                "snap_distance_m": None

            }

            try:

                with st.spinner(
                    "Submitting emergency request..."
                ):

                    response = (
                        supabase
                        .table("emergency_requests")
                        .insert(emergency_data)
                        .execute()
                    )

                if response.data:

                    st.success(
                        "Emergency request submitted successfully!"
                    )

                    st.info(
                        f"Request ID: {request_id} | Status: Pending"
                    )

                    st.session_state.selected_location = None

                    st.rerun()

                else:

                    st.error(
                        "No record was returned by Supabase."
                    )

            except Exception as e:

                st.error(
                    "Could not submit emergency request."
                )

                st.code(str(e))


# ==========================================
# MY EMERGENCY REQUESTS
# ==========================================

st.divider()

st.markdown(
    '<div class="section-heading">📋 My Emergency Requests</div>',
    unsafe_allow_html=True
)

st.caption(
    "View the status and details of your submitted requests."
)

try:

    response = (
        supabase
        .table("emergency_requests")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
        .execute()
    )

    requests = response.data

    if requests:

        for request in requests:

            with st.expander(
                f"🚨 {request['request_id']}  ·  {request['status']}"
            ):

                col1, col2 = st.columns(2)

                with col1:

                    st.write("**Emergency Type**")

                    st.write(
                        request["emergency_type"]
                    )

                    st.write("**Severity**")

                    st.write(
                        request["severity"]
                    )

                    st.write("**Status**")

                    st.write(
                        request["status"]
                    )

                with col2:

                    st.write("**Latitude**")

                    st.write(
                        request["latitude"]
                    )

                    st.write("**Longitude**")

                    st.write(
                        request["longitude"]
                    )

                    st.write("**Assigned Ambulance**")

                    st.write(
                        request["assigned_ambulance"] or "Not assigned yet"
                    )

    else:

        with st.container(border=True):

            st.info(
                "You have not submitted any emergency requests."
            )

except Exception as e:

    st.error(
        "Could not load your emergency requests."
    )

    st.code(str(e))


# ==========================================
# FOOTER
# ==========================================

st.markdown("""
<div class="footer-text">
    Emergency Response System · Rajshahi City<br>
    Educational prototype using simulated emergency data.
    Not for real-world emergency dispatch.
</div>
""", unsafe_allow_html=True)
