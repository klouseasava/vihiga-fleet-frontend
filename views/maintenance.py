import customtkinter as ctk
from tkinter import messagebox
import requests
import threading

class MaintenanceView(ctk.CTkFrame):
    def __init__(self, parent):
        # Establish background and anchor coordinates securely
        super().__init__(parent, fg_color="#F8FAFC")
        self.backend_base_url = "http://127.0.0.1:8000/api/v1/maintenance"
        
        # Configure Grid Layout Matrix across the view canvas
        self.grid_columnconfigure(0, weight=1, uniform="columns") # Left: Statuses & Logging Controls
        self.grid_columnconfigure(1, weight=1, uniform="columns") # Right: Repair Parts Sorting Dashboard
        self.grid_rowconfigure(0, weight=1)

        # Left Column Layout Frame
        self.left_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, padx=(20, 10), pady=20, sticky="nsew")
        
        # Right Column Layout Frame
        self.right_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.right_panel.grid(row=0, column=1, padx=(10, 20), pady=20, sticky="nsew")

        # Initialize View Components
        self.setup_mileage_status_panel()
        self.setup_add_part_form()
        self.setup_parts_sorting_dashboard()
        
        # Pull initial ledger state asynchronously to keep the UI snappy
        self.refresh_parts_ledger()

    def setup_mileage_status_panel(self):
        """Displays color-coded mileage warning boxes based on operational thresholds."""
        status_frame = ctk.CTkFrame(self.left_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        status_frame.pack(fill="x", pady=(0, 20))

        lbl_title = ctk.CTkLabel(
            status_frame, 
            text="🚗 VEHICLE LIFECYCLE MILEAGE ALERTS", 
            font=ctk.CTkFont(size=14, weight="bold"), 
            text_color="#0F172A"
        )
        lbl_title.pack(anchor="w", padx=20, pady=(15, 10))

        # Horizontal layout for the standard alert rule badges
        badge_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        badge_frame.pack(fill="x", padx=20, pady=(0, 15))
        badge_frame.grid_columnconfigure((0, 1, 2), weight=1)

        b_green = ctk.CTkFrame(badge_frame, fg_color="#DCFCE7", corner_radius=6)
        b_green.grid(row=0, column=0, padx=2, sticky="nsew")
        ctk.CTkLabel(b_green, text="Active (Green)\n< 4500 km", text_color="#15803D", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=10)

        b_amber = ctk.CTkFrame(badge_frame, fg_color="#FEF3C7", corner_radius=6)
        b_amber.grid(row=0, column=1, padx=2, sticky="nsew")
        ctk.CTkLabel(b_amber, text="Soon (Amber)\n>= 4500 km", text_color="#B45309", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=10)

        b_red = ctk.CTkFrame(badge_frame, fg_color="#FEE2E2", corner_radius=6)
        b_red.grid(row=0, column=2, padx=2, sticky="nsew")
        ctk.CTkLabel(b_red, text="Lockout (Red)\n>= 5000 km", text_color="#B91C1C", font=ctk.CTkFont(size=11, weight="bold")).pack(pady=10)

    def setup_add_part_form(self):
        """Onboarding form allowing admins or operators to flag worn mechanical parts."""
        form_frame = ctk.CTkFrame(self.left_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        form_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(form_frame, text="🔧 REPORT FAULTY SPARE PART", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=20, pady=(15, 15))

        ctk.CTkLabel(form_frame, text="Vehicle Plate Number:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#475569").pack(anchor="w", padx=20)
        self.ent_plate = ctk.CTkEntry(form_frame, placeholder_text="e.g., KDM 420X", height=35)
        self.ent_plate.pack(fill="x", padx=20, pady=(2, 12))

        ctk.CTkLabel(form_frame, text="Part / Component Name:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#475569").pack(anchor="w", padx=20)
        self.ent_part_name = ctk.CTkEntry(form_frame, placeholder_text="e.g., Front Brake Pads, Timing Belt", height=35)
        self.ent_part_name.pack(fill="x", padx=20, pady=(2, 12))

        ctk.CTkLabel(form_frame, text="Urgency Level Threshold:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#475569").pack(anchor="w", padx=20)
        self.cmb_urgency = ctk.CTkComboBox(form_frame, values=["Normal", "Urgent", "Critical"], height=35)
        self.cmb_urgency.pack(fill="x", padx=20, pady=(2, 20))
        self.cmb_urgency.set("Normal")

        self.btn_submit = ctk.CTkButton(
            form_frame, 
            text="Log Part & Request AI Quote", 
            fg_color="#0F172A", 
            hover_color="#1E293B", 
            height=40, 
            command=self.submit_part_defect
        )
        self.btn_submit.pack(fill="x", padx=20, pady=(0, 20))

    def setup_parts_sorting_dashboard(self):
        """Main dashboard pane hosting sorting operations and AI pricing queues."""
        dashboard_frame = ctk.CTkFrame(self.right_panel, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        dashboard_frame.pack(fill="both", expand=True)

        ctk.CTkLabel(dashboard_frame, text="📋 FLEET REPAIR INTEGRATION LEDGER", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A").pack(anchor="w", padx=20, pady=(15, 10))

        # Multi-Axis Sorting Row Options
        sort_row = ctk.CTkFrame(dashboard_frame, fg_color="transparent")
        sort_row.pack(fill="x", padx=20, pady=(0, 10))
        
        ctk.CTkLabel(sort_row, text="Order By Priority Axis:", font=ctk.CTkFont(size=11, weight="bold"), text_color="#64748B").pack(side="left", padx=(0, 5))
        
        self.cmb_sort_axis = ctk.CTkComboBox(
            sort_row, 
            values=["Agency Priority", "Cost: High to Low", "Cost: Low to High", "Vehicle Model"], 
            width=180, 
            height=30,
            command=lambda e: self.refresh_parts_ledger()
        )
        self.cmb_sort_axis.set("Agency Priority")
        self.cmb_sort_axis.pack(side="left")

        # Main List Render Container
        self.txt_parts_ledger = ctk.CTkTextbox(dashboard_frame, fg_color="#F8FAFC", border_width=1, border_color="#CBD5E1", font=ctk.CTkFont(size=12))
        self.txt_parts_ledger.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        self.btn_sync = ctk.CTkButton(
            dashboard_frame, 
            text="🔄 Sync Maintenance Stack", 
            fg_color="#2563EB", 
            hover_color="#1D4ED8", 
            height=40, 
            command=self.refresh_parts_ledger
        )
        self.btn_sync.pack(fill="x", padx=20, pady=(0, 20))

    def refresh_parts_ledger(self):
        """Dispatches an asynchronous thread to poll live ledger state safely."""
        self.txt_parts_ledger.delete("1.0", "end")
        self.txt_parts_ledger.insert("1.0", "⏳ Synching databases and fetching records from API endpoints...")
        
        # Fire background thread to run the HTTP GET request
        thread = threading.Thread(target=self._async_fetch_ledger, daemon=True)
        thread.start()

    def _async_fetch_ledger(self):
        """Internal worker thread logic for retrieving backend parts metadata safely."""
        mapping = {
            "Agency Priority": "agency_priority",
            "Cost: High to Low": "cost_desc",
            "Cost: Low to High": "cost_asc",
            "Vehicle Model": "model_asc"
        }
        selected_filter = mapping.get(self.cmb_sort_axis.get(), "agency_priority")
        
        try:
            url = f"{self.backend_base_url}/admin/parts-ledger?sort_by={selected_filter}"
            # Added a 6-second timeout to prevent permanent thread freezes
            r = requests.get(url, timeout=6.0)
            
            # Schedule UI updates back on Tkinter's main execution loop thread
            if r.status_code == 200:
                parts_data = r.json()
                self.after(0, lambda: self._update_ledger_ui(parts_data))
            else:
                self.after(0, lambda: self._show_ledger_error(f"HTTP Server Exception Status: {r.status_code}"))
        except requests.exceptions.Timeout:
            self.after(0, lambda: self._show_ledger_error("⏳ Network request timed out. Check if backend port 8000 is open."))
        except Exception as e:
            self.after(0, lambda: self._show_ledger_error(f"❌ Connection Dropped. Ensure Python/FastAPI backend is running.\n({e})"))

    def _update_ledger_ui(self, parts_data):
        """Safely updates Tkinter components inside the main mainloop."""
        self.txt_parts_ledger.delete("1.0", "end")
        
        if not parts_data:
            self.txt_parts_ledger.insert("1.0", "No parts replacement actions registered in the network currently.")
            return

        for p in parts_data:
            agency_name = p.get('agency', 'General Fleet')
            agency_tag = f"🚨 [{agency_name.upper()}]" if agency_name in ["Ambulance", "Governor Escort"] else f"🔹 [{agency_name}]"
            
            block = f"{agency_tag} Vehicle: {p.get('plate_number', 'N/A')} ({p.get('model', 'Unknown Model')})\n" \
                    f"   ⚠️ Defect Reported: {p.get('part_name', 'N/A')} | Urgency: {p.get('urgency', 'Normal')}\n" \
                    f"   💰 Real-time Estimate: {p.get('ai_quote', 'Processing...')}\n" \
                    f"   ℹ️ Market Spares Data: {p.get('notes', 'No description cataloged.')}\n" \
                    f"{'-'*55}\n"
            self.txt_parts_ledger.insert("end", block)

    def _show_ledger_error(self, message):
        """Safely pushes exceptions into the text log UI container."""
        self.txt_parts_ledger.delete("1.0", "end")
        self.txt_parts_ledger.insert("1.0", message)

    def submit_part_defect(self):
        """Gathers data inputs and submits data points asynchronously to prevent GUI freezes."""
        plate = self.ent_plate.get().strip()
        part_name = self.ent_part_name.get().strip()
        urgency = self.cmb_urgency.get()

        if not plate or not part_name:
            messagebox.showerror("Validation Drop", "Plate and Spares Description input text blocks cannot be blank.")
            return

        # Disable UI submit button during POST flight path
        self.btn_submit.configure(state="disabled", text="Submitting Action...")
        
        payload = {
            "plate_number": plate,
            "part_name": part_name,
            "urgency_level": urgency
        }

        thread = threading.Thread(target=self._async_post_defect, args=(payload,), daemon=True)
        thread.start()

    def _async_post_defect(self, payload):
        """Asynchronous worker to dispatch the network request payload to backend services."""
        try:
            url = f"{self.backend_base_url}/report-defect"
            r = requests.post(url, json=payload, timeout=8.0)
            
            if r.status_code == 200:
                self.after(0, self._on_submit_success)
            else:
                detail = r.json().get('detail', 'Unknown error context')
                self.after(0, lambda: self._on_submit_failure(f"Backend rejected submission: {detail}"))
        except requests.exceptions.Timeout:
            self.after(0, lambda: self._on_submit_failure("Post operation timed out. Is the VFM API operational?"))
        except Exception as e:
            self.after(0, lambda: self._on_submit_failure(f"Error establishing network channel: {e}"))

    def _on_submit_success(self):
        """Fires on standard UI thread thread completion tasks."""
        self.btn_submit.configure(state="normal", text="Log Part & Request AI Quote")
        messagebox.showinfo("Success", "Part recorded successfully! The AI engine is matching real-time market quotes across local suppliers.")
        self.ent_plate.delete(0, "end")
        self.ent_part_name.delete(0, "end")
        self.refresh_parts_ledger()

    def _on_submit_failure(self, error_message):
        """Re-enables and routes exceptions onto GUI mainloop elements."""
        self.btn_submit.configure(state="normal", text="Log Part & Request AI Quote")
        messagebox.showerror("Network Drop", error_message)