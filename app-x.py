import streamlit as st
import folium
import json
import os
from dotenv import load_dotenv

from streamlit_folium import st_folium


# -----------Load environment variables----------
load_dotenv()

# ----------Load MCP configuration---------
with open("mcp_config.json", "r") as file:
    mcp_config = json.load(file)
    
    
# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="EV RouteMate",
    page_icon="🔋",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.main-title {
    font-size: 36px;
    font-weight: bold;
    color: #20A875;
}

.sub-title {
    color: gray;
    font-size: 15px;
}

div.stButton > button {
    border-radius: 8px;
    font-weight: 600;
}

[data-testid="stMetric"] {
    background-color: rgba(128,128,128,0.08);
    padding: 15px;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

st.sidebar.image("ev.jpg", width=150)

st.sidebar.title("🔋 EV RouteMate")

st.sidebar.caption("Your EV Travel Companion")

st.sidebar.divider()

# Vehicle details

st.sidebar.subheader("🚗 Vehicle Details")

vehicle_name = st.sidebar.text_input(
    "Vehicle Name",
    placeholder="Enter vehicle name"
)

battery_capacity = st.sidebar.number_input(
    "Battery Capacity (kWh)",
    min_value=1,
    value=60
)

vehicle_range = st.sidebar.number_input(
    "Maximum Range (km)",
    min_value=1,
    value=400
)

current_battery = st.sidebar.slider(
    "Current Battery (%)",
    0, 100, 80
)

connector = st.sidebar.selectbox(
    "Connector Type",
    ["CCS2", "Type 2", "CHAdeMO"]
)

st.sidebar.divider()


# ---------------- CHAT HISTORY ----------------

st.sidebar.subheader("💬 Recent Chat History")

if "chat" not in st.session_state:
    st.session_state.chat = []

if "history" not in st.session_state:
    st.session_state.history = []


col1, col2 = st.sidebar.columns(2)

with col1:

    if st.button("New Chat"):

        if st.session_state.chat:

            st.session_state.history.append(
                list(st.session_state.chat)
            )

        st.session_state.chat = []

        st.rerun()


with col2:

    if st.button("Clear Chat"):

        st.session_state.chat = []

        st.rerun()


# Display previous chats

for i, past_chat in enumerate(
    st.session_state.history,
    start=1
):

    if past_chat:

        first_msg = past_chat[0]["content"][:20]

        if st.sidebar.button(
            f"Chat {i}: {first_msg}",
            key=f"history_{i}"
        ):

            st.session_state.chat = list(past_chat)

            st.rerun()


# ---------------- MAIN HEADER ----------------

st.markdown(
    '<div class="main-title">🔋 EV RouteMate</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Plan your EV journey. Find charging stations. '
    'Travel smarter.'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


# ---------------- JOURNEY PLANNER ----------------

st.subheader("🗺️ Plan Your Journey")

col1, col2 = st.columns(2)

with col1:

    source = st.text_input(
        "📍 Starting Location",
        placeholder="Example: Bengaluru"
    )

with col2:

    destination = st.text_input(
        "🏁 Destination",
        placeholder="Example: Mysuru"
    )


if st.button("🔍 Find My Route", use_container_width=True):

    if source and destination:

        st.session_state.source = source
        st.session_state.destination = destination

        st.success(
            f"Journey selected: {source} → {destination}"
        )

    else:

        st.warning(
            "Please enter both source and destination."
        )


# ---------------- ROUTE INFORMATION ----------------

st.subheader("📊 Journey Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Road Distance", "-- km")

c2.metric("Travel Duration", "-- hours")

c3.metric("Charging Stations", "0")


# ---------------- MAP SECTION ----------------

st.divider()

st.subheader("📍 Route Map")

st.caption(
    "Your source, destination and EV charging stations "
    "will appear here."
)

# Temporary map centered around Bengaluru

map_object = folium.Map(
    location=[12.9716, 77.5946],
    zoom_start=8,
    tiles="OpenStreetMap"
)

folium.Marker(
    [12.9716, 77.5946],
    tooltip="Bengaluru",
    icon=folium.Icon(color="green")
).add_to(map_object)

st_folium(
    map_object,
    width=None,
    height=450,
    key="ev_route_map"
)


# ---------------- CHARGING STATIONS ----------------

st.divider()

st.subheader("⚡ EV Charging Stations")

col1, col2 = st.columns(2)

with col1:

    with st.container(border=True):

        st.markdown("**🔌 Sample Station A**")

        st.caption("Example location: Bidadi")

        st.write("Connector: CCS2")

        st.write("Charging Power: 50 kW")

        st.info("Sample station - not verified")


with col2:

    with st.container(border=True):

        st.markdown("**🔌 Sample Station B**")

        st.caption("Example location: Mandya")

        st.write("Connector: CCS2")

        st.write("Charging Power: 60 kW")

        st.info("Sample station - not verified")


# ---------------- CHATBOT ----------------

st.divider()

st.subheader("🤖 Chat with EV RouteMate")

st.caption(
    "Ask questions about EV charging, routes and battery range."
)


# Display existing conversation

for msg in st.session_state.chat:

    with st.chat_message(msg["role"]):

        st.write(msg["content"])


# Chat input

user_prompt = st.chat_input(
    "Ask your EV-related question..."
)


if user_prompt:

    st.session_state.chat.append({

        "role": "user",

        "content": user_prompt

    })

    with st.chat_message("user"):

        st.write(user_prompt)


    # Temporary UI response

    reply = (
        "Welcome to EV RouteMate! "
        "Your question will be processed by our "
        "EV knowledge assistant once we integrate "
        "the AI backend."
    )

    st.session_state.chat.append({

        "role": "assistant",

        "content": reply

    })

    with st.chat_message("assistant"):

        st.write(reply)


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "EV RouteMate | AI-Powered EV Charging & Road Trip Planner"
)