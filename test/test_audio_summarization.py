
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from google.genai import types, errors

from src.summarization.gemini_summarizer import (
    gemini_client,
    SummaryResult
)


# ==================================================
# Configuration
# ==================================================

load_dotenv()

MODEL_ID = os.getenv("GEMINI_MODEL")

AUDIO_PATH = Path(
    r"E:\Sawtak_AI\data\audio\test7.ogg"
)

OUTPUT_DIR = Path("audio_summarization_results")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# Prompt
# ==================================================

AUDIO_PROMPT = """
You are an accurate summarization assistant for Egyptian Arabic voice messages.

Analyze the provided audio directly. Do not rely on any external transcript.

Your task is to extract:

1. A concise Arabic summary.
2. Key points.
3. Confirmed decisions.
4. Action items.
5. Dates and deadlines.
6. Important numbers.
7. Uncertain or unclear information.

STRICT RULES:

- The audio is the only source of truth.
- Understand Egyptian Arabic and Arabic-English code-switching.
- Preserve the original meaning.
- Never invent missing information.
- Do not guess unclear words, names, dates, or numbers.
- If a word or phrase is unclear, put it in uncertain_items.
- Distinguish confirmed decisions from suggestions and possibilities.
- Do not turn every mentioned task into an assigned action item.
- Do not assume an owner unless explicitly stated.
- Preserve relative dates such as "بكرة" and "الأسبوع الجاي".
- Evidence quotes must reflect the actual spoken words.
- If there is no information for a category, return an empty list.
- Do not add information from external knowledge.

Write the summary and extracted information in Arabic,
preserving English technical terms when appropriate.

Return the result using the required JSON schema.
"""


# ==================================================
# Audio Summarization
# ==================================================

def summarize_audio(audio_path, model_id):

    audio_path = Path(audio_path)

    if not audio_path.exists():
        raise FileNotFoundError(
            f"Audio file not found: {audio_path}"
        )

    if not model_id:
        raise ValueError(
            "GEMINI_MODEL is missing from .env"
        )

    print(f"\nUploading audio: {audio_path.name}")

    # Upload audio only once
    audio_file = gemini_client.files.upload(
        file=str(audio_path)
    )

    print("Audio uploaded successfully.")
    print(f"Using model: {model_id}")
    print("Generating summary...\n")

    response = None

    # Retry on temporary 503 errors
    for attempt in range(3):

        try:

            response = gemini_client.models.generate_content(
                model=model_id,
                contents=[
                    AUDIO_PROMPT,
                    audio_file
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=SummaryResult,
                    temperature=0.1
                )
            )

            # Generation succeeded
            break

        except errors.ServerError as e:

            if e.code != 503 or attempt == 2:
                raise

            wait_time = 5 * (2 ** attempt)

            print(
                f"Model overloaded (503). "
                f"Retrying in {wait_time} seconds... "
                f"Attempt {attempt + 2}/3"
            )

            time.sleep(wait_time)

    if response is None or not response.text:
        raise RuntimeError(
            "Gemini returned an empty response."
        )

    print("Summary generated successfully.")

    result = SummaryResult.model_validate_json(
        response.text
    )

    return result.model_dump()


# ==================================================
# Main
# ==================================================

if __name__ == "__main__":

    print("=" * 60)
    print("DIRECT AUDIO SUMMARIZATION")
    print("=" * 60)

    print(f"Model: {MODEL_ID}")
    print(f"Audio: {AUDIO_PATH.name}")

    try:

        result = summarize_audio(
            AUDIO_PATH,
            MODEL_ID
        )

        print("\n" + "=" * 60)
        print("SUMMARIZATION RESULT")
        print("=" * 60)

        print(
            json.dumps(
                result,
                ensure_ascii=False,
                indent=4
            )
        )

        # Save result
        safe_model_name = (
            MODEL_ID
            .replace("/", "_")
            .replace(":", "_")
        )

        output_path = (
            OUTPUT_DIR / f"{safe_model_name}.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                result,
                f,
                ensure_ascii=False,
                indent=4
            )

        print("\n" + "=" * 60)
        print("RESULT SAVED")
        print("=" * 60)

        print(f"Path: {output_path}")

    except Exception as e:

        print("\n" + "=" * 60)
        print("SUMMARIZATION FAILED")
        print("=" * 60)

        print(f"Error: {type(e).__name__}: {e}")
