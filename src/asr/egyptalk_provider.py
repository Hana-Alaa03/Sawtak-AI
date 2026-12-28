import os
import requests

from pathlib import Path
from dotenv import load_dotenv

from src.asr.asr_provider import ASRProvider


load_dotenv()


class EgypTalkProvider(ASRProvider):

    def __init__(self):

        self.api_url = os.getenv("SAWTAK_ASR_URL")
        self.api_key = os.getenv("SAWTAK_API_KEY")

        if not self.api_url:
            raise ValueError("ASR API URL is missing.")

        if not self.api_key:
            raise ValueError("ASR API Key is missing.")

        self.api_url = self.api_url.rstrip("/") + "/transcribe"

    def transcribe(self, audio_path: str) -> dict:

        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError("Audio file not found.")

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }

        with audio_path.open("rb") as audio_file:

            files = {
                "file": (
                    audio_path.name,
                    audio_file,
                    "application/octet-stream"
                )
            }

            try:
                response = requests.post(
                    self.api_url,
                    headers=headers,
                    files=files,
                    timeout=(30, 300)
                )

                response.raise_for_status()

                result = response.json()

                if not result.get("success"):
                    raise RuntimeError("Transcription failed.")

                return result

            except requests.Timeout as error:
                raise RuntimeError("ASR request timed out.") from error

            except requests.ConnectionError as error:
                raise RuntimeError("Cannot connect to Kaggle ASR server.") from error

            except requests.HTTPError as error:
                raise RuntimeError(
                    f"ASR API error: HTTP {response.status_code}"
                ) from error

            except requests.RequestException as error:
                raise RuntimeError("ASR request failed.") from error