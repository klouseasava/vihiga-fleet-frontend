import requests

def get_vehicles():
    try:
        response = requests.get("http://127.0.0.1:8000/api/v1/telematics/vehicles")
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching vehicles: {e}")
    return []