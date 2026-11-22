
import streamlit as st
import folium
from streamlit_folium import st_folium

# Page configuration
st.set_page_config(
    page_title="Emergency Response System",
    page_icon="🚑",
    layout="wide"
)

# Title
st.title("🚑 Intelligent Emergency Response System")
st.subheader("Select Emergency Location")

st.write(
    "Click anywhere on the map to select the location "
    "of the emergency."
)

# Default Rajshahi location
DEFAULT_LAT = 24.3745
DEFAULT_LON = 88.6042

# Store selected location
if "selected_location" not in st.session_state:
    st.session_state.selected_location = None

# Get selected location
selected = st.session_state.selected_location

# Create map
m = folium.Map(
    location=[DEFAULT_LAT, DEFAULT_LON],
    zoom_start=13,
    tiles="OpenStreetMap",
    control_scale=True
)

# Add marker if a location was already selected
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

# Display interactive map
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

    # Update only if location has changed
    if new_location != st.session_state.selected_location:
        st.session_state.selected_location = new_location
        st.rerun()

# Display selected coordinates
selected = st.session_state.selected_location

st.divider()

st.subheader("Selected Location")

if selected is not None:

    st.success("Emergency location selected!")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Latitude",
            f"{selected['lat']:.6f}"
        )

    with col2:
        st.metric(
            "Longitude",
            f"{selected['lng']:.6f}"
        )

    if st.button("Clear Selected Location"):
        st.session_state.selected_location = None
        st.rerun()

else:
    st.info("Please click on the map to select a location.")
