# frontend/services/api.py
import requests

BASE_URL = "http://127.0.0.1:8000/api/v1"

class APIService:
    @staticmethod
    def request_otp(email: str, password: str, is_login: bool, work_id: str = None, full_name: str = None):
        """
        Triggers the backend to generate a secure 6-digit OTP and send it 
        to the user's real email via SMTP after verifying credentials/policies.
        """
        endpoint = f"{BASE_URL}/auth/request-otp"
        payload = {
            "email": email,
            "password": password,  # Resolves the 422 validation fault
            "is_login": is_login,
            "work_id": work_id,
            "full_name": full_name
        }
        try:
            response = requests.post(endpoint, json=payload, timeout=10)
            if response.status_code == 200:
                return True, response.json().get("detail", "")
            return False, response.json().get("detail", "Request failed.")
        except requests.exceptions.RequestException as e:
            return False, f"Backend connection failed: {str(e)}"

    @staticmethod
    def verify_otp(email: str, otp_code: str):
        """
        Submits the entered OTP code to the backend database validation layer.
        Returns a secure JWT Access Token if successful.
        """
        endpoint = f"{BASE_URL}/auth/verify-otp"
        payload = {"email": email, "otp_code": otp_code}
        try:
            response = requests.post(endpoint, json=payload, timeout=10)
            if response.status_code == 200:
                return True, response.json().get("access_token")
            return False, response.json().get("detail", "Invalid verification token.")
        except requests.exceptions.RequestException as e:
            return False, f"Server synchronization error: {str(e)}"