import os
import requests
import google.auth
from google.auth.transport.requests import Request

os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'application_default_credentials.json'

print("Loading credentials...")
credentials, project = google.auth.default()
credentials.refresh(Request())

headers = {
    "Authorization": f"Bearer {credentials.token}",
    "Content-Type": "application/json"
}

url = f"https://aiplatform.googleapis.com/v1/projects/{project}/locations"
print("Querying supported Vertex AI locations...")
try:
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        data = response.json()
        locations = data.get("locations", [])
        print("\n--- Supported Locations ---")
        for loc in locations:
            print(f"  Location ID: {loc.get('locationId')}")
            print(f"  Display Name: {loc.get('displayName')}")
    else:
        print(f"Failed with status {response.status_code}: {response.text}")
except Exception as e:
    print("Error querying locations:", e)
