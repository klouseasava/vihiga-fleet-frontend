import customtkinter as ctk
from tkinter import filedialog
import os

class VehicleListView(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        
        # Configure layout rows (0: Header, 1: Subheader tabs, 2: Toolbar, 3: Table Header, 4: Scrollable Grid)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)
        
        # 1. Main Title Header
        self.title_label = ctk.CTkLabel(self, text="Vehicles", font=("Arial", 24, "bold"))
        self.title_label.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")
        
        # 2. Sub-navigation Tabs (All, Assigned, Unassigned, Archived)
        self.create_sub_tabs()
        
        # 3. Action Toolbar Section
        self.create_toolbar()
        
        # 4. Table Columns Header Row
        self.create_table_headers()
        
        # 5. Scrollable Container for Vehicle Rows
        self.scroll_container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_container.grid(row=4, column=0, padx=20, pady=(0, 10), sticky="nsew")
        self.scroll_container.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=1)
        
        # Local Mock Data Store (Synchronized directly with UI rendering loop)
        self.vehicles_cache = [
            {"name": "AB103", "year": "2011", "make": "New Holland", "model": "L230", "vin": "JAF0L230CBM432602", "status": "Out of Service", "type": "Bobcat", "meter": "1,850 hr", "plate": "—"},
            {"name": "AB104", "year": "2019", "make": "Caterpillar", "model": "259D", "vin": "CAT0259DAFTL21272", "status": "Active", "type": "Bobcat", "meter": "1,850 hr", "plate": "—"},
            {"name": "AB105CON", "year": "2019", "make": "Caterpillar", "model": "259D", "vin": "CAT0259D9FTL0YMSS", "status": "Out of Service", "type": "Bobcat", "meter": "1,850 hr", "plate": "—"},
            {"name": "AB106CON", "year": "2015", "make": "Caterpillar", "model": "259D", "vin": "CAT0259D1FTL0RBEF", "status": "Active", "type": "Bobcat", "meter": "1,850 hr", "plate": "—"},
            {"name": "AB107CON", "year": "2023", "make": "Caterpillar", "model": "259D", "vin": "CAT0259D6FTL0P63T", "status": "Active", "type": "Bobcat", "meter": "1,850 hr", "plate": "—"},
            {"name": "AC101", "year": "2018", "make": "Toyota", "model": "Sienna", "vin": "5TDDZ3DCXJS208138", "status": "Active", "type": "Car", "meter": "91,447 mi", "plate": "6TRJ256"},
            {"name": "AC105CON", "year": "2022", "make": "Toyota", "model": "Sienna", "vin": "5TDDZ3DC0JS20BL3L", "status": "Active", "type": "Car", "meter": "86,999 mi", "plate": "—"}
        ]
        
        self.render_table_rows()

    def create_sub_tabs(self):
        tab_frame = ctk.CTkFrame(self, fg_color="transparent")
        tab_frame.grid(row=1, column=0, padx=20, pady=(5, 10), sticky="w")
        
        tabs = ["All", "Assigned", "Unassigned", "Archived"]
        for idx, tab_text in enumerate(tabs):
            is_active = (tab_text == "All")
            btn = ctk.CTkButton(
                tab_frame, 
                text=tab_text, 
                width=80,
                height=26,
                fg_color="#1f6aa5" if is_active else "transparent",
                text_color="#ffffff" if is_active else "#555555",
                hover_color="#144871" if is_active else "#e0e0e0",
                font=("Arial", 12, "bold" if is_active else "normal")
            )
            btn.pack(side="left", padx=(0, 10))

    def create_toolbar(self):
        toolbar_frame = ctk.CTkFrame(self, fg_color="transparent")
        toolbar_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        
        # Search Box Input
        self.search_input = ctk.CTkEntry(toolbar_frame, placeholder_text="🔍 Search name, VIN, model...", width=260)
        self.search_input.pack(side="left", padx=(0, 12))
        
        # Functional Filters Matching Specification Layout
        self.filter_type = ctk.CTkOptionMenu(toolbar_frame, values=["Vehicle Type", "Bobcat", "Car", "Truck"], width=130, fg_color="#ffffff", text_color="#000000", button_color="#dfdfdf", button_hover_color="#cccccc")
        self.filter_type.pack(side="left", padx=5)
        
        self.filter_group = ctk.CTkOptionMenu(toolbar_frame, values=["Vehicle Group", "Atlanta", "Nashville", "Florida"], width=130, fg_color="#ffffff", text_color="#000000", button_color="#dfdfdf", button_hover_color="#cccccc")
        self.filter_group.pack(side="left", padx=5)
        
        self.filter_status = ctk.CTkOptionMenu(toolbar_frame, values=["Vehicle Status", "Active", "Out of Service", "In Shop"], width=130, fg_color="#ffffff", text_color="#000000", button_color="#dfdfdf", button_hover_color="#cccccc")
        self.filter_status.pack(side="left", padx=5)
        
        # Action Buttons Right Layout Alignment
        self.add_btn = ctk.CTkButton(toolbar_frame, text="+ Add Vehicle", fg_color="#1f6aa5", hover_color="#144871", font=("Arial", 13, "bold"), command=self.open_add_vehicle_wizard)
        self.add_btn.pack(side="right", padx=(10, 0))

    def create_table_headers(self):
        headers_frame = ctk.CTkFrame(self, fg_color="#eaeaea", height=38, corner_radius=4)
        headers_frame.grid(row=3, column=0, padx=20, pady=(10, 4), sticky="ew")
        headers_frame.grid_propagate(False)
        headers_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=1)
        
        headers = ["Name", "Year / Make", "Model", "VIN", "Status", "Type", "Current Meter", "License Plate"]
        for idx, text in enumerate(headers):
            lbl = ctk.CTkLabel(headers_frame, text=text, font=("Arial", 12, "bold"), text_color="#444444", anchor="w")
            lbl.grid(row=0, column=idx, padx=12, pady=6, sticky="ew")

    def render_table_rows(self):
        # Flush existing child row frames prior to triggering view re-draw cycles
        for widget in self.scroll_container.winfo_children():
            widget.destroy()
            
        for row_idx, data in enumerate(self.vehicles_cache):
            # Dynamic Alternating Textures to Enhance Interface Scannability
            bg = "#ffffff" if row_idx % 2 == 0 else "#f7f9fa"
            row_frame = ctk.CTkFrame(self.scroll_container, fg_color=bg, corner_radius=0, height=42)
            row_frame.grid(row=row_idx, column=0, columnspan=8, sticky="ew", pady=1)
            row_frame.grid_propagate(False)
            row_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=1)
            
            # Map dynamic cell text values
            name_text = data["name"]
            make_year_text = f"{data['year']}  {data['make']}"
            model_text = data["model"]
            vin_text = data["vin"]
            status_text = data["status"]
            type_text = data["type"]
            meter_text = data["meter"]
            plate_text = data["plate"]
            
            # Formulate Interactive UI Column Component Labels
            ctk.CTkLabel(row_frame, text=name_text, font=("Arial", 12, "bold"), text_color="#1f6aa5", anchor="w").grid(row=0, column=0, padx=12, sticky="ew")
            ctk.CTkLabel(row_frame, text=make_year_text, font=("Arial", 12), text_color="#222222", anchor="w").grid(row=0, column=1, padx=12, sticky="ew")
            ctk.CTkLabel(row_frame, text=model_text, font=("Arial", 12), text_color="#222222", anchor="w").grid(row=0, column=2, padx=12, sticky="ew")
            ctk.CTkLabel(row_frame, text=vin_text, font=("Consolas", 11), text_color="#555555", anchor="w").grid(row=0, column=3, padx=12, sticky="ew")
            
            # Component Badge Renderer for Operational Status Tags
            status_fg = "#ffdddd" if status_text == "Out of Service" else ("#ddffdd" if status_text == "Active" else "#fff0d0")
            status_txt_color = "#d9534f" if status_text == "Out of Service" else ("#2b7a2b" if status_text == "Active" else "#b57c00")
            
            lbl_status = ctk.CTkLabel(row_frame, text=f"  ● {status_text}  ", font=("Arial", 11, "bold"), text_color=status_txt_color, fg_color=status_fg, corner_radius=10, height=22, anchor="w")
            lbl_status.grid(row=0, column=4, padx=12, sticky="w")
            
            ctk.CTkLabel(row_frame, text=type_text, font=("Arial", 12), text_color="#444444", anchor="w").grid(row=0, column=5, padx=12, sticky="ew")
            ctk.CTkLabel(row_frame, text=meter_text, font=("Arial", 12), text_color="#222222", anchor="w").grid(row=0, column=6, padx=12, sticky="ew")
            ctk.CTkLabel(row_frame, text=plate_text, font=("Arial", 12), text_color="#222222", anchor="w").grid(row=0, column=7, padx=12, sticky="ew")

    def open_add_vehicle_wizard(self):
        # Build contextual overlay blocking background mouse events
        AddVehicleModal(self)


class AddVehicleModal(ctk.CTkToplevel):
    def __init__(self, parent_view):
        super().__init__(parent_view)
        self.parent_view = parent_view
        self.title("Add New Vehicles Wizard")
        self.geometry("650x550")
        self.resizable(False, False)
        
        self.lift()
        self.grab_set() # Focus lock injection pattern
        
        self.staged_attachments = []
        self.staged_batch_queue = []

        self.grid_columnconfigure(0, weight=1)
        
        # Heading Section
        self.heading = ctk.CTkLabel(self, text="New Fleet Record Context Engine", font=("Arial", 18, "bold"))
        self.heading.grid(row=0, column=0, padx=25, pady=(20, 5), sticky="w")
        
        self.subheading = ctk.CTkLabel(self, text="Fill out fields to add vehicles sequentially into a batch file.", font=("Arial", 12), text_color="#666666")
        self.subheading.grid(row=1, column=0, padx=25, pady=(0, 15), sticky="w")
        
        # Form Container
        form_frame = ctk.CTkFrame(self, fg_color="#f8f9fa", border_width=1, border_color="#e0e0e0")
        form_frame.grid(row=2, column=0, padx=25, pady=5, sticky="ew")
        form_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Form Entries Row 1
        self.name_ent = ctk.CTkEntry(form_frame, placeholder_text="Vehicle Name/ID (e.g. AB108CON)", height=32)
        self.name_ent.grid(row=0, column=0, padx=12, pady=12, sticky="ew")
        
        self.vin_ent = ctk.CTkEntry(form_frame, placeholder_text="Full 17-Char Serial VIN", height=32)
        self.vin_ent.grid(row=0, column=1, padx=12, pady=12, sticky="ew")
        
        # Form Entries Row 2
        self.make_ent = ctk.CTkEntry(form_frame, placeholder_text="Make (e.g. Caterpillar)", height=32)
        self.make_ent.grid(row=1, column=0, padx=12, pady=12, sticky="ew")
        
        self.model_ent = ctk.CTkEntry(form_frame, placeholder_text="Model (e.g. 259D)", height=32)
        self.model_ent.grid(row=1, column=1, padx=12, pady=12, sticky="ew")
        
        # Form Entries Row 3
        self.year_ent = ctk.CTkEntry(form_frame, placeholder_text="Manufacture Year (e.g. 2023)", height=32)
        self.year_ent.grid(row=2, column=0, padx=12, pady=12, sticky="ew")
        
        self.type_opt = ctk.CTkOptionMenu(form_frame, values=["Bobcat", "Car", "Truck", "Trailer"], height=32)
        self.type_opt.set("Select Vehicle Type")
        self.type_opt.grid(row=2, column=1, padx=12, pady=12, sticky="ew")
        
        # Form Entries Row 4
        self.meter_ent = ctk.CTkEntry(form_frame, placeholder_text="Current Meter (e.g. 1,850 hr)", height=32)
        self.meter_ent.grid(row=3, column=0, padx=12, pady=12, sticky="ew")
        
        self.plate_ent = ctk.CTkEntry(form_frame, placeholder_text="License Plate (Optional)", height=32)
        self.plate_ent.grid(row=3, column=1, padx=12, pady=12, sticky="ew")

        # Media Attachment Component Block
        self.upload_btn = ctk.CTkButton(self, text="📁 Attach Vehicle Image, Invoice, or Registration PDF Documents", 
                                         fg_color="#2c3e50", hover_color="#1a252f", height=36, command=self.handle_file_uploads)
        self.upload_btn.grid(row=3, column=0, padx=25, pady=(15, 2), sticky="ew")
        
        self.file_status_lbl = ctk.CTkLabel(self, text="No media payloads uploaded.", font=("Arial", 11, "italic"), text_color="#777777")
        self.file_status_lbl.grid(row=4, column=0, padx=25, pady=(0, 10), sticky="w")
        
        # Batch Display Information Queue Label
        self.queue_lbl = ctk.CTkLabel(self, text="Staged Vehicles Batch List (0 Items Queue)", font=("Arial", 12, "bold"), text_color="#1f6aa5")
        self.queue_lbl.grid(row=5, column=0, padx=25, pady=5, sticky="w")
        
        # Footer Action Strip
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.grid(row=6, column=0, padx=25, pady=(15, 20), sticky="ew")
        
        self.stage_btn = ctk.CTkButton(actions_frame, text="+ Queue Current Vehicle", fg_color="#27ae60", hover_color="#219653", height=36, font=("Arial", 12, "bold"), command=self.stage_vehicle_to_batch)
        self.stage_btn.pack(side="left", padx=(0, 10))
        
        self.submit_btn = ctk.CTkButton(actions_frame, text="🚀 Save Batch to Production", fg_color="#1f6aa5", hover_color="#144871", height=36, font=("Arial", 12, "bold"), command=self.commit_batch_to_system)
        self.submit_btn.pack(side="right")

    def handle_file_uploads(self):
        files = filedialog.askopenfilenames(
            title="Upload Fleet Asset Documents",
            filetypes=[("Asset Records (*.pdf, *.png, *.jpg)", "*.pdf *.png *.jpg *.jpeg")]
        )
        if files:
            self.staged_attachments.extend(list(files))
            filenames = [os.path.basename(path) for path in self.staged_attachments]
            self.file_status_lbl.configure(text=f"Loaded attachments: {', '.join(filenames)}", text_color="#27ae60")

    def stage_vehicle_to_batch(self):
        # Validate critical identifying elements before queuing 
        if not self.name_ent.get() or not self.vin_ent.get():
            self.file_status_lbl.configure(text="⚠️ Error: Name and VIN fields are mandatory!", text_color="#d9534f")
            return
            
        vehicle_payload = {
            "name": self.name_ent.get(),
            "year": self.year_ent.get() if self.year_ent.get() else "2026",
            "make": self.make_ent.get() if self.make_ent.get() else "Unknown",
            "model": self.model_ent.get() if self.model_ent.get() else "Unknown",
            "vin": self.vin_ent.get().upper(),
            "status": "Active",
            "type": self.type_opt.get() if self.type_opt.get() != "Select Vehicle Type" else "Car",
            "meter": self.meter_ent.get() if self.meter_ent.get() else "0 mi",
            "plate": self.plate_ent.get() if self.plate_ent.get() else "—",
            "attachments": list(self.staged_attachments)
        }
        
        self.staged_batch_queue.append(vehicle_payload)
        self.queue_lbl.configure(text=f"Staged Vehicles Batch List ({len(self.staged_batch_queue)} Items Queue)")
        
        # Clear specific field components cleanly for instant sub-sequential re-entry
        self.name_ent.delete(0, 'end')
        self.vin_ent.delete(0, 'end')
        self.make_ent.delete(0, 'end')
        self.model_ent.delete(0, 'end')
        self.year_ent.delete(0, 'end')
        self.meter_ent.delete(0, 'end')
        self.plate_ent.delete(0, 'end')
        self.type_opt.set("Select Vehicle Type")
        self.staged_attachments.clear()
        self.file_status_lbl.configure(text="Vehicle successfully queued to batch list.", text_color="#27ae60")

    def commit_batch_to_system(self):
        # Auto-stage current record row if form fields are typed but button skipped
        if self.name_ent.get() and self.vin_ent.get():
            self.stage_vehicle_to_batch()
            
        if not self.staged_batch_queue:
            self.destroy()
            return
            
        # Push batch stack updates down directly into our parent views list instance cache array
        for target_vehicle in self.staged_batch_queue:
            self.parent_view.vehicles_cache.insert(0, target_vehicle)
            
        # Call redraw sequence
        self.parent_view.render_table_rows()
        print(f"Propagating local batch items pipeline onto GUI views: {self.staged_batch_queue}")
        self.destroy()