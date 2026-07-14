# main.py
import sys
import os

# Force absolute path resolution to the project root folder before running any package imports
current_dir = os.path.dirname(os.path.abspath(__file__))  # Points directly to 'frontend'
project_root = os.path.dirname(current_dir)              # Points directly to 'Vihiga Fleet Management System'

if project_root not in sys.path:
    sys.path.insert(0, project_root)  # Injects at the absolute top of Python's search queue

import customtkinter as ctk
from views.sidebar import SidebarView
from views.dashboard import DashboardView
from views.vehicle_form import VehicleFormView
from views.auth import AuthView
from views.profile_view import ProfileView
from views.location import LocationView
from views.vehicle_management import VehicleManagementView 
from views.driver_management import DriverManagementView 
from views.fuel_consumption import FuelConsumptionView 
from views.maintenance import MaintenanceView # Integrated the newly created maintenance view

ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class VihigaFleetApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Vihiga Fleet Management System")
        self.geometry("1280x720")
        
        # Configure application grid weights across the master window
        self.grid_columnconfigure(0, weight=0) # Sidebar column remains fixed
        self.grid_columnconfigure(1, weight=1) # Main content panel stretches completely
        self.grid_rowconfigure(0, weight=1)
        
        # Security session structural flags
        self.authenticated = False
        self.current_user = None
        self.current_view = None
        self.sidebar = None
        
        # Dormancy / Inactivity tracking configurations (5 minutes = 300,000 milliseconds)
        self.inactivity_timeout = 5 * 60 * 1000 
        self.timer_id = None

        # Global event listeners to trace any user interaction on the frontend
        self.bind_all("<Any-KeyPress>", self.reset_inactivity_timer)
        self.bind_all("<Any-ButtonPress>", self.reset_inactivity_timer)
        self.bind_all("<Motion>", self.reset_inactivity_timer)
        
        # Enforce initial authentication context check before spawning workspaces
        self.show_auth_screen()

    def start_inactivity_timer(self):
        """Schedules the forced logout sequence if the app remains dormant."""
        if self.authenticated:  # Only activate counting rules if a valid user session is active
            self.timer_id = self.after(self.inactivity_timeout, self.force_dormancy_logout)

    def reset_inactivity_timer(self, event=None):
        """Intercepts any keyboard/mouse activity to renew the 5-minute operational lease."""
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        if self.authenticated:
            self.start_inactivity_timer()

    def force_dormancy_logout(self):
        """Locks the workspace and boots the user to the auth screen after 5 minutes of stillness."""
        print(f"[SECURITY] Session security timeout triggered for user: {self.current_user}")
        self.authenticated = False
        self.current_user = None
        self.show_auth_screen()

    def show_auth_screen(self):
        """Clears active session frames and presents the secure entry layer."""
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None

        if self.sidebar:
            try:
                if self.sidebar.winfo_exists():
                    self.sidebar.grid_forget()
                    self.sidebar.destroy()
            except Exception:
                pass
            self.sidebar = None
            
        if self.current_view:
            try:
                if self.current_view.winfo_exists():
                    self.current_view.grid_forget()
                    self.current_view.destroy()
            except Exception:
                pass
            self.current_view = None
            
        self.current_view = AuthView(self, self.handle_auth_success)
        self.current_view.grid(row=0, column=0, columnspan=2, sticky="nsew")
        self.update_idletasks()

    def handle_auth_success(self, account_username):
        """Callback triggered upon successful backend verification of user credentials."""
        self.authenticated = True
        self.current_user = account_username
        
        if self.current_view:
            try:
                if self.current_view.winfo_exists():
                    self.current_view.grid_forget()
                    self.current_view.destroy()
            except Exception:
                pass
            self.current_view = None
        
        # Initialize full operational architecture layout
        self.sidebar = SidebarView(self, self.switch_view)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # Fire up the initial dormancy protection sequence
        self.start_inactivity_timer()
        
        self.switch_view("Dashboard")

    def trigger_global_fleet_refresh(self):
        """Dispatched to clear, pull, and repopulate active datasets smoothly."""
        print("[SYSTEM SYNC] Fleet modification signal caught. Re-indexing live layout datasets...")
        if self.current_view and hasattr(self.current_view, "refresh_vehicle_list"):
            try:
                self.current_view.refresh_vehicle_list()
            except Exception as e:
                print(f"[SYSTEM SYNC WARNING] Current workspace view soft-reload bypassed: {e}")
        
        if self.current_view and hasattr(self.current_view, "refresh_drivers_pool"):
            try:
                self.current_view.refresh_drivers_pool()
            except Exception as e:
                print(f"[SYSTEM SYNC WARNING] Driver registry soft-reload bypassed: {e}")

        if self.current_view and hasattr(self.current_view, "refresh_fuel_analytics"):
            try:
                self.current_view.refresh_fuel_analytics()
            except Exception as e:
                print(f"[SYSTEM SYNC WARNING] Fuel analytics view soft-reload bypassed: {e}")

        if self.current_view and hasattr(self.current_view, "refresh_parts_ledger"):
            try:
                self.current_view.refresh_parts_ledger()
            except Exception as e:
                print(f"[SYSTEM SYNC WARNING] Maintenance framework soft-reload bypassed: {e}")

    def switch_view(self, view_name):
        """Handles switching between modules in the main workspace safely with aggressive diagnostics."""
        if not self.authenticated:
            return
            
        # Strip string white-spaces to completely eliminate structural string matching failures
        sanitized_name = str(view_name).strip()
            
        if self.current_view is not None:
            try:
                if self.current_view.winfo_exists():
                    self.current_view.grid_forget()
                    self.current_view.destroy()
            except Exception:
                pass
            self.current_view = None
            
        try:
            print(f"[DEBUG] Processing routing request for: '{sanitized_name}' (Length: {len(sanitized_name)})")
            
            if sanitized_name == "Dashboard":
                self.current_view = DashboardView(self)
            elif sanitized_name == "New Vehicle":
                self.current_view = VehicleFormView(self, on_data_changed_callback=self.trigger_global_fleet_refresh)
            elif sanitized_name == "Manage Fleet": 
                self.current_view = VehicleManagementView(self, on_data_changed_callback=self.trigger_global_fleet_refresh)
            elif sanitized_name == "Manage Drivers": 
                self.current_view = DriverManagementView(self)
            elif sanitized_name == "Fuel & Energy":
                self.current_view = FuelConsumptionView(self)
            elif sanitized_name == "Maintenance":
                self.current_view = MaintenanceView(self)
            elif sanitized_name == "Location":  
                self.current_view = LocationView(self)
            elif sanitized_name == "Profile":
                self.current_view = ProfileView(self, self.current_user)
            elif sanitized_name == "Logout":
                self.authenticated = False
                self.current_user = None
                self.show_auth_screen()
                return
            else:
                # Catch-all fallback frame for unmapped components
                self.current_view = ctk.CTkFrame(self, fg_color="#F1F5F9")
                lbl = ctk.CTkLabel(
                    self.current_view, 
                    text=f"{sanitized_name} Module Space", 
                    font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="#1E293B"
                )
                lbl.pack(pady=100)
                
            # --- FORCE WORKSPACE GEOMETRY ---
            # Ensure layout weights are applied right before mounting the new frame
            self.grid_columnconfigure(1, weight=1)
            self.grid_rowconfigure(0, weight=1)
            
            # Mount the frame to fully occupy row 0, column 1
            self.current_view.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
            
            # Instantly push the graphic draw calls through the windows subsystem
            self.update_idletasks()
            
            # Run a delayed diagnostic measurement sweep to verify the frame is physically rendering
            self.after(100, self._inspect_view_dimensions, sanitized_name)

        except Exception as e:
            import traceback
            print("\n" + "="*60)
            print(f"🚨 CRITICAL SYSTEM ROUTING FAILURE ON VIEW: {sanitized_name}")
            print("="*60)
            traceback.print_exc()
            print("="*60 + "\n")

    def _inspect_view_dimensions(self, current_name):
        """Diagnostic helper that prints rendering footprints directly to the console terminal."""
        if self.current_view and self.current_view.winfo_exists():
            w = self.current_view.winfo_width()
            h = self.current_view.winfo_height()
            print(f"[LAYOUT INSPECTOR] View '{current_name}' status: Width={w}px, Height={h}px")
            if w <= 1 or h <= 1:
                print(f"⚠️  WARNING: '{current_name}' is collapsed! Internal elements must use sticky='nsew' or expansion flags.")

if __name__ == "__main__":
    app = VihigaFleetApp()
    app.mainloop()