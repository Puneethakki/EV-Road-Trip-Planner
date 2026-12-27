
import os
import json
import asyncio
import math
import re
import requests

import streamlit as st
import folium

from dotenv import load_dotenv
from streamlit_folium import st_folium
from groq import Groq

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="EV RouteMate",
    page_icon="🔋",
    layout="wide"
)

load_dotenv()

TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")
TOMTOM_URL = "https://mcp.tomtom.com/maps"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

OPEN_CHARGE_MAP_API_KEY = os.getenv("OPEN_CHARGE_MAP_API_KEY")
OCM_API_URL = "https://api.openchargemap.io/v3/poi/"
KARNATAKA_BOUNDS = "(11.5,74.0),(18.45,78.6)"

CONNECTOR_CODES = {
    "CCS2": ["IEC62196Type2CCS"],
    "Type 2": [
        "IEC62196Type2CableAttached",
        "IEC62196Type2Outlet"
    ],
    "CHAdeMO": ["Chademo"]
}


# =========================================================
# 2. ADVANCED UI DESIGN
# =========================================================


st.markdown("""
<style>

/* Main application */

.stApp {
    background: #f4f7f5;
    color: #18352a;
}

.block-container {
    padding-top: 1.8rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102f24 0%, #174633 100%);
}

section[data-testid="stSidebar"] * {
    color: #f4fff7 !important;
}

section[data-testid="stSidebar"] input {
    color: #18352a !important;
    background: #ffffff !important;
}

section[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #18352a !important;
}

section[data-testid="stSidebar"] [data-testid="stSlider"] {
    padding-top: 8px;
}

/* Hero */

.hero {
    background: linear-gradient(115deg, #102f24 0%, #17633e 55%, #29965c 100%);
    padding: 38px 36px;
    border-radius: 22px;
    margin-bottom: 28px;
    box-shadow: 0 12px 30px rgba(16, 63, 42, 0.15);
    position: relative;
    overflow: hidden;
}

.hero h1 {
    color: #ffffff !important;
    font-size: 38px;
    font-weight: 800;
    margin: 0;
    letter-spacing: -1px;
}

.hero p {
    color: #d9f4e3 !important;
    font-size: 16px;
    margin-top: 9px;
    margin-bottom: 0;
}

.hero-tag {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    color: #eaffef;
    border: 1px solid rgba(255,255,255,0.2);
    padding: 6px 13px;
    border-radius: 30px;
    font-size: 12px;
    margin-bottom: 14px;
}

/* Section headings */

.section-heading {
    color: #153d2c;
    font-size: 23px;
    font-weight: 750;
    margin-top: 8px;
    margin-bottom: 5px;
}

.section-description {
    color: #718078;
    font-size: 13px;
    margin-bottom: 18px;
}

/* Journey planner */

.planner-card {
    background: #ffffff;
    padding: 24px;
    border-radius: 18px;
    border: 1px solid #e4ece6;
    box-shadow: 0 5px 18px rgba(25, 65, 43, 0.04);
    margin-bottom: 20px;
}

/* Metric cards */

.metric-card {
    background: #ffffff;
    padding: 22px 18px;
    border-radius: 17px;
    border: 1px solid #e4ece6;
    box-shadow: 0 5px 18px rgba(25, 65, 43, 0.05);
    min-height: 120px;
    transition: 0.2s ease;
}

.metric-card:hover {
    border-color: #9bc9aa;
    box-shadow: 0 8px 22px rgba(25, 65, 43, 0.09);
}

.metric-label {
    color: #738278;
    font-size: 13px;
    font-weight: 600;
    margin-bottom: 10px;
}

.metric-value {
    color: #176b3a;
    font-size: 27px;
    font-weight: 800;
}

/* Battery cards */

.battery-card {
    background: #ffffff;
    padding: 19px;
    border-radius: 16px;
    border: 1px solid #e4ece6;
    min-height: 100px;
}

.battery-label {
    color: #718078;
    font-size: 12px;
    font-weight: 600;
}

.battery-value {
    color: #176b3a;
    font-size: 24px;
    font-weight: 800;
    margin-top: 7px;
}

/* Station cards */

.station-card {
    background: #ffffff;
    border: 1px solid #e2ebe4;
    border-radius: 17px;
    padding: 19px;
    margin-bottom: 14px;
    min-height: 205px;
    box-shadow: 0 4px 14px rgba(25, 65, 43, 0.04);
    transition: 0.2s ease;
}

.station-card:hover {
    border-color: #8ec49d;
    box-shadow: 0 8px 20px rgba(25, 65, 43, 0.08);
}

.station-card h4 {
    color: #176b3a;
    font-size: 17px;
    font-weight: 750;
    margin-bottom: 12px;
}

.station-card p {
    color: #52645a;
    font-size: 13px;
    line-height: 1.6;
    margin-bottom: 7px;
}

.station-card .small-note {
    color: #89958d;
    font-size: 11px;
    border-top: 1px solid #edf1ee;
    padding-top: 9px;
    margin-top: 12px;
}

/* AI assistant */

.assistant-banner {
    background: linear-gradient(110deg, #153d2c, #247b4b);
    color: white;
    padding: 23px;
    border-radius: 17px;
    margin-bottom: 18px;
}

.assistant-banner h3 {
    color: white !important;
    margin: 0;
    font-size: 21px;
}

.assistant-banner p {
    color: #d9f4e3 !important;
    margin-top: 7px;
    margin-bottom: 0;
    font-size: 13px;
}

/* Buttons */

.stButton > button {
    border-radius: 11px;
    font-weight: 700;
    min-height: 45px;
    transition: 0.2s ease;
}

.stButton > button[kind="primary"] {
    background: #176b3a;
    border: 1px solid #176b3a;
}

.stButton > button[kind="primary"]:hover {
    background: #10552e;
    border-color: #10552e;
}

/* Inputs */

div[data-baseweb="input"] {
    border-radius: 10px;
}

/* Make typed text visible in normal input fields */

div[data-baseweb="input"] input {
    color: #18352a !important;
    -webkit-text-fill-color: #18352a !important;
    caret-color: #18352a !important;
    background-color: #ffffff !important;
}

div[data-baseweb="input"] input::placeholder {
    color: #718078 !important;
    -webkit-text-fill-color: #718078 !important;
    opacity: 1 !important;
}

div[data-baseweb="select"] {
    border-radius: 10px;
}

/* Chat input typed text visibility */

.stChatInput textarea,
[data-testid="stChatInput"] textarea {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    caret-color: #ffffff !important;
}

.stChatInput textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: #cccccc !important;
    -webkit-text-fill-color: #cccccc !important;
    opacity: 1 !important;
}

/* Chat */

[data-testid="stChatMessage"] {
    border-radius: 14px;
    border: 1px solid #e5ece7;
    padding: 12px;
    background: #ffffff;
}

/* General */

hr {
    border-color: #e1eae3;
}

div[data-testid="stMetric"] {
    background: #ffffff;
    padding: 15px;
    border-radius: 14px;
    border: 1px solid #e4ece6;
}

div[data-testid="stProgressBar"] > div {
    background-color: #176b3a;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. MCP RESPONSE PARSING
# =========================================================

def extract_json(result):

    structured = getattr(result, "structuredContent", None)

    if structured:
        return structured

    content = getattr(result, "content", [])

    for item in content:

        text_value = getattr(item, "text", None)

        if not text_value:
            continue

        try:
            return json.loads(text_value)

        except json.JSONDecodeError:
            pass

        start = text_value.find("{")
        end = text_value.rfind("}")

        if start != -1 and end > start:

            try:
                return json.loads(text_value[start:end + 1])

            except json.JSONDecodeError:
                pass

    return {}


def walk_dicts(data):

    if isinstance(data, dict):

        yield data

        for value in data.values():
            yield from walk_dicts(value)

    elif isinstance(data, list):

        for item in data:
            yield from walk_dicts(item)


def is_coordinate_pair(value):

    if not isinstance(value, (list, tuple)):
        return False

    if len(value) < 2:
        return False

    try:

        longitude = float(value[0])
        latitude = float(value[1])

        return (
            -180 <= longitude <= 180
            and -90 <= latitude <= 90
        )

    except (ValueError, TypeError):
        return False


def find_coordinate_lines(data):

    candidates = []

    def search(value):

        if isinstance(value, dict):

            for child in value.values():
                search(child)

        elif isinstance(value, list):

            if (
                len(value) >= 2
                and all(is_coordinate_pair(item) for item in value)
            ):

                coordinates = [
                    [float(item[0]), float(item[1])]
                    for item in value
                ]

                candidates.append(coordinates)
                return

            for item in value:
                search(item)

    search(data)

    return candidates


def find_route_coordinates(data):

    candidates = find_coordinate_lines(data)

    if not candidates:
        return []

    return max(candidates, key=len)


def find_number(data, possible_keys):

    for item in walk_dicts(data):

        for key in possible_keys:

            if key not in item:
                continue

            try:
                return float(item[key])

            except (ValueError, TypeError):
                continue

    return None


def find_feature_collection(data):

    for item in walk_dicts(data):

        features = item.get("features")

        if isinstance(features, list) and features:
            return item

    return None


# =========================================================
# 4. STATION INFORMATION
# =========================================================

def get_first_value(data, possible_keys):

    for item in walk_dicts(data):

        for key in possible_keys:

            value = item.get(key)

            if value is not None and value != "":
                return value

    return None


def get_station_coordinates(feature):

    geometry = feature.get("geometry", {})

    if not isinstance(geometry, dict):
        return None, None

    coordinates = geometry.get("coordinates")

    if is_coordinate_pair(coordinates):

        return (
            float(coordinates[1]),
            float(coordinates[0])
        )

    return None, None


def extract_connectors(properties):

    connectors = []

    for item in walk_dicts(properties):

        connector_text = " ".join(
            str(key).lower()
            for key in item.keys()
        )

        if not any(
            word in connector_text
            for word in ["connector", "plug", "charging"]
        ):
            continue

        connector_name = (
            item.get("connectorType")
            or item.get("type")
            or item.get("plugType")
            or item.get("name")
        )

        power = (
            item.get("ratedPowerKW")
            or item.get("powerKW")
            or item.get("maxPowerKW")
            or item.get("power")
        )

        current_type = (
            item.get("currentType")
            or item.get("chargingCurrentType")
            or ""
        )

        if connector_name or power:

            option = {
                "name": str(connector_name or "EV Connector"),
                "power": power,
                "current": str(current_type)
            }

            if option not in connectors:
                connectors.append(option)

    return connectors


def extract_stations(data):

    collection = find_feature_collection(data)

    if not collection:
        return []

    stations = []

    for feature in collection.get("features", []):

        if not isinstance(feature, dict):
            continue

        properties = feature.get("properties", {})

        if not isinstance(properties, dict):
            continue

        latitude, longitude = get_station_coordinates(feature)

        if latitude is None or longitude is None:
            continue

        name = get_first_value(
            properties,
            ["name", "poiName", "brand", "title"]
        )

        address = get_first_value(
            properties,
            [
                "freeformAddress",
                "formattedAddress",
                "addressLine",
                "address"
            ]
        )

        if isinstance(address, dict):

            address = (
                address.get("freeformAddress")
                or address.get("streetName")
                or ""
            )

        along_route = get_first_value(
            properties,
            [
                "distanceAlongRoute",
                "distanceAlongRouteInMeters",
                "routeDistance",
                "alongRouteMeters"
            ]
        )

        try:
            along_route_km = float(along_route) / 1000

        except (ValueError, TypeError):
            along_route_km = 0.0

        connectors = extract_connectors(properties)

        stations.append({
            "name": str(name or "EV Charging Station"),
            "address": str(address or "Address not available"),
            "latitude": latitude,
            "longitude": longitude,
            "distance": along_route_km,
            "connectors": connectors
        })

    stations.sort(key=lambda station: station["distance"])

    return stations


# =========================================================
# 5. DUPLICATE REMOVAL
# =========================================================

def calculate_distance(lat1, lon1, lat2, lon2):

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    difference_lat = math.radians(lat2 - lat1)
    difference_lon = math.radians(lon2 - lon1)

    a = (
        math.sin(difference_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(difference_lon / 2) ** 2
    )

    return earth_radius * 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )


def normalize_name(name):

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(name).lower()
    )


def remove_duplicate_stations(stations, distance_limit=50):

    unique_stations = []

    for station in stations:

        duplicate = None

        for existing in unique_stations:

            same_name = (
                normalize_name(station["name"])
                == normalize_name(existing["name"])
            )

            if not same_name:
                continue

            distance = calculate_distance(
                station["latitude"],
                station["longitude"],
                existing["latitude"],
                existing["longitude"]
            )

            if distance <= distance_limit:
                duplicate = existing
                break

        if duplicate:

            for connector in station["connectors"]:

                if connector not in duplicate["connectors"]:
                    duplicate["connectors"].append(connector)

        else:
            unique_stations.append(station)

    unique_stations.sort(
        key=lambda station: station["distance"]
    )

    return unique_stations


# =========================================================
# 6. FETCH ROUTE AND CHARGING STATIONS USING TOMTOM MCP
# =========================================================

async def fetch_trip_data(source, destination, connector):

    if not TOMTOM_API_KEY:
        raise ValueError(
            "TomTom API key is missing. Check your .env file."
        )

    headers = {
        "tomtom-api-key": TOMTOM_API_KEY
    }

    connector_codes = CONNECTOR_CODES.get(
        connector,
        CONNECTOR_CODES["CCS2"]
    )

    async with streamablehttp_client(
        TOMTOM_URL,
        headers=headers,
        terminate_on_close=False
    ) as (read_stream, write_stream, get_session_id):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            # ROUTE SEARCH

            route_result = await session.call_tool(
                "tomtom-plan-route",
                arguments={
                    "locations": [
                        {"query": source},
                        {"query": destination}
                    ],
                    "routeType": "fast",
                    "traffic": "historical",
                    "response_detail": "geometry"
                }
            )

            route_data = extract_json(route_result)

            if not route_data:
                raise ValueError(
                    "Could not read the route response from TomTom."
                )

            route_coordinates = find_route_coordinates(route_data)

            distance_meters = find_number(
                route_data,
                [
                    "lengthInMeters",
                    "distanceInMeters",
                    "routeLengthInMeters"
                ]
            )

            travel_seconds = find_number(
                route_data,
                [
                    "travelTimeInSeconds",
                    "travelTime",
                    "durationInSeconds"
                ]
            )

            if distance_meters is None:
                raise ValueError(
                    "Route distance was not found in the TomTom response."
                )

            # CHARGING STATION SEARCH

            station_result = await session.call_tool(
                "tomtom-discover-places",
                arguments={
                    "poiCategories": ["ev charging"],
                    "where": {
                        "mode": "alongRoute",
                        "locations": [
                            {"query": source},
                            {"query": destination}
                        ]
                    },
                    "withinMeters": 5000,
                    "connectors": connector_codes,
                    "limit": 58,
                    "response_detail": "compact"
                }
            )

            station_data = extract_json(station_result)

            stations = extract_stations(station_data)

            original_count = len(stations)

            stations = remove_duplicate_stations(stations)

            duplicate_count = original_count - len(stations)

            return {
                "distance_km": distance_meters / 1000,
                "travel_seconds": travel_seconds,
                "route_coordinates": route_coordinates,
                "stations": stations,
                "original_station_count": original_count,
                "duplicate_count": duplicate_count
            }


# =========================================================
# 6A. KARNATAKA-WIDE CHARGING STATIONS - OPEN CHARGE MAP
# =========================================================

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_karnataka_stations():
    """Fetch community-listed EV charging locations in Karnataka from OCM."""

    if not OPEN_CHARGE_MAP_API_KEY:
        raise ValueError(
            "Open Charge Map API key is missing. Add "
            "OPEN_CHARGE_MAP_API_KEY to your .env file."
        )

    params = {
        "output": "json",
        "countrycode": "IN",
        "boundingbox": KARNATAKA_BOUNDS,
        "maxresults": 1000,
        "compact": "false",
        "verbose": "false"
    }
    headers = {
        "X-API-Key": OPEN_CHARGE_MAP_API_KEY,
        "User-Agent": "EVRouteMate/1.0"
    }

    response = requests.get(
        OCM_API_URL,
        params=params,
        headers=headers,
        timeout=45
    )
    response.raise_for_status()
    payload = response.json()

    if not isinstance(payload, list):
        raise ValueError("Open Charge Map returned an unexpected response.")

    stations = []
    for item in payload:
        if not isinstance(item, dict):
            continue

        address_info = item.get("AddressInfo") or {}
        if not isinstance(address_info, dict):
            continue

        try:
            latitude = float(address_info.get("Latitude"))
            longitude = float(address_info.get("Longitude"))
        except (TypeError, ValueError):
            continue

        # Keep points inside the approximate Karnataka state bounding box.
        if not (11.5 <= latitude <= 18.45 and 74.0 <= longitude <= 78.6):
            continue

        state = str(address_info.get("StateOrProvince") or "").strip().lower()
        # If OCM supplies a state field, reject clearly non-Karnataka records.
        if state and state not in {"karnataka", "ka"}:
            continue

        connectors = []
        for connection in item.get("Connections") or []:
            if not isinstance(connection, dict):
                continue
            connection_type = connection.get("ConnectionType") or {}
            operator = connection.get("Operators") or []
            connector_name = (
                connection_type.get("Title")
                if isinstance(connection_type, dict) else None
            )
            power = connection.get("PowerKW")
            current = connection.get("CurrentType") or {}
            current_name = current.get("Title") if isinstance(current, dict) else None
            connectors.append({
                "name": connector_name or "Connector details unavailable",
                "power": power,
                "current": current_name or ""
            })

        status = item.get("StatusType") or {}
        operator_list = item.get("Operators") or []
        operator_name = ""
        if operator_list and isinstance(operator_list[0], dict):
            operator_name = operator_list[0].get("Title") or ""

        stations.append({
            "id": item.get("ID"),
            "name": item.get("Name") or address_info.get("Title") or "EV Charging Station",
            "address": ", ".join(str(value) for value in [
                address_info.get("AddressLine1"),
                address_info.get("Town"),
                address_info.get("StateOrProvince") or "Karnataka"
            ] if value),
            "latitude": latitude,
            "longitude": longitude,
            "connectors": connectors,
            "operator": operator_name,
            "status": status.get("Title", "Status not reported") if isinstance(status, dict) else "Status not reported"
        })

    # Remove duplicate records with the same name very close together.
    unique = []
    for station in stations:
        duplicate = any(
            normalize_name(station["name"]) == normalize_name(existing["name"])
            and calculate_distance(
                station["latitude"], station["longitude"],
                existing["latitude"], existing["longitude"]
            ) <= 50
            for existing in unique
        )
        if not duplicate:
            unique.append(station)

    return unique


# =========================================================
# 7. SIDEBAR - VEHICLE DETAILS
# =========================================================

st.sidebar.markdown("""
<div style="padding: 12px 0 20px 0;">
    <div style="font-size: 34px;">🔋</div>
    <div style="font-size: 23px; font-weight: 800;">
        EV RouteMate
    </div>
    <div style="font-size: 12px; opacity: 0.75;">
        Your electric journey companion
    </div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### 🚗 Vehicle Configuration")

vehicle_name = st.sidebar.text_input(
    "Vehicle name",
    value="My EV"
)

battery_capacity = st.sidebar.number_input(
    "Battery capacity (kWh)",
    min_value=1.0,
    value=60.0
)

maximum_range = st.sidebar.number_input(
    "Maximum range (km)",
    min_value=1.0,
    value=400.0
)

current_battery = st.sidebar.slider(
    "Current battery (%)",
    min_value=0,
    max_value=100,
    value=80
)

connector = st.sidebar.selectbox(
    "Connector type",
    list(CONNECTOR_CODES.keys())
)

st.sidebar.divider()

st.sidebar.markdown("### ⚙️ Vehicle Summary")

st.sidebar.metric(
    "Battery capacity",
    f"{battery_capacity:.0f} kWh"
)

st.sidebar.metric(
    "Estimated maximum range",
    f"{maximum_range:.0f} km"
)

st.sidebar.progress(current_battery / 100)

st.sidebar.caption(
    f"Current battery level: {current_battery}%"
)

st.sidebar.divider()

st.sidebar.caption(
    "Vehicle specifications are user-entered estimates."
)


# =========================================================
# 8. MAIN HEADER
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-tag">SMART ELECTRIC MOBILITY</div>
    <h1>🔋 EV RouteMate</h1>
    <p>
        Plan smarter electric road trips, discover charging stations
        and understand your battery journey.
    </p>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 9. JOURNEY PLANNER
# =========================================================

st.markdown(
    '<div class="section-heading">🗺️ Journey Planner</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Enter your starting point and destination to discover your EV route.</div>',
    unsafe_allow_html=True
)

with st.container(border=True):

    col1, col2 = st.columns(2)

    with col1:

        source = st.text_input(
            "📍 Starting location",
            value="bengaluru"
        )

    with col2:

        destination = st.text_input(
            "🏁 Destination",
            value="mysuru"
        )

    search_button = st.button(
        "🔍  Find Route & Charging Stations",
        type="primary",
        use_container_width=True
    )


# Initialize session state

if "trip_data" not in st.session_state:
    st.session_state.trip_data = None

if "trip_source" not in st.session_state:
    st.session_state.trip_source = ""

if "trip_destination" not in st.session_state:
    st.session_state.trip_destination = ""

if "assistant_messages" not in st.session_state:
    st.session_state.assistant_messages = []


# Search button action

if search_button:

    if not source.strip() or not destination.strip():

        st.error(
            "Please enter both starting and destination locations."
        )

    else:

        try:

            with st.spinner(
                "Finding route and charging stations..."
            ):

                trip_data = asyncio.run(
                    fetch_trip_data(
                        source.strip(),
                        destination.strip(),
                        connector
                    )
                )

                st.session_state.trip_data = trip_data

                st.session_state.trip_source = source.strip()
                st.session_state.trip_destination = destination.strip()

                # Clear old chat when a new trip is calculated.
                st.session_state.assistant_messages = []

        except Exception as error:

            st.error(
                f"Unable to plan your journey: {error}"
            )


# =========================================================
# 10. DISPLAY JOURNEY RESULTS
# =========================================================

trip_data = st.session_state.trip_data

if trip_data:

    distance_km = trip_data["distance_km"]
    travel_seconds = trip_data["travel_seconds"]
    stations = trip_data["stations"]
    route_coordinates = trip_data["route_coordinates"]

    hours = 0
    minutes = 0

    if travel_seconds is not None:

        hours = int(travel_seconds // 3600)

        minutes = int(
            (travel_seconds % 3600) // 60
        )

    duration_text = f"{hours}h {minutes}m"

    # JOURNEY OVERVIEW

    st.divider()

    st.markdown(
        '<div class="section-heading">📊 Journey Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">A quick summary of your planned journey.</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🛣️ ROAD DISTANCE</div>
            <div class="metric-value">{distance_km:.1f} km</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">⏱️ TRAVEL DURATION</div>
            <div class="metric-value">{duration_text}</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:

        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">⚡ CHARGING STATIONS</div>
            <div class="metric-value">{len(stations)}</div>
        </div>
        """, unsafe_allow_html=True)

    # BATTERY ANALYSIS

    st.divider()

    st.markdown(
        '<div class="section-heading">🔋 Battery Analysis</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Estimated energy consumption based on your vehicle configuration.</div>',
        unsafe_allow_html=True
    )

    energy_per_km = battery_capacity / maximum_range

    energy_required = distance_km * energy_per_km

    starting_energy = (
        battery_capacity * current_battery / 100
    )

    remaining_energy = starting_energy - energy_required

    arrival_battery = (
        remaining_energy / battery_capacity
    ) * 100

    arrival_battery = max(0, arrival_battery)

    battery_col1, battery_col2, battery_col3 = st.columns(3)

    with battery_col1:

        st.markdown(f"""
        <div class="battery-card">
            <div class="battery-label">⚡ ENERGY REQUIRED</div>
            <div class="battery-value">{energy_required:.1f} kWh</div>
        </div>
        """, unsafe_allow_html=True)

    with battery_col2:

        st.markdown(f"""
        <div class="battery-card">
            <div class="battery-label">🔋 STARTING ENERGY</div>
            <div class="battery-value">{starting_energy:.1f} kWh</div>
        </div>
        """, unsafe_allow_html=True)

    with battery_col3:

        st.markdown(f"""
        <div class="battery-card">
            <div class="battery-label">🏁 ARRIVAL BATTERY</div>
            <div class="battery-value">{arrival_battery:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("Estimated battery remaining")

    st.progress(
        min(arrival_battery / 100, 1.0)
    )

    if remaining_energy < 0:

        st.error(
            "Your estimated battery is insufficient for this journey. "
            "You may need to charge during the trip."
        )

    elif arrival_battery < 20:

        st.warning(
            "You may reach your destination with a low battery. "
            "Consider planning a charging stop."
        )

    else:

        st.success(
            "Estimated battery is sufficient for this journey."
        )

    st.caption(
        "Battery results are estimates based on your entered "
        "vehicle capacity and range. Actual consumption may vary."
    )

    # ROUTE MAP

    st.divider()

    st.markdown(
        '<div class="section-heading">📍 Route Map</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Explore your route and the charging stations returned by TomTom.</div>',
        unsafe_allow_html=True
    )

    if route_coordinates:

        map_coordinates = [
            (point[1], point[0])
            for point in route_coordinates
        ]

        center_lat = sum(
            point[0] for point in map_coordinates
        ) / len(map_coordinates)

        center_lon = sum(
            point[1] for point in map_coordinates
        ) / len(map_coordinates)

        route_map = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=8,
            control_scale=True
        )

        folium.PolyLine(
            map_coordinates,
            color="#16803c",
            weight=5,
            opacity=0.85,
            tooltip="Your EV Route"
        ).add_to(route_map)

        folium.Marker(
            map_coordinates[0],
            tooltip="Starting Location",
            popup=st.session_state.trip_source,
            icon=folium.Icon(
                color="green",
                icon="play"
            )
        ).add_to(route_map)

        folium.Marker(
            map_coordinates[-1],
            tooltip="Destination",
            popup=st.session_state.trip_destination,
            icon=folium.Icon(
                color="red",
                icon="flag"
            )
        ).add_to(route_map)

        for station in stations:

            popup_text = f"""
            <b>{station['name']}</b><br>
            {station['address']}<br>
            {station['distance']:.1f} km along route
            """

            folium.Marker(
                location=[
                    station["latitude"],
                    station["longitude"]
                ],
                tooltip=station["name"],
                popup=folium.Popup(
                    popup_text,
                    max_width=300
                ),
                icon=folium.Icon(
                    color="blue",
                    icon="bolt",
                    prefix="fa"
                )
            ).add_to(route_map)

        route_map.fit_bounds(map_coordinates)

        st_folium(
            route_map,
            width=None,
            height=550,
            key="route_map"
        )

    else:

        st.warning(
            "TomTom returned route information, but route geometry "
            "could not be extracted. The map cannot display the route yet."
        )

    # CHARGING STATIONS

    st.divider()

    st.markdown(
        '<div class="section-heading">⚡ Charging Stations</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">Discover charging locations along your journey.</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"Showing {len(stations)} unique stations. "
        f"Removed {trip_data['duplicate_count']} duplicate records."
    )

    power_filter = st.selectbox(
        "Filter by charging power",
        [
            "All stations",
            "Below 50 kW",
            "50–100 kW",
            "Above 100 kW"
        ]
    )

    filtered_stations = []

    for station in stations:

        powers = []

        for option in station["connectors"]:

            try:

                if option["power"] is not None:
                    powers.append(float(option["power"]))

            except (ValueError, TypeError):
                pass

        if power_filter == "All stations":

            filtered_stations.append(station)

        elif power_filter == "Below 50 kW":

            if any(power < 50 for power in powers):
                filtered_stations.append(station)

        elif power_filter == "50–100 kW":

            if any(50 <= power <= 100 for power in powers):
                filtered_stations.append(station)

        elif power_filter == "Above 100 kW":

            if any(power > 100 for power in powers):
                filtered_stations.append(station)

    st.write(
        f"Showing {len(filtered_stations)} stations"
    )

    if not filtered_stations:

        st.info(
            "No stations match this filter."
        )

    else:

        col1, col2 = st.columns(2)

        for index, station in enumerate(filtered_stations):

            target_col = col1 if index % 2 == 0 else col2

            with target_col:

                connector_text = []

                for option in station["connectors"]:

                    power = option["power"]
                    current = option["current"]

                    if power is not None:

                        connector_text.append(
                            f"{power} kW · {current or 'Charging'}"
                        )

                    else:

                        connector_text.append(
                            f"{option['name']} · {current or 'Charging'}"
                        )

                if not connector_text:

                    connector_text = [
                        "Power information unavailable"
                    ]

                st.markdown(f"""
                <div class="station-card">
                    <h4>⚡ {station['name']}</h4>
                    <p>📍 {station['address']}</p>
                    <p><b>Distance:</b> {station['distance']:.1f} km along route</p>
                    <p><b>Connectors:</b> {" | ".join(connector_text)}</p>
                    <p class="small-note">
                        TomTom data. Live charger availability is not verified.
                    </p>
                </div>
                """, unsafe_allow_html=True)

    st.caption(
        "Station search results may be incomplete. "
        "Always verify charger details before travelling."
    )

# =========================================================
# 10A. EV CHARGING STATION EXPLORER - OPEN CHARGE MAP
# =========================================================

st.divider()

st.markdown(
    '<div class="section-heading">🌍 EV Charging Station Explorer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">Explore electric vehicle charging locations listed in Open Charge Map. This is separate from the TomTom route search above.</div>',
    unsafe_allow_html=True
)

if st.button("⚡ Load Charging Stations", type="secondary"):
    try:
        with st.spinner("Fetching charging station details..."):
            st.session_state.ocm_karnataka_stations = fetch_karnataka_stations()
            st.session_state.ocm_fetch_error = None
    except Exception as error:
        st.session_state.ocm_fetch_error = str(error)

if st.session_state.get("ocm_fetch_error"):
    st.error(f"Charging station request failed: {st.session_state.ocm_fetch_error}")

ocm_stations = st.session_state.get("ocm_karnataka_stations", [])

if ocm_stations:
    st.success(f"Successfully loaded {len(ocm_stations)} charging locations.")

    ocm_map = folium.Map(
        location=[15.0, 76.0],
        zoom_start=7,
        control_scale=True
    )

    marker_cluster = None

    for station in ocm_stations:
        connector_summary = ", ".join(
            f"{item['name']} ({item['power']} kW)" if item.get("power") else item["name"]
            for item in station["connectors"]
        ) or "Connector information not listed"

        popup_html = (
            f"<b>{station['name']}</b><br>{station['address']}<br>"
            f"Operator: {station['operator'] or 'Not listed'}<br>"
            f"Status: {station['status']}<br>"
            f"Connectors: {connector_summary}"
        )

        folium.Marker(
            location=[station["latitude"], station["longitude"]],
            tooltip=station["name"],
            popup=folium.Popup(popup_html, max_width=350),
            icon=folium.Icon(color="green", icon="bolt", prefix="fa")
        ).add_to(ocm_map)

    st_folium(ocm_map, width=None, height=560, key="ocm_karnataka_map")

    with st.expander("View Charging Station List"):
        for station in ocm_stations:
            st.markdown(f"**{station['name']}**")
            st.write(station["address"] or "Address not listed")
            st.caption(
                f"Operator: {station['operator'] or 'Not listed'} · "
                f"Status: {station['status']} · "
                f"Connectors: {len(station['connectors'])}"
            )
            st.divider()

    st.caption(
        "Data: Open Charge Map. Community-maintained records may be incomplete or outdated; "
        "status labels do not confirm real-time charger availability. Please verify before travelling."
    )

else:
    st.info("Select 'Load Charging Stations' to fetch the available charging station listing.")

# =========================================================
# 11. AI ASSISTANT - GROQ + TOMTOM MCP DATA
# =========================================================

def create_trip_context():

    trip_data = st.session_state.get("trip_data")

    if not trip_data:
        return "No route has been calculated yet."

    source = st.session_state.get(
        "trip_source",
        "Unknown"
    )

    destination = st.session_state.get(
        "trip_destination",
        "Unknown"
    )

    distance = trip_data["distance_km"]
    travel_seconds = trip_data["travel_seconds"]
    stations = trip_data["stations"]

    duration = "Not available"

    if travel_seconds is not None:

        hours = int(travel_seconds // 3600)

        minutes = int(
            (travel_seconds % 3600) // 60
        )

        duration = f"{hours} hours {minutes} minutes"

    # Vehicle battery calculations

    energy_per_km = battery_capacity / maximum_range

    energy_required = distance * energy_per_km

    starting_energy = (
        battery_capacity * current_battery / 100
    )

    remaining_energy = starting_energy - energy_required

    arrival_battery = (
        remaining_energy / battery_capacity
    ) * 100

    arrival_battery = max(0, arrival_battery)

    context = f"""
CURRENT JOURNEY INFORMATION:

Starting location: {source}
Destination: {destination}
Road distance: {distance:.1f} km
Estimated travel duration: {duration}
Traffic information: Historical traffic estimate only.

VEHICLE INFORMATION:

Vehicle: {vehicle_name}
Battery capacity: {battery_capacity} kWh
Maximum estimated range: {maximum_range} km
Current battery: {current_battery}%
Connector preference: {connector}

Estimated energy required: {energy_required:.1f} kWh
Estimated starting energy: {starting_energy:.1f} kWh
Estimated arrival battery: {arrival_battery:.1f}%

CHARGING STATIONS FROM TOMTOM MCP:

Total unique stations found: {len(stations)}
"""

    for index, station in enumerate(stations[:40], start=1):

        context += f"""

Station {index}:
Name: {station['name']}
Address: {station['address']}
Distance along route: {station['distance']:.1f} km
Connectors:
"""

        if station["connectors"]:

            for connector_info in station["connectors"]:

                context += (
                    f"- {connector_info['name']}, "
                    f"Power: {connector_info['power']} kW, "
                    f"Current: {connector_info['current']}\n"
                )

        else:

            context += "- Connector details unavailable\n"

    if len(stations) > 40:

        context += (
            "\nOnly the first 40 stations are included in this context.\n"
        )

    context += """

IMPORTANT DATA LIMITATIONS:

- These stations were returned by TomTom MCP.
- Charger occupancy and live availability are not verified.
- Do not invent charging prices, availability or missing station details.
- Station distance is distance along the route, not necessarily driving distance from the road.
"""

    return context


def ask_ev_assistant(question):

    if not GROQ_API_KEY:

        return (
            "Groq API key is missing. "
            "Please check your .env file."
        )

    trip_context = create_trip_context()

    client = Groq(
        api_key=GROQ_API_KEY
    )

    response = client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": """
You are EV RouteMate, a helpful electric vehicle travel assistant.

Your job is to help users understand EV journeys, charging stations,
battery estimates and electric vehicle travel.

Use simple, clear English.

IMPORTANT RULES:

1. Use the supplied TomTom MCP journey and charging station data
   when answering questions about the current trip.

2. Never invent route details or charging station information.

3. Never claim that a charger is currently available.

4. Do not treat station opening hours as charger availability.

5. Use the supplied battery estimates and explain that they are estimates.

6. If the user asks about a trip that has not been calculated,
   ask them to calculate the route first.

7. You may answer general EV questions using your general knowledge.

8. Clearly distinguish general advice from information returned by TomTom.

9. If the requested information is missing, say that it is unavailable.

10. Keep answers concise, friendly and practical.
"""
            },
            {
                "role": "user",
                "content": f"""
CURRENT TRIP DATA:

{trip_context}

USER QUESTION:

{question}
"""
            }
        ],

        temperature=0.2
    )

    return response.choices[0].message.content


# =========================================================
# 12. AI ASSISTANT INTERFACE
# =========================================================
st.divider()

st.markdown("""
<div class="assistant-banner">
    <h3>🤖 EV RouteMate AI Assistant</h3>
    <p>
        Your personal EV travel assistant. Ask about your route,
        charging stations, battery usage or electric vehicles.
    </p>
</div>
""", unsafe_allow_html=True)

# Display previous conversation
for message in st.session_state.assistant_messages:

    with st.chat_message(message["role"]):
        st.write(message["content"])


# User input
user_question = st.chat_input(
    "Ask something about your EV journey..."
)


if user_question:

    # Save user question
    st.session_state.assistant_messages.append({
        "role": "user",
        "content": user_question
    })

    # Generate AI answer
    with st.chat_message("assistant"):

        with st.spinner("Analyzing your EV journey..."):

            try:
                answer = ask_ev_assistant(user_question)

            except Exception as error:
                answer = f"Unable to get an answer: {error}"

        st.write(answer)

    # Save assistant answer
    st.session_state.assistant_messages.append({
        "role": "assistant",
        "content": answer
    })

    # Refresh to display the updated conversation
    st.rerun()

# =========================================================
# 13. FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="
    text-align: center;
    padding: 18px 5px;
    color: #718078;
    font-size: 12px;
">
    <div style="font-size: 23px;">🔋</div>
    <b style="color: #176b3a;">EV RouteMate</b>
    <br>
    Making electric road trips smarter and simpler.<br>Charging location data: Open Charge Map (attribution applies).
</div>
""", unsafe_allow_html=True)
