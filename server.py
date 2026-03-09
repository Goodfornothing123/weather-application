import socket
import threading
import time
import json
import random

# ==========================================
# ANTIGRAVITY RESEARCH STATION SERVER
# ==========================================
# Author: Antigravity Assistant
# Purpose: CN Project - Simulate Real-time Antigravity Station data via TCP/IP Sockets
# ==========================================

# SERVER CONFIGURATION
HOST = '127.0.0.1'  # Localhost
PORT = 65432        # Arbitrary non-privileged port

def generate_station_data():
    """Simulate real-time station data."""
    # Current G-Force (0.0g to 1.0g)
    g_force = round(random.uniform(0.0, 1.0), 2)
    
    # Levitation Stability (Percentage)
    stability = round(random.uniform(85.0, 99.9), 1)
    
    # Atmospheric Pressure (kPa)
    pressure = round(random.uniform(98.0, 102.5), 2)
    
    # Temperature (Celsius)
    temperature = round(random.uniform(18.0, 24.0), 1)
    
    return {
        "timestamp": time.time(),
        "g_force": g_force,
        "stability": stability,
        "pressure": pressure,
        "temperature": temperature,
        "status": "Active"
    }

def handle_client(client_socket, address):
    """Handle individual client connections."""
    print(f"[NEW CONNECTION] {address} connected.")
    
    try:
        while True:
            # 1. GENERATE PACKET
            # ==========================================
            # DATA PACKET STRUCTURE:
            # - timestamp: Server current time for latency (Ping) calculation by client
            # - g_force: simulated gravity force
            # - stability: levitation status
            # - pressure/temperature: environmental readings
            # ==========================================
            data = generate_station_data()
            
            # Serialize to JSON and encode to bytes
            # We add a newline separator \n to delineate packets in the stream
            packet = json.dumps(data) + "\n"
            
            # 2. DATA TRANSFER
            # Send data through the socket
            client_socket.sendall(packet.encode('utf-8'))
            
            # Wait for 1 second before sending the next update
            time.sleep(1)
            
    except (ConnectionResetError, BrokenPipeError):
        print(f"[DISCONNECTED] Client {address} disconnected abruptly.")
    except Exception as e:
        print(f"[ERROR] {e}")
    finally:
        client_socket.close()

def start_server():
    """Initialize the Server Socket and listen for connections."""
    
    # TCP HANDSHAKE EXPLANATION (For CN Viva):
    # ==========================================
    # 1. The server creates a socket using socket.AF_INET (IPv4) and socket.SOCK_STREAM (TCP).
    # 2. It binds to an IP/Port and starts listening.
    # 3. When a client calls connect(), the 3-Way Handshake happens:
    #    - Client sends SYN
    #    - Server sends SYN-ACK
    #    - Client sends ACK
    # 4. Connection is established.
    # ==========================================
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Reuse address to avoid 'Address already in use' errors during debugging
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((HOST, PORT))
        server.listen()
        print(f"[RUNNING] Antigravity Research Station Server on {HOST}:{PORT}")
        print("Waiting for researchers to connect...")
        
        while True:
            client_socket, address = server.accept()
            # Start a thread for each client so the server doesn't block
            thread = threading.Thread(target=handle_client, args=(client_socket, address))
            thread.daemon = True
            thread.start()
            print(f"[ACTIVE CONNECTIONS] {threading.active_count() - 1}")
            
    except Exception as e:
        print(f"[FATAL ERROR] {e}")
    finally:
        server.close()

if __name__ == "__main__":
    start_server()
