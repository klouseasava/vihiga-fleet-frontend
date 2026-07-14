# frontend/views/dashboard.py
import customtkinter as ctk

class DashboardView(ctk.CTkScrollableFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        
        # Dashboard Main Header
        self.header = ctk.CTkLabel(
            self, 
            text="My Dashboard", 
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#1E293B"
        )
        self.header.pack(anchor="w", pady=(0, 20))
        
        # --- SECTION 1: METRIC SUMMARY CARDS ---
        self.metrics_grid = ctk.CTkFrame(self, fg_color="transparent")
        self.metrics_grid.pack(fill="x", pady=(0, 20))
        self.metrics_grid.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        # Precise definitions for card data layout based on your UI images
        cards_data = [
            ("Service Reminders", "22 Overdue", "#EF4444"),
            ("Open Issues", "33 Critical", "#F59E0B"),
            ("Vehicle Assignments", "4 Active", "#10B981"),
            ("Vehicle Status", "183 Functional", "#3B82F6")
        ]
        
        for idx, (title, status, color) in enumerate(cards_data):
            card = ctk.CTkFrame(
                self.metrics_grid, 
                fg_color="#FFFFFF", 
                border_width=1, 
                border_color="#E2E8F0", 
                corner_radius=8
            )
            card.grid(row=0, column=idx, padx=10, pady=5, sticky="ew")
            
            lbl_title = ctk.CTkLabel(
                card, 
                text=title, 
                font=ctk.CTkFont(size=13, weight="bold"), 
                text_color="#64748B"
            )
            lbl_title.pack(anchor="w", padx=15, pady=(15, 5))
            
            lbl_stat = ctk.CTkLabel(
                card, 
                text=status, 
                font=ctk.CTkFont(size=20, weight="bold"), 
                text_color=color
            )
            lbl_stat.pack(anchor="w", padx=15, pady=(0, 15))

        # --- SECTION 2: REPAIR TRENDS PLACEHOLDER BLOCK ---
        self.trends_card = ctk.CTkFrame(
            self, 
            fg_color="#FFFFFF", 
            border_width=1, 
            border_color="#E2E8F0", 
            corner_radius=8
        )
        self.trends_card.pack(fill="x", pady=10)
        
        trends_title = ctk.CTkLabel(
            self.trends_card, 
            text="Repair Priority Class Trends", 
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#334155"
        )
        trends_title.pack(anchor="w", padx=20, pady=(15, 10))
        
        # Technical placeholder where data visualization integrates smoothly
        trends_mock = ctk.CTkLabel(
            self.trends_card, 
            text="[ Interactive Trend Graph Component Layer — Dec '23 to May '24 ]", 
            font=ctk.CTkFont(size=14, slant="italic"),
            text_color="#94A3B8"
        )
        trends_mock.pack(fill="x", padx=20, pady=(20, 40))