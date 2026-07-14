import customtkinter as ctk
import re
from services.api import APIService

class AuthView(ctk.CTkFrame):
    def __init__(self, parent, on_auth_success_callback):
        super().__init__(parent, fg_color="#F8FAFC")
        self.on_auth_success = on_auth_success_callback
        
        # State tracking flags
        self.is_login_mode = True
        self.awaiting_otp = False
        self.cached_username = "User"
        self.cached_email = ""  # Persistent text storage to bypass widget teardowns
        
        # Centralized UI Container Card
        self.card = ctk.CTkFrame(self, fg_color="#FFFFFF", border_width=1, border_color="#E2E8F0", corner_radius=12, width=420, height=560)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        self.card.grid_propagate(False)
        self.card.grid_columnconfigure(0, weight=1)
        
        self.render_interface()

    def render_interface(self):
        # Clean Fix: Safely unregister and clear child elements without throwing bad window path errors
        for widget in self.card.winfo_children():
            try:
                if widget.winfo_exists():
                    widget.grid_forget()
                    widget.pack_forget()
                    widget.place_forget()
                    widget.destroy()
            except Exception:
                pass  # Avoid halting core app execution thread if components have been torn down asynchronously
            
        # Error / Feedback Message Row
        self.lbl_error = ctk.CTkLabel(self.card, text="", text_color="#EF4444", font=ctk.CTkFont(size=12, weight="bold"))
        # Fixed: Removed border_width=0 from the layout manager settings
        self.lbl_error.grid(row=0, column=0, pady=(20, 0), padx=40, sticky="w")

        # --- STATE A: OTP VERIFICATION VIEW ---
        if self.awaiting_otp:
            self.render_otp_view()
            return

        # --- STATE B: LOGIN / SIGNUP VIEW ---
        title_text = "Welcome Back" if self.is_login_mode else "Create Account"
        subtitle_text = "Sign in to your Vihiga Fleet account" if self.is_login_mode else "Register your enterprise identity"
        
        lbl_title = ctk.CTkLabel(self.card, text=title_text, font=ctk.CTkFont(size=24, weight="bold"), text_color="#1E293B")
        lbl_title.grid(row=1, column=0, pady=(10, 5), padx=40, sticky="w")
        
        lbl_sub = ctk.CTkLabel(self.card, text=subtitle_text, font=ctk.CTkFont(size=13), text_color="#64748B")
        lbl_sub.grid(row=2, column=0, pady=(0, 20), padx=40, sticky="w")
        
        current_row = 3
        
        # Sign-Up Specific Fields
        if not self.is_login_mode:
            self.ent_name = self.create_input_field("Full Name", current_row)
            current_row += 1
            self.ent_work_id = self.create_input_field("Work ID (e.g., VFM-XXXX)", current_row)
            current_row += 1
            
        self.ent_email = self.create_input_field("Email Address", current_row)
        current_row += 1
        
        self.ent_password = self.create_input_field("Password", current_row, show="*")
        current_row += 1
        
        # Action Buttons
        btn_action_text = "Send Login OTP" if self.is_login_mode else "Register & Send OTP"
        self.btn_action = ctk.CTkButton(
            self.card, text=btn_action_text, height=40, fg_color="#2563EB", hover_color="#1D4ED8",
            font=ctk.CTkFont(weight="bold"), command=self.validate_and_submit
        )
        self.btn_action.grid(row=current_row, column=0, pady=(20, 10), padx=40, sticky="ew")
        current_row += 1
        
        toggle_text = "Don't have an account? Sign Up" if self.is_login_mode else "Already registered? Sign In"
        self.btn_toggle = ctk.CTkButton(
            self.card, text=toggle_text, fg_color="transparent", text_color="#2563EB", hover=False,
            font=ctk.CTkFont(size=12), command=self.toggle_mode
        )
        self.btn_toggle.grid(row=current_row, column=0, pady=(5, 20), padx=40, sticky="ew")

    def render_otp_view(self):
        lbl_title = ctk.CTkLabel(self.card, text="Verify Your Email", font=ctk.CTkFont(size=24, weight="bold"), text_color="#1E293B")
        lbl_title.grid(row=1, column=0, pady=(40, 5), padx=40, sticky="w")
        
        lbl_sub = ctk.CTkLabel(self.card, text="We sent a secure One-Time Password (OTP) to your email address. Enter it below to secure your session context.", justify="left", wraplength=340, font=ctk.CTkFont(size=13), text_color="#64748B")
        lbl_sub.grid(row=2, column=0, pady=(0, 25), padx=40, sticky="w")
        
        self.ent_otp = ctk.CTkEntry(self.card, height=45, placeholder_text="Enter 6-Digit OTP Token", font=ctk.CTkFont(size=16, weight="bold"), justify="center", fg_color="#F8FAFC", border_color="#CBD5E1")
        self.ent_otp.grid(row=3, column=0, pady=15, padx=40, sticky="ew")
        
        self.btn_verify = ctk.CTkButton(
            self.card, text="Verify Token & Access Workspace", height=40, fg_color="#10B981", hover_color="#059669",
            font=ctk.CTkFont(weight="bold"), command=self.verify_otp_token
        )
        self.btn_verify.grid(row=4, column=0, pady=(15, 10), padx=40, sticky="ew")
        
        self.btn_cancel_otp = ctk.CTkButton(
            self.card, text="Back to Authentication Screen", fg_color="transparent", text_color="#64748B", hover=False,
            command=self.cancel_otp_flow
        )
        self.btn_cancel_otp.grid(row=5, column=0, pady=5, padx=40, sticky="ew")

    def create_input_field(self, placeholder, row_index, show=None):
        entry = ctk.CTkEntry(self.card, height=38, placeholder_text=placeholder, show=show, fg_color="#F8FAFC", border_color="#CBD5E1")
        entry.grid(row=row_index, column=0, pady=6, padx=40, sticky="ew")
        return entry

    def toggle_mode(self):
        self.is_login_mode = not self.is_login_mode
        self.awaiting_otp = False
        self.render_interface()

    def cancel_otp_flow(self):
        self.awaiting_otp = False
        self.render_interface()

    def show_error(self, message):
        if hasattr(self, 'lbl_error') and self.lbl_error.winfo_exists():
            self.lbl_error.configure(text=message)

    def validate_and_submit(self):
        self.show_error("")
        
        email = self.ent_email.get().strip()
        password = self.ent_password.get()
        
        if not email or not password:
            self.show_error("Error: All fields are strictly required.")
            return

        # Cache credentials safely to state context before widget teardowns occur
        self.cached_email = email
        self.cached_username = email.split('@')[0].capitalize()

        # Fall back to empty string instead of Python None to prevent sending JSON nulls
        full_name = "" if self.is_login_mode else self.ent_name.get().strip()
        work_id = "" if self.is_login_mode else self.ent_work_id.get().strip()

        if not self.is_login_mode:
            if not full_name or not work_id:
                self.show_error("Error: Full Name and Work ID are required.")
                return

            # Password safety rules validation layers
            if password.lower() in email.lower() or email.lower() in password.lower():
                self.show_error("Security Error: Password cannot match or contain Email.")
                return
                
            if password.lower() in full_name.lower() or full_name.lower() in password.lower():
                self.show_error("Security Error: Password cannot contain your identity Name.")
                return

            # CamelCase structure check (At least one uppercase and one lowercase)
            if not any(char.isupper() for char in password) or not any(char.islower() for char in password):
                self.show_error("Policy Error: Password must use CamelCase character structure.")
                return

            # Special character requirement confirmation
            special_chars = re.compile(r'[@_!#$%^&*()<>?/\|}{~:]')
            if not special_chars.search(password):
                self.show_error("Policy Error: Password requires at least one Special Key.")
                return

        # Trigger actual backend network execution layer with password included
        success, message = APIService.request_otp(
            email=email,
            password=password,
            is_login=self.is_login_mode,
            work_id=work_id,
            full_name=full_name
        )
        
        if success:
            print(f"[AUTH] OTP successfully requested via backend client relay for: {email}")
            self.awaiting_otp = True
            self.render_interface()
        else:
            self.show_error(f"{message}")

    def verify_otp_token(self):
        token = self.ent_otp.get().strip()
        email = self.cached_email  # Pulled safely from internal cache memory
        
        if not token:
            self.show_error("Validation Error: Please type the verification OTP.")
            return
            
        # Validate submitted OTP securely through backend service database records
        success, token_or_error = APIService.verify_otp(email, token)
        
        if success:
            print(f"[AUTH] OTP Token matching verified successfully. Access granted.")
            self.on_auth_success(self.cached_username)
        else:
            self.show_error(f"Access Denied: {token_or_error}")