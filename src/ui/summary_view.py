import json

import streamlit as st


def render_summary_result(summary_data):
    """Render a stored structured summary card for a voice message."""
    if not summary_data:
        st.caption("Summary is not available yet.")
        return False

    try:
        stored_data = json.loads(summary_data)

        if not isinstance(stored_data, dict):
            raise ValueError("Saved summary must be an object.")

        result = stored_data.get("result")

        if (
            not isinstance(result, dict)
            or not isinstance(result.get("summary"), str)
            or not result["summary"].strip()
        ):
            raise ValueError("Saved summary is missing its summary text.")

        section_fields = {
            "key_points": ("text",),
            "decisions": ("text",),
            "action_items": ("task", "owner", "deadline"),
            "dates_and_deadlines": ("date_or_time", "event"),
            "important_numbers": ("value", "context"),
            "uncertain_items": ("item", "reason"),
        }

        for section, fields in section_fields.items():
            items = result.get(section, [])

            if not isinstance(items, list):
                raise ValueError(f"Saved summary section {section} is invalid.")

            for item in items:
                if not isinstance(item, dict) or any(
                    item.get(field) is not None
                    and not isinstance(item.get(field), str)
                    for field in fields
                ):
                    raise ValueError(f"Saved summary section {section} is invalid.")

    except (
        json.JSONDecodeError,
        TypeError,
        AttributeError,
        ValueError,
    ):
        st.warning("Saved summary could not be read.")
        return False

    with st.container(border=True):
        st.markdown("### AI Summary")

        summary_text = result.get("summary")

        if summary_text:
            st.markdown(summary_text)
        else:
            st.caption("Summary text is not available.")

        key_points = [
            item.get("text", "")
            for item in result.get("key_points", [])
            if item.get("text")
        ]

        key_point_texts = {
            " ".join(point.split()).casefold()
            for point in key_points
        }

        if key_points:
            st.markdown("**Key takeaways**")
            st.markdown("\n".join(f"- {point}" for point in key_points))

        decisions = [
            item.get("text", "")
            for item in result.get("decisions", [])
            if item.get("text")
        ]

        action_items = [
            item
            for item in result.get("action_items", [])
            if item.get("task")
            and " ".join(item["task"].split()).casefold() not in key_point_texts
        ]

        dates = [
            item
            for item in result.get("dates_and_deadlines", [])
            if item.get("date_or_time") or item.get("event")
        ]

        numbers = [
            item
            for item in result.get("important_numbers", [])
            if item.get("value") or item.get("context")
        ]

        if decisions or action_items or dates or numbers:
            with st.expander("More details"):
                if decisions:
                    st.markdown("**Decisions**")
                    st.markdown("\n".join(f"- {decision}" for decision in decisions))

                if action_items:
                    st.markdown("**Action items**")
                    for item in action_items:
                        task = item["task"]
                        details = []

                        if item.get("owner"):
                            details.append(f"Owner: {item['owner']}")

                        if item.get("deadline"):
                            details.append(f"Deadline: {item['deadline']}")

                        if details:
                            task += f" ({'; '.join(details)})"

                        st.markdown(f"- {task}")

                if dates:
                    st.markdown("**Dates & deadlines**")
                    for item in dates:
                        details = [
                            item.get("date_or_time", ""),
                            item.get("event", ""),
                        ]
                        st.markdown(
                            f"- {' — '.join(value for value in details if value)}"
                        )

                if numbers:
                    st.markdown("**Important numbers**")
                    for item in numbers:
                        details = [
                            item.get("value", ""),
                            item.get("context", ""),
                        ]
                        st.markdown(
                            f"- {' — '.join(value for value in details if value)}"
                        )

        uncertain_items = result.get("uncertain_items", [])

        if uncertain_items:
            with st.expander(f"Uncertain items ({len(uncertain_items)})"):
                for item in uncertain_items:
                    description = item.get("item")
                    reason = item.get("reason")

                    if description:
                        st.markdown(f"- {description}")

                    if reason:
                        st.caption(reason)

    return True
