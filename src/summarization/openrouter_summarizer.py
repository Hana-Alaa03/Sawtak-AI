
import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI, APIStatusError, APIConnectionError
from pydantic import BaseModel, Field


# ==================================================
# Configuration
# ==================================================

load_dotenv(override=True)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL")

if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is missing from .env")

if not OPENROUTER_MODEL:
    raise ValueError("OPENROUTER_MODEL is missing from .env")


# ==================================================
# OpenRouter Client
# ==================================================

client = OpenAI(
    api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    timeout=120.0,
    max_retries=2,
)


# ==================================================
# Structured Output Schema
# ==================================================

class EvidenceItem(BaseModel):
    text: str = Field(
        description="The extracted point"
    )

    evidence_quote: str = Field(
        description="Exact short quote copied from the transcript"
    )


class ActionItem(BaseModel):
    task: str
    owner: Optional[str] = None
    deadline: Optional[str] = None
    evidence_quote: str


class DateItem(BaseModel):
    date_or_time: str
    event: str
    evidence_quote: str


class NumberItem(BaseModel):
    value: str
    context: str
    evidence_quote: str


class UncertainItem(BaseModel):
    item: str
    reason: str
    evidence_quote: Optional[str] = None


class SummaryResult(BaseModel):
    summary: str

    key_points: list[EvidenceItem]

    decisions: list[EvidenceItem]

    action_items: list[ActionItem]

    dates_and_deadlines: list[DateItem]

    important_numbers: list[NumberItem]

    uncertain_items: list[UncertainItem]


# ==================================================
# Summarization Prompt
# ==================================================

SUMMARIZATION_PROMPT = """
You are an accurate assistant specialized in summarizing Egyptian Arabic
conversations with English code-switching.

The transcript is your ONLY source of truth.

STRICT RULES:

1. Never invent information or complete missing details.
2. Preserve the original meaning.
3. Understand Egyptian Arabic and mixed Arabic-English speech.
4. Preserve technical terms, names, dates, and numbers.
5. Do not turn suggestions into confirmed decisions.
6. Do not assign an owner unless explicitly mentioned.
7. Do not convert relative dates such as "بكرة" into absolute dates.
8. If something is unclear, put it in uncertain_items.
9. Do not include information that is not supported by the transcript.
10. Every extracted key point, decision, action, date, and number
    must include an exact evidence_quote copied from the transcript.
11. If there are no items in a category, return an empty list.
12. Write the summary in clear Arabic while preserving English
    technical terms where appropriate.

Return the result using the required JSON structure.

TRANSCRIPT:
"""


# ==================================================
# Summarization Function
# ==================================================

def summarize_text(
    transcript: str,
    model_id: Optional[str] = None,
) -> dict:

    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    selected_model = model_id or OPENROUTER_MODEL

    print(f"\nUsing OpenRouter model: {selected_model}")

    try:

        response = client.chat.completions.create(
            extra_body={
                "provider": {
                    "allow_fallbacks": True
                }
            },
            
            model=selected_model,

            messages=[
                {
                    "role": "system",
                    "content": (
                        "Follow the summarization instructions strictly. "
                        "Use only the supplied transcript as your source."
                    ),
                },
                {
                    "role": "user",
                    "content": SUMMARIZATION_PROMPT + transcript,
                },
            ],

            temperature=0.1,
            max_tokens=4096,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "summary_result",
                    "strict": True,
                    "schema": SummaryResult.model_json_schema(),
                },
            },
        )

        # ------------------------------------------
        # Check response
        # ------------------------------------------

        if not response.choices:
            raise ValueError("OpenRouter returned no choices.")

        choice = response.choices[0]

        if choice.message.refusal:
            raise ValueError(
                f"Model refused the request: {choice.message.refusal}"
            )

        content = choice.message.content

        if not content:
            raise ValueError(
                f"OpenRouter returned empty content. "
                f"Finish reason: {choice.finish_reason}"
            )

        # ------------------------------------------
        # Validate structured output
        # ------------------------------------------

        result = SummaryResult.model_validate_json(content)

        print("\nSummarization completed successfully.")

        if response.usage:
            print(f"Input tokens: {response.usage.prompt_tokens}")
            print(f"Output tokens: {response.usage.completion_tokens}")
            print(f"Total tokens: {response.usage.total_tokens}")

        return result.model_dump()

    # ----------------------------------------------
    # API Errors
    # ----------------------------------------------

    except APIStatusError as e:

        print("\nOpenRouter API Error")
        print(f"HTTP Status: {e.status_code}")

        print("\nError Body:")
        print(e.response.text)

        rate_headers = {
            key: value
            for key, value in e.response.headers.items()
            if "rate" in key.lower() or "retry" in key.lower()
        }

        if rate_headers:
            print("\nRate Limit Headers:")
            print(rate_headers)

        raise

    except APIConnectionError as e:

        print("\nConnection Error:")
        print(str(e))

        raise

    except ValueError:
        raise

    except Exception as e:

        print("\nUnexpected Error:")
        print(f"{type(e).__name__}: {e}")

        raise
