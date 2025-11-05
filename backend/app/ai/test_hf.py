# test_hf.py (REST version)
import os
import json
from dotenv import load_dotenv
import requests

load_dotenv()  # optional; will allow .env token usage

HF_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
if not HF_TOKEN:
    raise SystemExit("HUGGINGFACE_API_TOKEN not set in environment")

# First validate the token
print(f"Token being used: {HF_TOKEN[:4]}...{HF_TOKEN[-4:]}")  # Show first/last 4 chars only

# Check hub API access
print("\nChecking Hub API access...")
hub_url = "https://huggingface.co/api/models"
headers = {"Authorization": f"Bearer {HF_TOKEN}"}
hub_resp = requests.get(hub_url, headers=headers)
print(f"Hub API Status: {hub_resp.status_code}")
if hub_resp.status_code == 200:
    print("Hub API access successful!")
else:
    print(f"Hub API Response: {hub_resp.text}")

# Try inference API with smallest possible model
print("\nTrying Inference API...")
model = "distilbert-base-uncased"  # One of the most basic models
api_url = f"https://api-inference.huggingface.co/models/{model}"
payload = {"inputs": "Hello, this is a test."}
model_resp = requests.post(api_url, headers=headers, json=payload)
print(f"Inference API Status: {model_resp.status_code}")
print(f"Response: {model_resp.text}")

url = f"https://api-inference.huggingface.co/models/{model}"
headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
payload = {"inputs": prompt, "parameters": {"max_new_tokens": 60}}

resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=60)
resp.raise_for_status()
data = resp.json()

print("Raw response:", data)
# normalize common output shapes
if isinstance(data, dict) and "error" in data:
    print("Error from API:", data["error"])
elif isinstance(data, list) and data and isinstance(data[0], dict):
    # most text-generation responses are a list of dicts with 'generated_text' or 'text'
    print("Result:", data[0].get("generated_text") or data[0].get("text") or str(data[0]))
else:
    print("Result (string):", str(data))