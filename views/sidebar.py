# frontend/views/sidebar.py
import customtkinter as ctk

class SidebarView(ctk.CTkFrame):
    def __init__(self, parent, switch_view_callback):
        # Use deep dark slate matching modern fleet dashboards strictly
        super().__init__(parent, width=260, fg_color="#1E293B", corner_radius=0)
        
        # Standardized to match the exact navigation controller name used in main.py
        self.switch_view = switch_view_callback
        
        # App Branding Header Component
        self.title_label = ctk.CTkLabel(
            self, 
            text="VIHIGA FLEET", 
            text_color="#F8FAFC", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.title_label.pack(pady=(20, 30), padx=20, anchor="w")
        
        # Comprehensive Sidebar Menu Specifications
        # Crucial: The second value in each tuple matches the routing cases in main.py exactly.
        menu_items = [
            ("📊 Dashboard", "Dashboard"),
            ("👤 User Profile Center", "Profile"),
            ("📍 Vehicle Tracking", "Location"),
            ("🚚 Manage Fleet Assets", "Manage Fleet"),
            ("🪪 Manage Workforce Drivers", "Manage Drivers"), 
            ("➕ New Vehicle Form", "New Vehicle"),
            ("⚙️ Equipment Logs", "Equipment"),
            ("📝 Inspections", "Inspections"),
            ("⚠️ Open Issues", "Issues"),
            ("🔧 Service & Maintenance", "Maintenance"),  # ✨ Corrected: Points directly to "Maintenance"
            ("⛽ Fuel & Energy Tracking", "Fuel & Energy"), # ✨ Fixed: Matches "Fuel & Energy" in main.py
            ("📈 Reports Center", "Reports"),
            ("🔒 Secure System Logout", "Logout")
        ]
        
        # Iterative element builder ensuring structural layout safety boundaries
        for display_name, internal_name in menu_items:
            # Highlight logout option distinctively
            is_logout = (internal_name == "Logout")
            text_color_hex = "#F87171" if is_logout else "#CBD5E1"
            hover_color_hex = "#451A1A" if is_logout else "#334155"
            
            btn = ctk.CTkButton(
                self,
                text=display_name,
                fg_color="transparent",
                text_color=text_color_hex,
                hover_color=hover_color_hex,
                anchor="w",
                height=40,
                font=ctk.CTkFont(size=14, weight="bold" if is_logout else "normal"),
                # Using a default argument inside lambda handles the loop scoping behavior cleanly
                command=lambda target_view=internal_name: self.switch_view(target_view)
            )
            btn.pack(fill="x", padx=10, pady=4)