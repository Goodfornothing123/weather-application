import socket
import threading
import json
import time
import customtkinter as ctk
from tkinter import messagebox
import random

# ==========================================
# CLIENT: ANTIGRAVITY WEATHER APP (DASHBOARD)
# ==========================================
# Author: Antigravity Assistant
# Purpose: CN Project - Dashboard for 'Antigravity Research Station' monitoring
# ==========================================

# NETWORKING CONFIGURATION
SERVER_IP = '127.0.0.1'
SERVER_PORT = 65432
TIMEOUT_LIMIT = 5  # Connection timeout in seconds

class AntigravityClient(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # DARK-THEME DASHBOARD SETTINGS
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.title("Antigravity Research Dashboard")
        self.geometry("800x600")
        
        # PERSISTENT STORAGE FOR G-FORCE FLUCTUATION ALERTS
        self.last_g_force = 1.0  # Initial "Normal" gravity
        
        # UI INITIALIZATION
        self._setup_ui()
        
        # START NETWORKING THREAD
        self.is_connected = False
        self.stop_thread = threading.Event()
        self.network_thread = threading.Thread(target=self._receive_data, daemon=True)
        self.network_thread.start()
        
        # START ANIMATION (Zero-Gravity Simulation)
        self._animate_floating_elements()
        
    def _setup_ui(self):
        """Build a futuristic dashboard UI."""
        
        # CREATE CANVAS FOR FLOATING ELEMENTS
        self.canvas = ctk.CTkCanvas(self, width=800, height=200, bg="#1a1a1a", highlightthickness=0)
        self.canvas.pack(fill="x", pady=20)
        
        # Create 'Floating Bubbles' for stylistic effect
        self.bubbles = []
        for _ in range(10):
            x = random.randint(50, 750)
            y = random.randint(20, 180)
            radius = random.randint(5, 15)
            # Create a transparent-look bubble (Cyan stroke)
            bubble = self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, 
                                          outline="#00FFFF", width=2)
            # Speed/Direction components
            self.bubbles.append({"id": bubble, "vx": random.uniform(-1, 1), "vy": random.uniform(-1, 1)})
            
        # DATA DASHBOARD FRAME
        self.dashboard = ctk.CTkFrame(self, corner_radius=15, border_width=2, border_color="#333333")
        self.dashboard.pack(padx=30, pady=10, fill="both", expand=True)
        
        # Grid Configuration
        self.dashboard.grid_columnconfigure((0, 1), weight=1)
        
        # Indicators
        self.lbl_gforce = ctk.CTkLabel(self.dashboard, text="G-Force: -- g", font=("Orbitron", 24, "bold"), text_color="#00FFFF")
        self.lbl_gforce.grid(row=0, column=0, padx=20, pady=20)
        
        self.lbl_stability = ctk.CTkLabel(self.dashboard, text="Stability: -- %", font=("Orbitron", 24, "bold"), text_color="#FF00FF")
        self.lbl_stability.grid(row=0, column=1, padx=20, pady=20)
        
        self.lbl_pressure = ctk.CTkLabel(self.dashboard, text="Pressure: -- kPa", font=("Courier", 18))
        self.lbl_pressure.grid(row=1, column=0, padx=20, pady=10)
        
        self.lbl_temp = ctk.CTkLabel(self.dashboard, text="Temperature: -- °C", font=("Courier", 18))
        self.lbl_temp.grid(row=1, column=1, padx=20, pady=10)
        
        # STATUS & LATENCY FOOTER
        self.status_bar = ctk.CTkFrame(self, height=40, fg_color="transparent")
        self.status_bar.pack(side="bottom", fill="x", padx=10, pady=5)
        
        self.lbl_status = ctk.CTkLabel(self.status_bar, text="Status: DISCONNECTED", text_color="red", font=("Arial", 12))
        self.lbl_status.pack(side="left", padx=10)
        
        self.lbl_ping = ctk.CTkLabel(self.status_bar, text="Latency: -- ms", text_color="#777777", font=("Arial", 12))
        self.lbl_ping.pack(side="right", padx=10)
        
        # EMERGENCY OVERLAY (Hidden by default)
        self.warning_banner = ctk.CTkLabel(self.dashboard, text="⚠️ GRAVITY FLUCTUATION WARNING ⚠️", 
                                         text_color="red", font=("Orbitron", 14, "bold"))
        # grid but don't show yet (use grid_forget/grid later)

    def _animate_floating_elements(self):
        """Update floating particles for zero-gravity simulation."""
        for b in self.bubbles:
            # Move visually
            self.canvas.move(b['id'], b['vx'], b['vy'])
            pos = self.canvas.coords(b['id'])
            
            # Boundary checks
            if pos[0] <= 0 or pos[2] >= 800: b['vx'] = -b['vx']
            if pos[1] <= 0 or pos[3] >= 200: b['vy'] = -b['vy']
            
            # Add a slight "floaty" jitter
            b['vx'] += random.uniform(-0.05, 0.05)
            b['vy'] += random.uniform(-0.05, 0.05)
            
        self.after(30, self._animate_floating_elements)

    def _receive_data(self):
        """Core Networking Logic for TCP Reception."""
        
        # HANDSHAKE & ERROR HANDLING (FOR CN VIVA)
        # ==========================================
        # 1. Connection using a timeout to handle Offline Server scenarios.
        # 2. Sequential recv() calls process the byte-stream until \n (Delimiter).
        # ==========================================
        
        while not self.stop_thread.is_set():
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.settimeout(TIMEOUT_LIMIT)
            
            try:
                self._update_status("CONNECTING...", "orange")
                client_socket.connect((SERVER_IP, SERVER_PORT))
                self.is_connected = True
                self._update_status("STATION ONLINE", "#00FF00")
                
                # Use makefile() for easier line-based reading (\n)
                with client_socket.makefile('r', encoding='utf-8') as stream:
                    for line in stream:
                        if self.stop_thread.is_set(): break
                        
                        # PROCESS DATA PACKET
                        try:
                            # 1. LATENCY (PING) CALCULATION
                            # Client Time - Server Timestamp = Round-Trip Time approx.
                            packet = json.loads(line)
                            latency = round((time.time() - packet['timestamp']) * 1000, 2)
                            
                            # 2. UPDATE UI (Thread-Safe update)
                            self.after(0, lambda p=packet, l=latency: self._update_ui(p, l))
                            
                        except json.JSONDecodeError:
                            continue
                            
            except (socket.timeout, ConnectionRefusedError):
                self._update_status("STATION OFFLINE (RETRYING...)", "red")
                self.after(1000, lambda: self._update_ui_reset())
                time.sleep(2) # Wait before retry
                
            except Exception as e:
                print(f"[RECEPTION ERROR] {e}")
                self.is_connected = False
                break
            finally:
                client_socket.close()

    def _update_status(self, text, color):
        self.after(0, lambda: self.lbl_status.configure(text=f"Status: {text}", text_color=color))

    def _update_ui(self, data, latency):
        """Update dashboard labels with received real-time data."""
        self.lbl_gforce.configure(text=f"G-Force: {data['g_force']} g")
        self.lbl_stability.configure(text=f"Stability: {data['stability']} %")
        self.lbl_pressure.configure(text=f"Pressure: {data['pressure']} kPa")
        self.lbl_temp.configure(text=f"Temperature: {data['temperature']} °C")
        self.lbl_ping.configure(text=f"Latency: {latency} ms")
        
        # WARNING ALERT LOGIC (Sudden FLUCTUATION)
        # Check if G-Force changed by more than 0.3g since last update
        diff = abs(data['g_force'] - self.last_g_force)
        if diff > 0.35:
            self._trigger_warning(True)
        else:
            self._trigger_warning(False)
            
        self.last_g_force = data['g_force']

    def _update_ui_reset(self):
        self.lbl_gforce.configure(text="G-Force: -- g")
        self.lbl_stability.configure(text="Stability: -- %")
        self.lbl_ping.configure(text="Latency: -- ms")

    def _trigger_warning(self, active):
        if active:
            self.warning_banner.grid(row=2, column=0, columnspan=2, pady=10)
            self.dashboard.configure(border_color="red")
        else:
            self.warning_banner.grid_forget()
            self.dashboard.configure(border_color="#333333")

    def on_closing(self):
        self.stop_thread.set()
        self.destroy()

if __name__ == "__main__":
    app = AntigravityClient()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
