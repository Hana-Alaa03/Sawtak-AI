
from src.summarization.gemini_summarizer import (
    gemini_client,
    SummaryResult,
)
from google.genai import types

try:
    response = gemini_client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Summarize: أحمد قال إنه هيبعت التقرير بكرة.",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SummaryResult,
            temperature=0.1,
        ),
    )

    print("SUCCESS:")
    print(response.text)

    result = SummaryResult.model_validate_json(response.text)
    print("\nSCHEMA VALIDATION: PASS")

except Exception as e:
    print("ERROR:", repr(e))
