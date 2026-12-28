
import os
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field


# Load environment variables
load_dotenv(override=True)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing from .env")

if not OPENAI_MODEL:
    raise ValueError("OPENAI_MODEL is missing from .env")


# OpenAI client
openai_client = OpenAI(api_key=OPENAI_API_KEY)


# ---------- Structured Output Schema ----------

class EvidenceItem(BaseModel):
    text: str = Field(description="The extracted point")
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


# ---------- Summarization Prompt ----------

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


# ---------- Summarization Function ----------

def summarize_text(
    transcript: str,
    model_id: Optional[str] = None,
) -> dict:

    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    selected_model = model_id or OPENAI_MODEL

    prompt = SUMMARIZATION_PROMPT + transcript

    response = openai_client.responses.parse(
        model=selected_model,
        input=[
            {
                "role": "system",
                "content": (
                    "Follow the summarization instructions strictly. "
                    "Use only the supplied transcript as your source."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        text_format=SummaryResult,
    )

    result = response.output_parsed

    if result is None:
        raise ValueError(
            "OpenAI did not return a valid structured summary. "
            "Check whether the response was refused or incomplete."
        )

    return result.model_dump()
