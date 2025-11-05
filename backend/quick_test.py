import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("HUGGINGFACE_API_TOKEN")
print(f"Token length: {len(token)}")
print(f"Token prefix/suffix: {token[:4]}...{token[-4:]}")

# Try the models API first (doesn't require Pro)
headers = {"Authorization": f"Bearer {token}"}
r = requests.get("https://huggingface.co/api/models?search=bert-base-uncased", headers=headers)
print(f"\nModels API Status: {r.status_code}")

# Try downloading model info (should work with free tier)
r = requests.get("https://huggingface.co/api/models/bert-base-uncased", headers=headers)
print(f"Model Info Status: {r.status_code}")

# Finally try inference API
url = "https://api-inference.huggingface.co/models/bert-base-uncased"
r = requests.post(url, headers=headers, json={"inputs": "Hello world"})
print(f"Inference API Status: {r.status_code}")
print(f"Response: {r.text[:200]}...")