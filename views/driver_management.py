import customtkinter as ctk
from tkinter import messagebox, filedialog
import requests
import csv
import os
import re

# Safe runtime validation for excel file layout parsing requirements
try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

# Base configuration URL matching your application routing setup
BASE_URL = "http://127.0.0.1:8000/api/v1/telematics"

class DriverManagementView(ctk.CTkFrame):
    def __init__(self, parent):
        # Matching the slate white background of the dashboard architecture
        super().__init__(parent, fg_color="#F8FAFC")
        
        # Track selected profile photo globally
        self.selected_photo_path = None
        # Cache local driver list state for swift verification lookups
        self.cached_drivers = []
        
        # Configure layout split grid: 42% scrollable control panels, 58% live tables
        self.grid_columnconfigure(0, weight=42)
        self.grid_columnconfigure(1, weight=58)
        self.grid_rowconfigure(0, weight=1)

        # ---- LEFT COLUMN: SCROLLABLE FORMS CONTROL PANEL ----
        self.left_panel = ctk.CTkScrollableFrame(self, fg_color="#FFFFFF", corner_radius=12, border_width=1, border_color="#E2E8F0")
        self.left_panel.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        
        self.setup_registration_form()
        self.setup_bulk_upload_form()
        self.setup_assignment_form()

        # ---- RIGHT COLUMN: REAL-TIME DRIVERS TABLE ----
        self.right_panel = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=12, border_width=1, border_color="#E2E8F0")
        self.right_panel.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.right_panel.grid_rowconfigure(1, weight=1)
        self.right_panel.grid_columnconfigure(0, weight=1)

        # Header for Table section
        self.table_header = ctk.CTkLabel(
            self.right_panel, 
            text="Active Drivers Workforce Pool", 
            font=("Segoe UI", 16, "bold"), 
            text_color="#1E293B"
        )
        self.table_header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Scrollable container mapping layout records cleanly
        self.drivers_table_container = ctk.CTkScrollableFrame(self.right_panel, fg_color="transparent")
        self.drivers_table_container.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        
        # Pull live structural items on system startup
        self.refresh_drivers_pool()

    def validate_kenyan_phone(self, phone: str) -> bool:
        """Validates Kenyan phone numbers (+2547..., +2541..., 07..., 01...)"""
        cleaned = phone.strip().replace(" ", "")
        pattern = r"^(?:\+254|0)?(7|1)\d{8}$"
        return bool(re.match(pattern, cleaned))

    def validate_email(self, email: str) -> bool:
        """Validates simple structural email formatting patterns"""
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        return bool(re.match(pattern, email.strip()))

    def setup_registration_form(self):
        # Section Form Label Block
        ctk.CTkLabel(
            self.left_panel, 
            text="ONBOARD NEW DRIVER", 
            font=("Segoe UI", 14, "bold"), 
            text_color="#0F172A"
        ).pack(pady=(15, 10), padx=20, anchor="w")
        
        self.ent_emp_id = ctk.CTkEntry(self.left_panel, placeholder_text="Employee ID (e.g., DRV-001)", height=35)
        self.ent_emp_id.pack(pady=4, padx=20, fill="x")
        
        self.ent_name = ctk.CTkEntry(self.left_panel, placeholder_text="Full Name", height=35)
        self.ent_name.pack(pady=4, padx=20, fill="x")

        self.ent_id_number = ctk.CTkEntry(self.left_panel, placeholder_text="National ID Number", height=35)
        self.ent_id_number.pack(pady=4, padx=20, fill="x")

        self.ent_email = ctk.CTkEntry(self.left_panel, placeholder_text="Email Address", height=35)
        self.ent_email.pack(pady=4, padx=20, fill="x")
        
        self.ent_phone = ctk.CTkEntry(self.left_panel, placeholder_text="Phone Number (e.g., 0712345678)", height=35)
        self.ent_phone.pack(pady=4, padx=20, fill="x")
        
        self.ent_license = ctk.CTkEntry(self.left_panel, placeholder_text="License Number", height=35)
        self.ent_license.pack(pady=4, padx=20, fill="x")

        # Passport Photo Picker Section Frame
        photo_frame = ctk.CTkFrame(self.left_panel, fg_color="transparent")
        photo_frame.pack(pady=6, padx=20, fill="x")

        self.btn_select_photo = ctk.CTkButton(
            photo_frame,
            text="📸 Select Passport Photo",
            fg_color="#64748B",
            hover_color="#475569",
            height=32,
            command=self.choose_passport_photo
        )
        self.btn_select_photo.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.lbl_photo_status = ctk.CTkLabel(photo_frame, text="No File Selected", font=("Segoe UI", 11), text_color="#94A3B8")
        self.lbl_photo_status.pack(side="right", padx=5)
        
        reg_btn = ctk.CTkButton(
            self.left_panel, 
            text="Register Driver Profile", 
            fg_color="#2563EB", 
            hover_color="#1D4ED8",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self.register_driver
        )
        reg_btn.pack(pady=(14, 10), padx=20, fill="x")

    def choose_passport_photo(self):
        file_path = filedialog.askopenfilename(
            title="Select Passport Size Photo", 
            filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
        )
        if file_path:
            self.selected_photo_path = file_path
            filename = os.path.basename(file_path)
            display_name = filename if len(filename) <= 15 else f"...{filename[-12:]}"
            self.lbl_photo_status.configure(text=display_name, text_color="#16A34A")

    def setup_bulk_upload_form(self):
        separator = ctk.CTkFrame(self.left_panel, height=1, fg_color="#E2E8F0")
        separator.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(
            self.left_panel, 
            text="BULK WORKFORCE EXTRACTOR", 
            font=("Segoe UI", 14, "bold"), 
            text_color="#0F172A"
        ).pack(pady=(5, 4), padx=20, anchor="w")

        ctk.CTkLabel(
            self.left_panel, 
            text="File must include column headers:\nemployee_id, full_name, id_number, email, phone_number, license_number", 
            font=("Segoe UI", 11), 
            text_color="#64748B",
            justify="left"
        ).pack(pady=(0, 10), padx=20, anchor="w")

        bulk_btn = ctk.CTkButton(
            self.left_panel, 
            text="📂 Choose File & Process Registry", 
            fg_color="#4F46E5", 
            hover_color="#4338CA",
            font=("Segoe UI", 12, "bold"),
            height=38,
            command=self.process_bulk_file_upload
        )
        bulk_btn.pack(pady=4, padx=20, fill="x")

    def setup_assignment_form(self):
        separator = ctk.CTkFrame(self.left_panel, height=1, fg_color="#E2E8F0")
        separator.pack(fill="x", padx=20, pady=12)

        ctk.CTkLabel(
            self.left_panel, 
            text="SECURE VEHICLE DEPLOYMENT", 
            font=("Segoe UI", 14, "bold"), 
            text_color="#0F172A"
        ).pack(pady=(5, 10), padx=20, anchor="w")

        self.ent_assign_plate = ctk.CTkEntry(self.left_panel, placeholder_text="Vehicle Plate Number (e.g., KAA 123A)", height=35)
        self.ent_assign_plate.pack(pady=4, padx=20, fill="x")

        self.ent_assign_emp_id = ctk.CTkEntry(self.left_panel, placeholder_text="Driver Employee ID Match", height=35)
        self.ent_assign_emp_id.pack(pady=4, padx=20, fill="x")

        assign_btn = ctk.CTkButton(
            self.left_panel, 
            text="Authorize Operational Clearance", 
            fg_color="#16A34A", 
            hover_color="#15803D",
            font=("Segoe UI", 12, "bold"),
            height=36,
            command=self.assign_vehicle
        )
        assign_btn.pack(pady=(10, 15), padx=20, fill="x")

    def process_bulk_file_upload(self):
        file_types = [("CSV Sheets", "*.csv")]
        if PANDAS_AVAILABLE:
            file_types.append(("Excel Workbooks", "*.xlsx *.xls"))

        file_path = filedialog.askopenfilename(title="Select Drivers Manifest File", filetypes=file_types)
        if not file_path:
            return

        _, ext = os.path.splitext(file_path)
        extracted_drivers = []

        try:
            if ext.lower() in [".xlsx", ".xls"] and PANDAS_AVAILABLE:
                df = pd.read_excel(file_path)
                df.columns = df.columns.str.strip().str.lower()
                extracted_drivers = df.to_dict(orient="records")
            else:
                with open(file_path, mode="r", encoding="utf-8-sig") as file_stream:
                    reader = csv.DictReader(file_stream)
                    if reader.fieldnames:
                        reader.fieldnames = [name.strip().lower() for name in reader.fieldnames]
                    for data_row in reader:
                        extracted_drivers.append(data_row)

            if not extracted_drivers:
                messagebox.showerror("Empty File Matrix", "The selected dataset matrix does not contain any record rows.")
                return

            required_schema = {"employee_id", "full_name", "id_number", "email", "phone_number", "license_number"}
            file_keys = {str(k).strip().lower() for k in extracted_drivers[0].keys()}

            if not required_schema.issubset(file_keys):
                missing_columns = required_schema - file_keys
                messagebox.showerror("Schema Error", f"Missing structural dataset tracking keys:\n{missing_columns}\n\nPlease update headers and retry.")
                return

            success_count = 0
            fail_count = 0

            for entry in extracted_drivers:
                phone_candidate = str(entry.get("phone_number", "")).strip()
                email_candidate = str(entry.get("email", "")).strip()

                if not any([entry.get("employee_id"), entry.get("full_name")]):
                    continue
                
                if not self.validate_kenyan_phone(phone_candidate) or not self.validate_email(email_candidate):
                    fail_count += 1
                    continue

                payload = {
                    "employee_id": str(entry.get("employee_id", "")).strip(),
                    "full_name": str(entry.get("full_name", "")).strip(),
                    "id_number": str(entry.get("id_number", "")).strip(),
                    "email": email_candidate,
                    "phone_number": phone_candidate,
                    "license_number": str(entry.get("license_number", "")).strip(),
                    "status": "pending"
                }

                try:
                    r = requests.post(f"{BASE_URL}/drivers/register", data=payload)
                    if r.status_code == 404:
                        r = requests.post(f"{BASE_URL}/drivers/register/", data=payload)
                    
                    if r.status_code in [200, 201]:
                        success_count += 1
                    else:
                        fail_count += 1
                except Exception:
                    fail_count += 1

            messagebox.showinfo("Import Operation Complete", f"Data sync finished:\n\n✓ Onboarded Successfully: {success_count}\n✗ Skipped/Failed: {fail_count}")
            self.refresh_drivers_pool()

        except Exception as err:
            messagebox.showerror("Extraction Interrupt", f"A fatal exception occurred:\n{str(err)}")

    def refresh_drivers_pool(self):
        for widget in self.drivers_table_container.winfo_children():
            widget.destroy()

        try:
            r = requests.get(f"{BASE_URL}/drivers")
            if r.status_code == 404:
                r = requests.get(f"{BASE_URL}/drivers/")

            if r.status_code == 200:
                self.cached_drivers = r.json()
                
                if not self.cached_drivers:
                    empty_lbl = ctk.CTkLabel(self.drivers_table_container, text="No driver profiles verified in core registry.", text_color="#64748B")
                    empty_lbl.pack(pady=30)
                    return

                for driver in self.cached_drivers:
                    self.create_driver_row_card(driver)
            else:
                error_lbl = ctk.CTkLabel(self.drivers_table_container, text=f"Failed to poll drivers pool (Status: {r.status_code}).", text_color="#DC2626")
                error_lbl.pack(pady=20)
        except Exception as e:
            conn_lbl = ctk.CTkLabel(self.drivers_table_container, text="Database offline: Backend server network unreachable.", text_color="#DC2626")
            conn_lbl.pack(pady=20)

    def create_driver_row_card(self, driver):
        """Helper method providing pure structural scope isolation for item loops"""
        card = ctk.CTkFrame(self.drivers_table_container, fg_color="#F1F5F9", corner_radius=8)
        card.pack(fill="x", padx=5, pady=6)
        
        status = str(driver.get("status", "pending")).lower()
        
        details_text = (
            f"👤 {driver['full_name']} ({driver['employee_id']})  |  ID: {driver.get('id_number', 'N/A')}\n"
            f"✉️ {driver.get('email', 'N/A')}  |  📞 {driver['phone_number']}\n"
            f"🪪 License: {driver['license_number']}"
        )
        lbl = ctk.CTkLabel(card, text=details_text, justify="left", anchor="w", font=("Segoe UI", 12), text_color="#334155")
        lbl.pack(side="left", padx=15, pady=10)
        
        actions_frame = ctk.CTkFrame(card, fg_color="transparent")
        actions_frame.pack(side="right", padx=10, pady=5)

        if status == "active":
            status_color = "#16A34A"
        elif status == "suspended":
            status_color = "#DC2626"
        elif status == "leave":
            status_color = "#D97706"
        else:
            status_color = "#2563EB"

        # Explicit callback handler safely isolated within the stack frame
        def on_status_changed(choice):
            self.update_driver_status(driver, choice)

        status_menu = ctk.CTkOptionMenu(
            actions_frame,
            values=["Active", "Suspended", "Leave", "Pending"],
            width=105,
            height=26,
            font=("Segoe UI", 11, "bold"),
            fg_color=status_color,
            button_color=status_color,
            command=on_status_changed
        )
        status_menu.set(status.capitalize())
        status_menu.pack(pady=2)

        btn_row = ctk.CTkFrame(actions_frame, fg_color="transparent")
        btn_row.pack(pady=2)

        edit_btn = ctk.CTkButton(
            btn_row, text="✏️ Edit", width=50, height=24, fg_color="#4F46E5",
            hover_color="#4338CA", font=("Segoe UI", 10), command=lambda: self.open_edit_modal(driver)
        )
        edit_btn.pack(side="left", padx=2)

        del_btn = ctk.CTkButton(
            btn_row, text="🗑️", width=30, height=24, fg_color="#EF4444",
            hover_color="#DC2626", font=("Segoe UI", 10), command=lambda: self.delete_driver(driver)
        )
        del_btn.pack(side="left", padx=2)

    def register_driver(self):
        phone = self.ent_phone.get().strip()
        email = self.ent_email.get().strip()

        payload = {
            "employee_id": self.ent_emp_id.get().strip(),
            "full_name": self.ent_name.get().strip(),
            "id_number": self.ent_id_number.get().strip(),
            "email": email,
            "phone_number": phone,
            "license_number": self.ent_license.get().strip(),
            "status": "pending"
        }
        
        if not all(payload.values()):
            messagebox.showwarning("Form Validation Error", "All input text parameters are mandatory.")
            return

        if not self.validate_kenyan_phone(phone):
            messagebox.showwarning("Validation Error", "Please provide a valid Kenyan phone number (+254... or 07.../01...).")
            return

        if not self.validate_email(email):
            messagebox.showwarning("Validation Error", "Please provide a structurally valid email address.")
            return

        if not self.selected_photo_path:
            messagebox.showwarning("Form Validation Error", "A passport size profile image attachment is required.")
            return

        try:
            with open(self.selected_photo_path, "rb") as img_file:
                files = {
                    "profile_photo": (os.path.basename(self.selected_photo_path), img_file, "image/jpeg")
                }
                # Process multipart data securely alongside binary streams
                r = requests.post(f"{BASE_URL}/drivers/register", data=payload, files=files)
                if r.status_code == 404:
                    r = requests.post(f"{BASE_URL}/drivers/register/", data=payload, files=files)

            if r.status_code in [200, 201]:
                messagebox.showinfo("Registry Verified", "Driver profile successfully deployed with image records attached!")
                self.ent_emp_id.delete(0, 'end')
                self.ent_name.delete(0, 'end')
                self.ent_id_number.delete(0, 'end')
                self.ent_email.delete(0, 'end')
                self.ent_phone.delete(0, 'end')
                self.ent_license.delete(0, 'end')
                self.selected_photo_path = None
                self.lbl_photo_status.configure(text="No File Selected", text_color="#94A3B8")
                self.refresh_drivers_pool()
            else:
                # REFACTORED: Break down and parse raw 422 JSON objects gracefully
                try:
                    error_json = r.json()
                    detail = error_json.get("detail", "")
                    if isinstance(detail, list):
                        error_msgs = []
                        for err in detail:
                            loc = " -> ".join([str(x) for x in err.get("loc", []) if x != "body"])
                            msg = err.get("msg", "Unknown error")
                            error_msgs.append(f"[{loc}]: {msg}" if loc else msg)
                        error_detail = "\n".join(error_msgs)
                    else:
                        error_detail = str(detail)
                except Exception:
                    error_detail = r.text

                messagebox.showerror("Validation Rejected", f"Server Validation Error:\n\n{error_detail}")
        except Exception as e:
            messagebox.showerror("Connection Error", f"Failed hitting backend infrastructure: {str(e)}")

    def update_driver_status(self, driver_data, target_choice):
        emp_id = driver_data.get("employee_id")
        new_status = target_choice.lower()
        try:
            r = requests.patch(f"{BASE_URL}/drivers/{emp_id}/status", json={"status": new_status})
            if r.status_code == 404:
                r = requests.patch(f"{BASE_URL}/drivers/{emp_id}/status/", json={"status": new_status})
                
            if r.status_code in [200, 204]:
                self.refresh_drivers_pool()
            else:
                messagebox.showerror("Update Fail", f"Status change declined by API backend matrix: {r.status_code}")
                self.refresh_drivers_pool()
        except Exception as ex:
            messagebox.showerror("Network error", str(ex))

    def delete_driver(self, driver_data):
        emp_id = driver_data.get("employee_id")
        name = driver_data.get("full_name")
        if messagebox.askyesno("Confirm Eviction Action", f"Are you sure you want to completely remove {name} ({emp_id}) from records?"):
            try:
                r = requests.delete(f"{BASE_URL}/drivers/{emp_id}")
                if r.status_code == 404:
                    r = requests.delete(f"{BASE_URL}/drivers/{emp_id}/")
                
                if r.status_code in [200, 204]:
                    messagebox.showinfo("Purged", "Driver record dropped from system registries.")
                    self.refresh_drivers_pool()
                else:
                    messagebox.showerror("Execution Refused", f"Backend rejected command pipeline payload: {r.status_code}")
            except Exception as e:
                messagebox.showerror("Network failure", str(e))

    def open_edit_modal(self, driver_data):
        modal = ctk.CTkToplevel(self)
        modal.title(f"Modify Identity Dataset: {driver_data.get('employee_id')}")
        modal.geometry("400x520")
        modal.configure(fg_color="#F8FAFC")
        
        modal.lift()
        modal.attributes("-topmost", True)
        modal.grab_set()  

        ctk.CTkLabel(
            modal, 
            text=f"EDIT PROFILE FOR {driver_data.get('employee_id')}", 
            font=("Segoe UI", 13, "bold"), 
            text_color="#0F172A"
        ).pack(pady=(20, 10))

        name_ent = ctk.CTkEntry(modal, width=300, height=35, placeholder_text="Full Name")
        name_ent.insert(0, str(driver_data.get("full_name") or ""))
        name_ent.pack(pady=6)

        id_ent = ctk.CTkEntry(modal, width=300, height=35, placeholder_text="National ID Number")
        id_ent.insert(0, str(driver_data.get("id_number") or ""))
        id_ent.pack(pady=6)

        email_ent = ctk.CTkEntry(modal, width=300, height=35, placeholder_text="Email Address")
        email_ent.insert(0, str(driver_data.get("email") or ""))
        email_ent.pack(pady=6)

        phone_ent = ctk.CTkEntry(modal, width=300, height=35, placeholder_text="Phone Number")
        phone_ent.insert(0, str(driver_data.get("phone_number") or ""))
        phone_ent.pack(pady=6)

        lic_ent = ctk.CTkEntry(modal, width=300, height=35, placeholder_text="License Number")
        lic_ent.insert(0, str(driver_data.get("license_number") or ""))
        lic_ent.pack(pady=6)

        def save_changes():
            p_val = phone_ent.get().strip()
            e_val = email_ent.get().strip()

            if not self.validate_kenyan_phone(p_val) or not self.validate_email(e_val):
                messagebox.showerror("Validation Fail", "Please confirm standard structures for Kenyan Phone and Email match rules.")
                return

            update_payload = {
                "full_name": name_ent.get().strip(),
                "id_number": id_ent.get().strip(),
                "email": e_val,
                "phone_number": p_val,
                "license_number": lic_ent.get().strip()
            }

            try:
                emp_id = driver_data.get("employee_id")
                r = requests.put(f"{BASE_URL}/drivers/{emp_id}", json=update_payload)
                if r.status_code == 404:
                    r = requests.put(f"{BASE_URL}/drivers/{emp_id}/", json=update_payload)

                if r.status_code in [200, 202]:
                    messagebox.showinfo("Success", "Driver telemetry matrix updated successfully.")
                    modal.destroy()
                    self.refresh_drivers_pool()
                else:
                    messagebox.showerror("Error", r.json().get("detail", "Failed editing sequence records pipeline."))
            except Exception as ex:
                messagebox.showerror("Network failure", str(ex))

        ctk.CTkButton(
            modal, 
            text="Save Updates", 
            fg_color="#16A34A", 
            hover_color="#15803D", 
            width=200, 
            height=36,
            font=("Segoe UI", 12, "bold"),
            command=save_changes
        ).pack(pady=20)

    def assign_vehicle(self):
        plate = self.ent_assign_plate.get().strip()
        emp_id = self.ent_assign_emp_id.get().strip()

        if not plate or not emp_id:
            messagebox.showwarning("Form Validation Error", "Both Registration Plate and Employee ID are required.")
            return

        matched_driver = None
        for d in self.cached_drivers:
            if d.get("employee_id") == emp_id:
                matched_driver = d
                break

        if not matched_driver:
            messagebox.showerror("Assignment Revoked", f"No driver matching Employee ID '{emp_id}' is available inside the cached memory map pool. Refresh and try again.")
            return

        current_status = str(matched_driver.get("status", "pending")).lower()
        if current_status != "pending":
            messagebox.showerror(
                "Operational Security Rule Alert", 
                f"Task Assignment Rejected! Driver status is currently structuralized as '{current_status.upper()}'.\n\n"
                f"Rule constraint requires that only status 'PENDING' personnel profiles can secure new deployment assets."
            )
            return

        try:
            params = {"plate_number": plate, "employee_id": emp_id}
            r = requests.post(f"{BASE_URL}/vehicles/assign", params=params)
            if r.status_code == 404:
                r = requests.post(f"{BASE_URL}/vehicles/assign/", params=params)
                
            if r.status_code in [200, 201]:
                messagebox.showinfo("Success", "Vehicle deployment cleared successfully.")
                self.ent_assign_plate.delete(0, 'end')
                self.ent_assign_emp_id.delete(0, 'end')
                self.refresh_drivers_pool()
            else:
                messagebox.showerror("Error", r.json().get("detail", "Failed handling assignment pipeline."))
        except Exception as e:
            messagebox.showerror("Network failure", str(e))