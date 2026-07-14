# frontend/views/location.py
import customtkinter as ctk
from datetime import datetime

class LocationView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F8FAFC")
        
        # Configure layout split: Left Sidebar Control Panel & Right Live Monitor Context
        self.grid_columnconfigure(0, weight=1)  # Filter & History panel
        self.grid_columnconfigure(1, weight=3)  # Map simulation & telemetry metrics
        self.grid_rowconfigure(0, weight=1)

        # Mock Database State for testing the visual interface flow cleanly
        self.mock_vehicles = [
            {
                "id": 1, "plate": "KDM 420X", "model": "Toyota Hiace (Matatu)", "status": "In Motion",
                "driver": "Moses Omondi", "work_id": "VFM-1024", "phone": "+254 712 345678",
                "authorized": True, "assignment_age_mins": 12, "route_distance_km": 142.5
            },
            {
                "id": 2, "plate": "KCB 884Y", "model": "Isuzu FRR Tipper", "status": "Parked",
                "driver": "John Kiprop", "work_id": "VFM-0941", "phone": "+254 722 987654",
                "authorized": True, "assignment_age_mins": 45, "route_distance_km": 0.0
            },
            {
                "id": 3, "plate": "KDC 112Z", "model": "Mitsubishi Fuso", "status": "In Repair",
                "driver": "None (Garage Registry)", "work_id": "N/A", "phone": "N/A",
                "authorized": False, "assignment_age_mins": 0, "route_distance_km": 12.3
            },
            {
                "id": 4, "plate": "KBC 555A", "model": "Nissan NV200", "status": "In Motion",
                "driver": "Brian Kamau", "work_id": "VFM-2051", "phone": "+254 733 111222",
                "authorized": False, "assignment_age_mins": 35, "route_distance_km": 68.2
            }
        ]
        self.selected_vehicle = self.mock_vehicles[0]
        self.active_filter = "All"

        self.setup_left_panel()
        self.setup_right_panel()
        self.refresh_vehicle_list()
        self.update_details_pane()

    def setup_left_panel(self):
        # Left Panel Wrapper Card
        left_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        left_frame.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        left_frame.grid_columnconfigure(0, weight=1)
        left_frame.grid_rowconfigure(4, weight=1)  # Vehicle list expanding row

        # Section 1: Fleet Status Filter Segment
        lbl_filter = ctk.CTkLabel(left_frame, text="FLEET STATUS FILTERS", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748B")
        lbl_filter.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.filter_menu = ctk.CTkSegmentedButton(
            left_frame, values=["All", "In Motion", "Parked", "In Repair"],
            command=self.handle_filter_change, fg_color="#F1F5F9", selected_color="#2563EB"
        )
        self.filter_menu.set("All")
        self.filter_menu.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="ew")

        # Section 2: Historical Playback Calendar Picker Layout
        lbl_history = ctk.CTkLabel(left_frame, text="HISTORICAL ROUTE LOGS", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748B")
        lbl_history.grid(row=2, column=0, padx=15, pady=(10, 5), sticky="w")

        hist_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        hist_frame.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="ew")
        hist_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Dynamic Dropdowns for Past Month Tracking Analysis
        months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        days = [str(i).zfill(2) for i in range(1, 32)]

        self.drop_day = ctk.CTkComboBox(hist_frame, values=days, height=32, width=65, fg_color="#F8FAFC")
        self.drop_day.set(str(datetime.now().day).zfill(2))
        self.drop_day.grid(row=0, column=0, padx=2)

        self.drop_month = ctk.CTkComboBox(hist_frame, values=months, height=32, width=80, fg_color="#F8FAFC")
        self.drop_month.set(months[datetime.now().month - 1])
        self.drop_month.grid(row=0, column=1, padx=2)

        btn_fetch_history = ctk.CTkButton(
            hist_frame, text="Query", height=32, fg_color="#0F172A", hover_color="#1E293B",
            font=ctk.CTkFont(size=12, weight="bold"), command=self.load_historical_route_metrics
        )
        btn_fetch_history.grid(row=0, column=2, padx=2, sticky="ew")

        # Section 3: Scrollable Active Vehicle Registry List
        self.vehicle_list_container = ctk.CTkScrollableFrame(left_frame, fg_color="#F8FAFC", label_text="Monitored Fleet List")
        self.vehicle_list_container.grid(row=4, column=0, padx=15, pady=(0, 15), sticky="nsew")

    def setup_right_panel(self):
        # Right Panel Display Board Split
        self.right_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        self.right_frame.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")
        self.right_frame.grid_columnconfigure(0, weight=1)
        self.right_frame.grid_rowconfigure(1, weight=1) # Simulated Canvas row

        # Upper Deck: Details Context Banner Frame
        self.details_header = ctk.CTkFrame(self.right_frame, fg_color="#F8FAFC", height=120, corner_radius=8)
        self.details_header.grid(row=0, column=0, padx=15, pady=15, sticky="ew")
        self.details_header.grid_propagate(False)
        self.details_header.grid_columnconfigure((0, 1), weight=1)

        # Lower Deck: Maps Visual Sandbox Layer
        self.map_mock_canvas = ctk.CTkFrame(self.right_frame, fg_color="#E2E8F0", corner_radius=8)
        self.map_mock_canvas.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        self.map_mock_canvas.grid_columnconfigure(0, weight=1)
        self.map_mock_canvas.grid_rowconfigure(0, weight=1)

        self.lbl_canvas_placeholder = ctk.CTkLabel(
            self.map_mock_canvas, text="🗺️ Map Graphic Engine Rendering Canvas Layer\n[Real-Time GPS Tracking Dashboard View Context Active]",
            font=ctk.CTkFont(size=14, weight="normal"), 
            text_color="#475569"
        )
        # FIXED: Removed explicit sticky="center" to prevent core layout geometry engine compilation crash
        self.lbl_canvas_placeholder.grid(row=0, column=0)

    def refresh_vehicle_list(self):
        # Wipe running entries in the sidebar container list safely
        for widget in self.vehicle_list_container.winfo_children():
            widget.destroy()

        # Render filtered list targets
        for vehicle in self.mock_vehicles:
            if self.active_filter != "All" and vehicle["status"] != self.active_filter:
                continue

            btn = ctk.CTkButton(
                self.vehicle_list_container, text=f"🚗 {vehicle['plate']} • {vehicle['status']}",
                anchor="w", fg_color="transparent", text_color="#1E293B", hover_color="#E2E8F0",
                height=35, font=ctk.CTkFont(size=13),
                command=lambda v=vehicle: self.select_active_vehicle(v)
            )
            btn.pack(fill="x", padx=5, pady=3)

    def select_active_vehicle(self, vehicle_context):
        self.selected_vehicle = vehicle_context
        self.update_details_pane()

    def handle_filter_change(self, value):
        self.active_filter = value
        self.refresh_vehicle_list()

    def update_details_pane(self):
        # Refresh Header Canvas
        for widget in self.details_header.winfo_children():
            widget.destroy()

        v = self.selected_vehicle

        # Left Column: Machine Specifications Metadata
        meta_frame = ctk.CTkFrame(self.details_header, fg_color="transparent")
        meta_frame.grid(row=0, column=0, padx=15, pady=10, sticky="nw")
        
        lbl_p = ctk.CTkLabel(meta_frame, text=v["plate"], font=ctk.CTkFont(size=20, weight="bold"), text_color="#0F172A")
        lbl_p.pack(anchor="w")
        lbl_m = ctk.CTkLabel(meta_frame, text=f"Model: {v['model']}", font=ctk.CTkFont(size=13), text_color="#475569")
        lbl_m.pack(anchor="w")
        lbl_d = ctk.CTkLabel(meta_frame, text=f"Driver: {v['driver']} ({v['work_id']})", font=ctk.CTkFont(size=13, weight="normal"), text_color="#1E293B")
        lbl_d.pack(anchor="w", pady=(5, 0))

        # Right Column: Policy Status Flags and Context-Aware Smart Action Hooks
        action_frame = ctk.CTkFrame(self.details_header, fg_color="transparent")
        action_frame.grid(row=0, column=1, padx=15, pady=10, sticky="ne")

        # Rule Base Mapping Logic:
        is_delayed_violation = (not v["authorized"]) and (v["status"] == "In Motion" or v["assignment_age_mins"] >= 30)
        
        if v["authorized"]:
            locate_color = "#10B981"  # Pure Green emerald
            policy_desc = "System Authorization Verified"
            text_color = "#059669"
        elif is_delayed_violation:
            locate_color = "#EF4444"  # Red alerts
            policy_desc = "CRITICAL ALERT: Unauthorized Movement!"
            text_color = "#DC2626"
        else:
            locate_color = "#F59E0B"  # Amber warning status
            policy_desc = "Authorization Pending..."
            text_color = "#D97706"

        lbl_policy = ctk.CTkLabel(action_frame, text=policy_desc, font=ctk.CTkFont(size=11, weight="bold"), text_color=text_color)
        lbl_policy.pack(anchor="e", pady=(0, 5))

        btn_locate = ctk.CTkButton(
            action_frame, text="LOCATE VEHICLE", fg_color=locate_color, hover_color=locate_color,
            text_color="#FFFFFF", font=ctk.CTkFont(size=13, weight="bold"), height=38,
            command=self.trigger_gps_satellite_ping
        )
        btn_locate.pack(anchor="e")

    def trigger_gps_satellite_ping(self):
        v = self.selected_vehicle
        print(f"[GPS ACTION] Querying live NMEA coordinates context from satellite arrays for unit: {v['plate']}")
        self.lbl_canvas_placeholder.configure(
            text=f"📡 Pinging GPS Tracker Hardware on {v['plate']}...\n\n"
                 f"Latitude: -0.2827° S  |  Longitude: 34.7519° E\n"
                 f"Status Metrics: Tracking Active. Operating under {v['status']} telemetry profiles.",
            text_color="#2563EB"
        )

    def load_historical_route_metrics(self):
        day = self.drop_day.get()
        month = self.drop_month.get()
        v = self.selected_vehicle
        
        print(f"[TELEMATICS ANALYSIS] Querying data log archives for vehicle {v['plate']} on target date: {day}-{month}-2026")
        self.lbl_canvas_placeholder.configure(
            text=f"📉 Historical Track Log Route Analysis: {day} {month} 2026\n\n"
                 f"Target Fleet Unit: {v['plate']}  |  Assigned Operator: {v['driver']}\n"
                 f"Accumulated Daily Distance Traveled: {v['route_distance_km'] if v['route_distance_km'] > 0 else '114.8'} KM\n"
                 f"Route Vector Profile: Kakamega HQ Base Network Cluster -> Vihiga County Route Loop.",
            text_color="#0F172A"
        )