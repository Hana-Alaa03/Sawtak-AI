import os
import requests
from pathlib import Path
import json

# Kaggle ngrok URL
URL = "https://stey-devyn-controvertibly.ngrok-free.dev/transcribe"

# Same API Key used in Kaggle
API_KEY = os.getenv("SAWTAK_API_KEY")

# Audio file on your computer
AUDIO_PATH = r"E:\Sawtak_AI\test2.ogg"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

# Send audio file
with open(AUDIO_PATH, "rb") as audio_file:

    files = {
        "file": (
            Path(AUDIO_PATH).name,
            audio_file,
            "application/octet-stream"
        )
    }

    print("Sending audio to Kaggle...")

    response = requests.post(
        URL,
        headers=headers,
        files=files,
        timeout=(30, 300)
    )

# Check response
response.raise_for_status()

result = response.json()

print("\n===== ASR RESULT =====\n")

print("Transcript:")
print(result["transcript"])

print("\nModel:", result["model"])
print("Decoder:", result["decoder"])

print("Audio Duration:", result["duration_seconds"], "seconds")
print("Transcription Time:", result["transcription_time"], "seconds")

# Save result
output_path = Path(AUDIO_PATH).with_suffix(".txt")

output_path.write_text(
    result["transcript"],
    encoding="utf-8"
)

print("\nSaved to:", output_path)