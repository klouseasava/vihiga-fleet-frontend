# frontend/views/vehicle_form.py
import customtkinter as ctk
from tkinter import messagebox
import requests

class VehicleFormView(ctk.CTkScrollableFrame):
    # Fixed __init__ signature to accept on_data_changed_callback from main.py
    def __init__(self, parent, on_data_changed_callback=None, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.on_data_changed = on_data_changed_callback
        self.backend_url = "http://127.0.0.1:8000/api/v1/telematics/vehicles/add"
        
        # Header Label
        self.header = ctk.CTkLabel(self, text="Add New Vehicle", font=ctk.CTkFont(size=26, weight="bold"))
        self.header.pack(anchor="w", pady=(0, 20))
        
        # Identification Card Block
        self.id_card = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=8)
        self.id_card.pack(fill="x", pady=10, padx=5)
        
        id_title = ctk.CTkLabel(self.id_card, text="Identification Details", font=ctk.CTkFont(size=16, weight="bold"), text_color="#334155")
        id_title.grid(row=0, column=0, columnspan=2, padx=20, pady=(15, 10), sticky="w")
        
        # Entry Input Grid System
        labels = ["Vehicle Name *", "VIN / Serial Number", "License Plate Number", "Model Year", "Make", "Model"]
        self.inputs = {}
        
        for idx, label_text in enumerate(labels):
            row = (idx // 2) + 1
            col = idx % 2
            
            cell = ctk.CTkFrame(self.id_card, fg_color="transparent")
            cell.grid(row=row, column=col, padx=20, pady=10, sticky="ew")
            self.id_card.grid_columnconfigure(col, weight=1)
            
            lbl = ctk.CTkLabel(cell, text=label_text, font=ctk.CTkFont(size=13, weight="bold"), text_color="#64748B")
            lbl.pack(anchor="w", pady=2)
            
            entry = ctk.CTkEntry(cell, height=35, placeholder_text=f"Enter {label_text.replace('*', '').strip()}")
            entry.pack(fill="x")
            
            self.inputs[label_text] = entry

        # Driver Safe-Guard Rule Mock Demonstration
        self.driver_rule_card = ctk.CTkFrame(self, fg_color="#EFF6FF", border_width=1, border_color="#BFDBFE", corner_radius=8)
        self.driver_rule_card.pack(fill="x", pady=15, padx=5)
        
        rule_txt = "🛡️ Business Logic Rules Active:\nDrivers are structural multi-tenant assets. System automatically prevents duplicate assignment checkouts until previous logs are closed."
        rule_lbl = ctk.CTkLabel(self.driver_rule_card, text=rule_txt, justify="left", text_color="#1E40AF", font=ctk.CTkFont(size=12, slant="italic"))
        rule_lbl.pack(padx=20, pady=15, anchor="w")

        # Action Buttons
        self.save_btn = ctk.CTkButton(self, text="Save Vehicle Asset", height=40, width=180, font=ctk.CTkFont(weight="bold"), command=self.submit_data)
        self.save_btn.pack(anchor="e", pady=20, padx=5)

    def submit_data(self):
        name = self.inputs["Vehicle Name *"].get().strip()
        plate = self.inputs["License Plate Number"].get().strip()
        model = self.inputs["Model"].get().strip()
        
        if not name or not plate:
            messagebox.showerror("Validation Error", "Vehicle Name and License Plate are required.")
            return
            
        payload = {
            "plate_number": plate,
            "model": model,
            "engine_size_cc": 1500 
        }
        
        try:
            response = requests.post(self.backend_url, json=payload)
            if response.status_code == 200:
                messagebox.showinfo("Success", f"Vehicle '{name}' has been added.")
                if self.on_data_changed:
                    self.on_data_changed()
            else:
                messagebox.showerror("Server Error", response.json().get("detail", "Failed to save."))
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))