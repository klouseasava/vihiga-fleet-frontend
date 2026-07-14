import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import re

class VehicleManagementView(ctk.CTkFrame):
    def __init__(self, parent, on_data_changed_callback=None):
        super().__init__(parent, fg_color="#F8FAFC")
        self.on_data_changed = on_data_changed_callback
        self.backend_url = "http://127.0.0.1:8000/api/v1/telematics/vehicles"

        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure((0, 1, 2), weight=0)

        self.setup_manual_form()
        self.setup_bulk_upload_pane()
        self.setup_assignment_pane() # New section
        
        self.vehicles = []
        self.refresh_vehicle_list()

    def refresh_vehicle_list(self):
        """Fetches latest vehicle list from backend."""
        try:
            base_url = self.backend_url.replace("/add", "")
            response = requests.get(base_url)
            if response.status_code == 200:
                self.vehicles = response.json()
            else:
                print(f"[DEBUG] Failed to fetch vehicles. Status: {response.status_code}")
        except Exception as e:
            print(f"[DEBUG] Error connecting to backend: {e}")

    def setup_manual_form(self):
        form_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        form_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        form_frame.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(form_frame, text="ADD SINGLE VEHICLE ASSET", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_title.pack(anchor="w", padx=20, pady=(20, 15))

        self.ent_plate = ctk.CTkEntry(form_frame, placeholder_text="Plate Number (e.g., KDM 420X)", height=40)
        self.ent_plate.pack(fill="x", padx=20, pady=10)

        self.ent_model = ctk.CTkEntry(form_frame, placeholder_text="Vehicle Model (e.g., Toyota Hiace)", height=40)
        self.ent_model.pack(fill="x", padx=20, pady=10)

        self.ent_engine = ctk.CTkEntry(form_frame, placeholder_text="Engine Capacity Size in CC (e.g., 2500)", height=40)
        self.ent_engine.pack(fill="x", padx=20, pady=10)

        btn_save = ctk.CTkButton(
            form_frame, text="Save Vehicle Asset", fg_color="#2563EB", hover_color="#1D4ED8",
            height=42, font=ctk.CTkFont(weight="bold"), command=self.submit_single_asset
        )
        btn_save.pack(fill="x", padx=20, pady=20)

    def setup_bulk_upload_pane(self):
        bulk_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        bulk_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        bulk_frame.grid_columnconfigure(0, weight=1)

        lbl_title = ctk.CTkLabel(bulk_frame, text="BATCH EXCEL / CSV IMPORT", font=ctk.CTkFont(size=14, weight="bold"), text_color="#0F172A")
        lbl_title.pack(anchor="w", padx=20, pady=(20, 15))

        lbl_desc = ctk.CTkLabel(
            bulk_frame, 
            text="Upload data sheet files (.csv, .xlsx) directly.\nEnsure headings include exactly:\n"
                 "• plate_number\n• model\n• engine_size_cc",
            font=ctk.CTkFont(size=13), text_color="#475569", justify="left"
        )
        lbl_desc.pack(anchor="w", padx=20, pady=10)

        btn_browse = ctk.CTkButton(
            bulk_frame, text="📂 Choose Spreadsheet File...", fg_color="#0F172A", hover_color="#1E293B",
            height=45, font=ctk.CTkFont(weight="bold"), command=self.trigger_file_upload
        )
        btn_browse.pack(fill="x", padx=20, pady=30)

    def setup_assignment_pane(self):
        """New section to assign drivers to vehicles."""
        assign_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12)
        assign_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="nsew")
        
        ctk.CTkLabel(assign_frame, text="SECURE DRIVER ASSIGNMENT", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=20, pady=15)
        
        self.ent_assign_plate = ctk.CTkEntry(assign_frame, placeholder_text="Plate Number")
        self.ent_assign_plate.pack(side="left", padx=20, pady=10, fill="x", expand=True)
        
        self.ent_assign_driver = ctk.CTkEntry(assign_frame, placeholder_text="Driver Employee ID")
        self.ent_assign_driver.pack(side="left", padx=20, pady=10, fill="x", expand=True)
        
        ctk.CTkButton(
            assign_frame, text="Authorize Assignment", fg_color="#059669", 
            command=self.assign_driver_to_vehicle
        ).pack(side="left", padx=20, pady=10)

    def assign_driver_to_vehicle(self):
        plate = self.ent_assign_plate.get().strip()
        emp_id = self.ent_assign_driver.get().strip()
        
        try:
            # Matches the endpoint defined in your updated telematics.py
            url = "http://127.0.0.1:8000/api/v1/telematics/vehicles/assign"
            params = {"plate_number": plate, "employee_id": emp_id}
            r = requests.post(url, params=params)
            
            if r.status_code == 200:
                messagebox.showinfo("Success", r.json().get("detail"))
            else:
                messagebox.showerror("Assignment Denied", r.json().get("detail", "Error"))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to connect: {e}")

    def submit_single_asset(self):
        plate = self.ent_plate.get().strip()
        model = self.ent_model.get().strip()
        engine_str = self.ent_engine.get().strip()
        clean_engine_str = re.sub(r'\D', '', engine_str)

        if not plate or not model or not clean_engine_str:
            messagebox.showerror("Error", "All configuration inputs must be declared.")
            return

        try:
            payload = {"plate_number": plate, "model": model, "engine_size_cc": int(clean_engine_str)}
            r = requests.post(f"{self.backend_url}/add", json=payload)
            if r.status_code == 200:
                messagebox.showinfo("Success", f"Asset {plate} added!")
                self.clear_fields()
                self.refresh_vehicle_list()
            else:
                messagebox.showerror("Error", r.json().get("detail", "Request failed."))
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def trigger_file_upload(self):
        file_path = filedialog.askopenfilename(filetypes=[("Files", "*.xlsx *.xls *.csv")])
        if not file_path: return
        try:
            with open(file_path, "rb") as f:
                r = requests.post(f"{self.backend_url}/bulk-upload", files={"file": f})
                if r.status_code == 200:
                    messagebox.showinfo("Success", r.json().get("detail"))
                    self.refresh_vehicle_list()
                else:
                    messagebox.showerror("Error", r.json().get("detail"))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_fields(self):
        self.ent_plate.delete(0, 'end')
        self.ent_model.delete(0, 'end')
        self.ent_engine.delete(0, 'end')