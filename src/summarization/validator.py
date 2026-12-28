
import re
from typing import Any


def normalize_for_matching(text: str) -> str:
    """Normalize whitespace only."""
    return re.sub(r"\s+", " ", str(text or "")).strip()


def check_evidence_quote(
    quote: str | None,
    transcript: str,
) -> dict[str, Any]:

    if not quote or not quote.strip():
        return {
            "status": "WARNING",
            "reason": "Evidence quote is missing.",
        }

    if quote in transcript:
        return {
            "status": "PASS",
            "reason": "Exact evidence quote found in transcript.",
        }

    normalized_quote = normalize_for_matching(quote)
    normalized_transcript = normalize_for_matching(transcript)

    if normalized_quote in normalized_transcript:
        return {
            "status": "PASS",
            "reason": "Evidence quote found after whitespace normalization.",
        }

    return {
        "status": "FAIL",
        "reason": "Evidence quote was not found in transcript.",
    }


def check_value_in_evidence(
    value: str,
    evidence_quote: str,
    field_name: str,
) -> dict[str, Any]:

    normalized_value = normalize_for_matching(value)
    normalized_quote = normalize_for_matching(evidence_quote)

    if normalized_value and normalized_value in normalized_quote:
        return {
            "status": "PASS",
            "reason": f"{field_name} appears in its evidence quote.",
        }

    return {
        "status": "WARNING",
        "reason": (
            f"{field_name} does not appear literally in its evidence quote. "
            "Manual review may be needed."
        ),
    }


def check_optional_owner(
    owner: str | None,
    evidence_quote: str,
) -> dict[str, Any]:

    if owner is None or not str(owner).strip():
        return {
            "status": "PASS",
            "reason": "No owner was assigned.",
        }

    return check_value_in_evidence(
        str(owner),
        evidence_quote,
        "owner",
    )


def validate_summary(
    summary_result: dict,
    transcript: str,
) -> dict[str, Any]:
    """
    Validate evidence references without modifying Gemini's result.

    This validator checks textual evidence only.
    It does NOT guarantee semantic correctness.
    """

    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    checks = []

    def add_check(category, index, field, result):
        checks.append({
            "category": category,
            "index": index,
            "field": field,
            **result,
        })

    # 1. Key points and decisions
    for category in ("key_points", "decisions"):
        for index, item in enumerate(summary_result.get(category, [])):
            result = check_evidence_quote(
                item.get("evidence_quote"),
                transcript,
            )

            add_check(category, index, "evidence_quote", result)

    # 2. Action items
    semantic_review = []

    for index, item in enumerate(summary_result.get("action_items", [])):
        quote = item.get("evidence_quote", "")

        evidence_result = check_evidence_quote(quote, transcript)

        add_check(
            "action_items",
            index,
            "evidence_quote",
            evidence_result,
        )

        if evidence_result["status"] == "PASS":
            owner_result = check_optional_owner(
                item.get("owner"),
                quote,
            )

            add_check(
                "action_items",
                index,
                "owner",
                owner_result,
            )

            deadline = item.get("deadline")

            if deadline:
                deadline_result = check_value_in_evidence(
                    deadline,
                    quote,
                    "deadline",
                )

                add_check(
                    "action_items",
                    index,
                    "deadline",
                    deadline_result,
                )

        task = item.get("task")

        if task and str(task).strip():
            semantic_review.append({
                "category": "action_items",
                "index": index,
                "field": "task",
                "status": "REVIEW_REQUIRED",
                "reason": (
                    "Task meaning requires semantic review. "
                    "This is not included in automatic validation."
                ),
            })
        else:
            add_check(
                "action_items",
                index,
                "task",
                {
                    "status": "WARNING",
                    "reason": "Action task is missing.",
                },
            )
    # 3. Dates and deadlines
    for index, item in enumerate(
        summary_result.get("dates_and_deadlines", [])
    ):
        quote = item.get("evidence_quote", "")

        evidence_result = check_evidence_quote(quote, transcript)

        add_check(
            "dates_and_deadlines",
            index,
            "evidence_quote",
            evidence_result,
        )

        if evidence_result["status"] == "PASS":
            value_result = check_value_in_evidence(
                item.get("date_or_time", ""),
                quote,
                "date_or_time",
            )

            add_check(
                "dates_and_deadlines",
                index,
                "date_or_time",
                value_result,
            )

    # 4. Important numbers
    for index, item in enumerate(
        summary_result.get("important_numbers", [])
    ):
        quote = item.get("evidence_quote", "")

        evidence_result = check_evidence_quote(quote, transcript)

        add_check(
            "important_numbers",
            index,
            "evidence_quote",
            evidence_result,
        )

        if evidence_result["status"] == "PASS":
            value_result = check_value_in_evidence(
                item.get("value", ""),
                quote,
                "value",
            )

            add_check(
                "important_numbers",
                index,
                "value",
                value_result,
            )

    # 5. Uncertain items
    for index, item in enumerate(
        summary_result.get("uncertain_items", [])
    ):
        quote = item.get("evidence_quote")

        if quote:
            result = check_evidence_quote(quote, transcript)
        else:
            result = {
                "status": "WARNING",
                "reason": "No evidence quote provided for this uncertain item.",
            }

        add_check(
            "uncertain_items",
            index,
            "evidence_quote",
            result,
        )

    # Overall status
    statuses = [item["status"] for item in checks]

    if "FAIL" in statuses:
        overall_status = "FAIL"
    elif "WARNING" in statuses:
        overall_status = "WARNING"
    else:
        overall_status = "PASS"

    return {
        "overall_status": overall_status,
        "total_checks": len(checks),
        "passed": statuses.count("PASS"),
        "warnings": statuses.count("WARNING"),
        "failed": statuses.count("FAIL"),
        "checks": checks,
        "semantic_review": semantic_review,
    }
