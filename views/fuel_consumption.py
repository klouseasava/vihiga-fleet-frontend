# views/fuel_consumption.py
import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import requests

class FuelConsumptionView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="#F8FAFC")
        self.backend_url = "http://127.0.0.1:8000/api/v1/telematics/fleet/fuel-summary"
        
        # Configure Grid Layout Matrix
        self.grid_columnconfigure(0, weight=2) # Left: Dashboard & History Calendar
        self.grid_columnconfigure(1, weight=1) # Right: Monthly Breakdown & AI Forecast
        self.grid_rowconfigure(0, weight=1)

        # Left Column Layout Wrapper
        self.left_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        
        # Right Column Layout Wrapper
        self.right_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")

        self.setup_live_metrics_cards()
        self.setup_historical_calendar_widget()
        self.setup_forecasting_pane()
        
        # Initial data poll from ready-made tracking stream cache
        self.refresh_fuel_analytics()

    def setup_live_metrics_cards(self):
        """Displays total volumetric assets and economic variables collected from trackers."""
        metrics_frame = ctk.CTkFrame(self.left_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        metrics_frame.pack(fill="x", pady=(0, 20))
        
        lbl_section = ctk.CTkLabel(metrics_frame, text="⚡ REAL-TIME FLEET ENERGY METRICS", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_section.pack(anchor="w", padx=20, pady=(15, 10))

        # Inner matrix for data cards
        card_inner = ctk.CTkFrame(metrics_frame, fg_color="transparent")
        card_inner.pack(fill="x", padx=20, pady=(0, 20))
        card_inner.grid_columnconfigure((0, 1), weight=1)

        # Card 1: Volumetric Fluid Measure Indicator
        c1 = ctk.CTkFrame(card_inner, fg_color="#EFF6FF", corner_radius=8)
        c1.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        ctk.CTkLabel(c1, text="Total Litres Consumed (MTD)", font=ctk.CTkFont(size=12), text_color="#1E40AF").pack(pady=(10, 2))
        self.lbl_total_litres = ctk.CTkLabel(c1, text="0.00 L", font=ctk.CTkFont(size=22, weight="bold"), text_color="#1D4ED8")
        self.lbl_total_litres.pack(pady=(0, 10))

        # Card 2: Financial Burn Indicator 
        c2 = ctk.CTkFrame(card_inner, fg_color="#FEE2E2", corner_radius=8)
        c2.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        ctk.CTkLabel(c2, text="Total Fuel Cost (MTD)", font=ctk.CTkFont(size=12), text_color="#991B1B").pack(pady=(10, 2))
        self.lbl_total_cost = ctk.CTkLabel(c2, text="KSh 0.00", font=ctk.CTkFont(size=22, weight="bold"), text_color="#B91C1C")
        self.lbl_total_cost.pack(pady=(0, 10))

    def setup_historical_calendar_widget(self):
        """Calendar filter node mapping date parameters cleanly to tracking records."""
        cal_frame = ctk.CTkFrame(self.left_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        cal_frame.pack(fill="both", expand=True)

        lbl_section = ctk.CTkLabel(cal_frame, text="📅 DAILY CONSUMPTION LOGS BY DATE", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_section.pack(anchor="w", padx=20, pady=(15, 10))

        # Date input elements
        filter_row = ctk.CTkFrame(cal_frame, fg_color="transparent")
        filter_row.pack(fill="x", padx=20, pady=5)
        
        self.ent_date = ctk.CTkEntry(filter_row, placeholder_text="YYYY-MM-DD (e.g., 2026-07-11)", width=220, height=35)
        self.ent_date.pack(side="left", padx=(0, 10))
        # Default entry value populated automatically to matching target runtime environment
        self.ent_date.insert(0, "2026-07-11") 

        btn_search = ctk.CTkButton(filter_row, text="Inspect Date", fg_color="#0F172A", hover_color="#1E293B", height=35, command=self.fetch_daily_log_slice)
        btn_search.pack(side="left")

        # Dynamic details box below data filter row
        self.txt_daily_report = ctk.CTkTextbox(cal_frame, fg_color="#F8FAFC", border_width=1, border_color="#CBD5E1", corner_radius=8, font=ctk.CTkFont(family="Courier", size=12))
        self.txt_daily_report.pack(fill="both", expand=True, padx=20, pady=15)
        self.txt_daily_report.insert("1.0", "Enter target date context parameters above to isolate tracking records...")

    def setup_forecasting_pane(self):
        """Predictive workspace to analyze data trends and project upcoming financial demands."""
        forecast_frame = ctk.CTkFrame(self.right_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        forecast_frame.pack(fill="both", expand=True)

        lbl_section = ctk.CTkLabel(forecast_frame, text="📊 FORECAST & VEHICLE SUMMARY", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_section.pack(anchor="w", padx=20, pady=(15, 15))

        # Prediction Highlight Box
        box_prediction = ctk.CTkFrame(forecast_frame, fg_color="#F0FDF4", border_width=1, border_color="#DCFCE7", corner_radius=8)
        box_prediction.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(box_prediction, text="Projected Next-Month Fleet Budget Requirement:", font=ctk.CTkFont(size=12), text_color="#166534").pack(pady=(10, 2))
        self.lbl_forecast_cost = ctk.CTkLabel(box_prediction, text="KSh 0.00", font=ctk.CTkFont(size=20, weight="bold"), text_color="#15803D")
        self.lbl_forecast_cost.pack(pady=(0, 10))

        # Vehicles Data Table Component Space
        ctk.CTkLabel(forecast_frame, text="Per-Vehicle Burn Rates:", font=ctk.CTkFont(size=13, weight="bold"), text_color="#334155").pack(anchor="w", padx=20, pady=(5, 2))
        
        self.txt_vehicle_list = ctk.CTkTextbox(forecast_frame, fg_color="#FAFAFA", border_width=1, border_color="#E4E4E7", font=ctk.CTkFont(size=12))
        self.txt_vehicle_list.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        btn_refresh = ctk.CTkButton(forecast_frame, text="🔄 Synchronize Logs", fg_color="#2563EB", hover_color="#1D4ED8", height=40, command=self.refresh_fuel_analytics)
        btn_refresh.pack(fill="x", padx=20, pady=(0, 20))

    def refresh_fuel_analytics(self):
        """Fetches accumulated hardware metrics from the backend router database layer."""
        try:
            r = requests.get(self.backend_url)
            if r.status_code == 200:
                data = r.json()
                summary = data.get("summary", {})
                forecast = data.get("forecast", {})
                vehicles = data.get("vehicles", [])

                # Map Summary Matrix Cards
                self.lbl_total_litres.configure(text=f"{summary.get('total_fleet_litres', 0.0):,.2f} L")
                self.lbl_total_cost.configure(text=f"KSh {summary.get('total_fleet_cost', 0.0):,.2f}")
                self.lbl_forecast_cost.configure(text=f"KSh {forecast.get('estimated_next_month_budget_ksh', 0.0):,.2f}")

                # Populate Fleet Specific Lists
                self.txt_vehicle_list.delete("1.0", "end")
                for v in vehicles:
                    row = f"🚗 {v['plate_number']} ({v['model']})\n" \
                          f"   Consumed: {v['monthly_total_litres']:.1f}L | Cost: KSh {v['monthly_total_cost']:,.2f}\n" \
                          f"   Daily Burn Avg: {v['daily_average_litres']:.2f}L/day\n" \
                          f"{'-'*40}\n"
                    self.txt_vehicle_list.insert("end", row)
            else:
                print("[UI WARNING] Server returned invalid validation status response code.")
        except Exception as e:
            print(f"[UI SYNC EXCEPTION] Failed connecting to backend processing matrix channel: {e}")

    def fetch_daily_log_slice(self):
        """Queries daily log slices to reconstruct exact historical timeline events."""
        target_date = self.ent_date.get().strip()
        if not target_date:
            messagebox.showerror("Validation Error", "Target evaluation date parameters cannot be empty.")
            return
            
        try:
            # Direct date parsing query node logic 
            url = f"http://127.0.0.1:8000/api/v1/telematics/fleet/daily-log?target_date={target_date}"
            r = requests.get(url)
            self.txt_daily_report.delete("1.0", "end")
            
            if r.status_code == 200:
                logs = r.json()
                if not logs:
                    self.txt_daily_report.insert("1.0", f"No device tracking streams matching the target date date parameters: [{target_date}]")
                    return
                
                header = f"{'PLATE':<12}{'DIST(km)':<12}{'LITRES':<10}{'COST(KSh)':<12}{'AVG SPEED'}\n" + ("="*60) + "\n"
                self.txt_daily_report.insert("end", header)
                
                for item in logs:
                    line = f"{item['plate_number']:<12}{item['distance']:<12.2f}{item['litres']:<10.2f}{item['cost']:<12.2f}{item['speed']:.1f} km/h\n"
                    self.txt_daily_report.insert("end", line)
            else:
                self.txt_daily_report.insert("1.0", f"Error pulling historical analysis packet matrix: {r.text}")
        except Exception as e:
            messagebox.showerror("Network Sync Failure", f"Failed connecting to server interface port: {e}")