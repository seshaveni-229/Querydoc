# test_hf.py (REST version)
import os
import json
from dotenv import load_dotenv
import requests

load_dotenv()  # optional; will allow .env token usage

HF_TOKEN = os.getenv("HUGGINGFACE_API_TOKEN")
if not HF_TOKEN:
    raise SystemExit("HUGGINGFACE_API_TOKEN not set in environment")

prompt = "The cat sat on the mat. Question: What is the cat doing?"

# Try a list of candidate models so we don't fail on a 404 for a missing model
candidate_models = [
    "bert-base-uncased",  # Most basic BERT model
    "roberta-base",  # Basic RoBERTa model
    "t5-small",  # Small T5 model
    "distilroberta-base",  # Distilled RoBERTa
    "distilbert-base-uncased",  # Distilled BERT
    "prajjwal1/bert-tiny"  # Tiny BERT model
]

payload = {"inputs": prompt, "parameters": {"max_new_tokens": 60}}

data = None
used_model = None
for model in candidate_models:
    url = f"https://api-inference.huggingface.co/models/{model}"
    headers = {"Authorization": f"Bearer {HF_TOKEN}", "Content-Type": "application/json"}
    try:
        resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=60)
        resp.raise_for_status()
        data = resp.json()
        used_model = model
        break
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code if e.response is not None else None
        error_detail = e.response.text if e.response is not None else "No response details"
        print(f"Model {model} returned HTTP {status}; Error: {error_detail}")
        print("Trying next model...")
        continue
    except Exception as e:
        print(f"Request failed for model {model}: {str(e)}")
        continue

if not data:
    raise SystemExit("All candidate models failed; see messages above")

print(f"Used model: {used_model}")
print("Raw response:", data)
if isinstance(data, dict) and "error" in data:
    print("Error from API:", data["error"])
elif isinstance(data, list) and data and isinstance(data[0], dict):
    print("Result:", data[0].get("generated_text") or data[0].get("text") or str(data[0]))
else:
    print("Result (string):", str(data))