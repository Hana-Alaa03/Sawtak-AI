import json

from google.genai import errors as genai_errors

from src.config.settings import GEMINI_FALLBACK_MODEL, GEMINI_MODEL
from src.database.models import update_message_summary
from src.summarization.gemini_summarizer import summarize_text
from src.summarization.validator import validate_summary

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def generate_and_save_summary(message_id: int, transcript: str) -> str:
    """Generate a structured summary with fallback, validate it, and save to SQLite."""
    models_to_try = [GEMINI_MODEL]
    if GEMINI_FALLBACK_MODEL and GEMINI_FALLBACK_MODEL != GEMINI_MODEL:
        models_to_try.append(GEMINI_FALLBACK_MODEL)

    last_error = None
    summary_result = None
    used_model = None

    for model_id in models_to_try:
        try:
            summary_result = summarize_text(
                transcript=transcript,
                model_id=model_id,
            )
        except genai_errors.APIError as error:
            last_error = error
            if error.code not in RETRYABLE_STATUS_CODES:
                raise
            continue

        used_model = model_id
        break

    if summary_result is None:
        raise RuntimeError(
            f"All summarization models failed. Last error: {last_error}"
        ) from last_error

    validation_result = validate_summary(
        summary_result=summary_result,
        transcript=transcript,
    )

    stored_result = {
        "result": summary_result,
        "validation": validation_result,
        "model_used": used_model,
    }

    summary_saved = update_message_summary(
        message_id=message_id,
        summary=json.dumps(stored_result, ensure_ascii=False),
    )

    if not summary_saved:
        raise RuntimeError("Summary was generated but could not be saved.")

    return used_model
