import socket
import threading
import time
import json
import random

# ==========================================
# REUSABLE STATION SERVER LOGIC
# ==========================================
# This script can be run standalone OR imported by Streamlit to host the 
# socket server internally.
# ==========================================

HOST = '127.0.0.1'
PORT = 65432

def generate_station_data():
    return {
        "timestamp": time.time(),
        "g_force": round(random.uniform(0.0, 1.0), 2),
        "stability": round(random.uniform(85.0, 99.9), 1),
        "pressure": round(random.uniform(98.0, 102.5), 2),
        "temperature": round(random.uniform(18.0, 24.0), 1),
        "status": "Active"
    }

def handle_client(client_socket, address):
    try:
        while True:
            data = generate_station_data()
            packet = json.dumps(data) + "\n"
            client_socket.sendall(packet.encode('utf-8'))
            time.sleep(1)
    except:
        pass
    finally:
        client_socket.close()

def start_socket_server_internal():
    """Start the server in a non-blocking loop (Internal use for Streamlit)."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        server.bind((HOST, PORT))
        server.listen(5)
        print(f"[INTERNAL SERVER] Listening on {HOST}:{PORT}")
        while True:
            client, addr = server.accept()
            t = threading.Thread(target=handle_client, args=(client, addr), daemon=True)
            t.start()
    except Exception as e:
        print(f"[SERVER ERROR] {e}")
    finally:
        server.close()

if __name__ == "__main__":
    # If run standalone, it works like the original server.py
    start_socket_server_internal()
