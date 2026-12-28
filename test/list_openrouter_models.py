
import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("OPENROUTER_API_KEY is missing from .env")

response = requests.get(
    "https://openrouter.ai/api/v1/models",
    headers={"Authorization": f"Bearer {api_key}"},
    timeout=30
)

response.raise_for_status()
models = response.json()["data"]

for model in models:
    model_id = model.get("id", "")
    if "nemotron" in model_id.lower():
        print("\nModel ID:", model_id)
        print("Pricing:", model.get("pricing"))
        print("Supported:", model.get("supported_parameters"))
