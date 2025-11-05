import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("HUGGINGFACE_API_TOKEN")
headers = {"Authorization": f"Bearer {token}"}

# Test the API connection
response = requests.get("https://api-inference.huggingface.co/status", headers=headers)
print(f"Status Code: {response.status_code}")
print(f"Response: {response.text}")