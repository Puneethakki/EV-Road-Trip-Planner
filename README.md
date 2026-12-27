# ⚡ EV RouteMate – EV Charging and Road Trip Planner

An AI-powered Electric Vehicle (EV) Charging and Road Trip Planner built using Python and Streamlit.

## 🚀 Project Overview

EV RouteMate helps electric vehicle users plan their journeys, explore charging stations, understand battery requirements, and get assistance through an AI-powered chatbot.

The application integrates mapping services, EV charging station data, and AI capabilities to support EV travel planning.

## ✨ Features

- **EV Route Planning:** Plan routes using TomTom Maps and MCP integration.
- **Charging Station Explorer:** Discover EV charging stations using Open Charge Map API.
- **Interactive Maps:** Visualize routes and charging station locations.
- **Battery Calculations:** Estimate energy consumption based on vehicle information and travel distance.
- **AI Assistant:** Ask questions about EV journeys, charging stations, and electric vehicles.
- **MCP Integration:** Connect mapping and charging station services through Model Context Protocol.

## 🛠️ Technologies Used

- Python
- Streamlit
- Groq API
- TomTom Maps API
- Open Charge Map API
- Model Context Protocol (MCP)
- Folium
- Requests

## 📁 Project Structure

```text
EV_Road_Trip_Planner/
│
├── app.py
├── app-x.py
├── mcp_connection.py
├── mcp_config.json
├── test_tomtom.py
├── ev_highway_data.txt
├── ev.jpg
├── requirements.txt
├── .env.example
└── .gitignore
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Puneethakki/EV-Road-Trip-Planner.git
```

### 2. Navigate to the project

```bash
cd EV-Road-Trip-Planner
```

### 3. Create a virtual environment

```bash
python3 -m venv venv
```

### 4. Activate the environment (Mac)

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API keys

Create a `.env` file using `.env.example` as a template.

Add your own API keys:

- Groq API Key
- TomTom API Key
- Open Charge Map API Key

Never upload your actual `.env` file or API keys to GitHub.

### 7. Run the application

```bash
streamlit run app.py
```

## 🔐 Security

API keys are stored in environment variables and excluded from Git tracking using `.gitignore`.

## 👨‍💻 Author

**Puneeth**

GitHub: https://github.com/Puneethakki

## 📌 Project

EV RouteMate – EV Charging and Road Trip Planner
