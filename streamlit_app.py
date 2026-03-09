import streamlit as st
import socket
import json
import time
import threading
from server_logic import start_socket_server_internal

# ==========================================
# STREAMLIT WEATHER APP (WEB DASHBOARD)
# ==========================================
# FOR CN PROJECT VIVA: Still uses Socket communication for high-speed streaming
# but converts the Desktop UI to a Web Dashboard.
# ==========================================

# SERVER CONFIGURATION
SERVER_IP = '127.0.0.1'
SERVER_PORT = 65432

# 1. START INTERNAL SOCKET SERVER IN BACKGROUND
# Streamlit Cloud only runs ONE Python script. 
# We start our socket server in a separate thread so it can talk to the 
# Streamlit client app on 'localhost'.
if 'server_started' not in st.session_state:
    threading.Thread(target=start_socket_server_internal, daemon=True).start()
    st.session_state['server_started'] = True

# UI PAGE CONFIG
st.set_page_config(page_title="Antigravity Web Dashboard", page_icon="🛰️", layout="wide")

# STYLING (Aesthetics)
st.markdown("""
<style>
    .main { background-color: #0e1117; color: white; font-family: 'Courier New', monospace; }
    .stMetric { border: 1px solid #00FFFF; padding: 20px; border-radius: 10px; box-shadow: 0 0 10px #00FFFF; }
    .warning { border: 2px solid red !important; animation: blinker 1s linear infinite; }
    @keyframes blinker { 50% { opacity: 0; } }
</style>
""", unsafe_allow_html=True)

# SIDEBAR MONITORING
st.sidebar.title("📡 Station Status")
status_placeholder = st.sidebar.empty()
lat_placeholder = st.sidebar.empty()

# MAIN DASHBOARD UI
st.title("🛰️ Antigravity Research Station: Live Web Telemetry")
st.write("---")

col1, col2 = st.columns(2)
col3, col4 = st.columns(2)

# Create placeholders for live updates
g_placeholder = col1.empty()
s_placeholder = col2.empty()
p_placeholder = col3.empty()
t_placeholder = col4.empty()

# CHART FOR GRAVITY TRENDS
chart_placeholder = st.empty()
g_history = []  # Store local history for charting

# 2. CLIENT RECEIVE LOGIC
def connect_and_stream():
    """Client-side: Connect to the (internal) socket server and stream data."""
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.settimeout(3)
    
    try:
        client_socket.connect((SERVER_IP, SERVER_PORT))
        status_placeholder.success("STATION ONLINE (CONNECTED TO SOCKET)")
        
        # Continuous Read loop from Socket
        with client_socket.makefile('r', encoding='utf-8') as stream:
            for line in stream:
                try:
                    data = json.loads(line)
                    latency = round((time.time() - data['timestamp']) * 1000, 2)
                    
                    # Store history for visualization
                    g_history.append(data['g_force'])
                    if len(g_history) > 20: g_history.pop(0)
                    
                    # Update Metrics
                    g_placeholder.metric("Current G-Force", f"{data['g_force']} g", 
                                        delta="SUDDEN" if abs(data['g_force'] - 0.5) > 0.4 else None)
                    s_placeholder.metric("Levitation Stability", f"{data['stability']} %")
                    p_placeholder.metric("Atmospheric Pressure", f"{data['pressure']} kPa")
                    t_placeholder.metric("Internal Temperature", f"{data['temperature']} °C")
                    
                    # Update Latency & Status
                    lat_placeholder.info(f"Socket Latency: {latency} ms")
                    
                    # Update Trend Chart
                    chart_placeholder.line_chart(g_history)
                    
                    # Sleep slightly to prevent CPU overload while maintaining real-time feel
                    time.sleep(0.1)
                    
                except json.JSONDecodeError:
                    continue
                    
    except Exception as e:
        status_placeholder.error(f"STATION OFFLINE: {e}")
        st.error("Make sure Server logic is starting correctly (INTERNAL ERROR).")
    finally:
        client_socket.close()

# INITIALIZE STREAM
if st.button("🔌 INITIATE TCP HANDSHAKE & STREAM LIVE DATA"):
    connect_and_stream()
else:
    st.info("Click the button above to begin the TCP/IP socket handshake and start receiving real-time payloads.")
