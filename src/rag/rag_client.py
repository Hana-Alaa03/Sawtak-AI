import requests

from src.config.settings import RAG_API_KEY, RAG_API_URL, RAG_TOP_K
from src.database.models import get_all_chats, get_chat_messages


def get_rag_headers() -> dict[str, str]:
    """Build authorization headers for the Hybrid RAG API."""
    if not RAG_API_URL:
        raise RuntimeError("RAG_API_URL is missing in .env.")

    if not RAG_API_KEY:
        raise RuntimeError("RAG_API_KEY is missing in .env.")

    return {
        "Authorization": f"Bearer {RAG_API_KEY}",
        "Content-Type": "application/json",
    }


def get_all_messages_for_rag() -> list[dict]:
    """Collect all messages from every chat for full RAG index synchronization."""
    all_messages = []

    for chat in get_all_chats():
        chat_id = int(chat["id"])
        for message in get_chat_messages(chat_id):
            message_data = dict(message)
            message_data["chat_id"] = chat_id
            all_messages.append(message_data)

    return all_messages


def sync_rag_index(messages: list[dict] | None = None) -> tuple[bool, dict | str]:
    """Synchronize SQLite messages with the remote RAG API."""
    try:
        headers = get_rag_headers()

        if messages is None:
            messages = get_all_messages_for_rag()

        response = requests.post(
            f"{RAG_API_URL}/rag/sync",
            json={"messages": messages},
            headers=headers,
            timeout=300,
        )
        response.raise_for_status()

        result = response.json()
        if not result.get("success"):
            raise RuntimeError("RAG API did not confirm successful synchronization.")

        return True, result

    except Exception as error:
        return False, str(error)


def ensure_rag_index(force_check: bool = False) -> tuple[bool, str | None]:
    """Ensure the remote RAG index matches local chats, syncing if needed."""
    try:
        headers = get_rag_headers()
        all_messages = get_all_messages_for_rag()

        if force_check:
            success, result = sync_rag_index(messages=all_messages)
            return success, None if success else str(result)

        expected_chat_ids = sorted({int(m["chat_id"]) for m in all_messages})

        health_response = requests.get(
            f"{RAG_API_URL}/rag/health",
            headers=headers,
            timeout=15,
        )
        health_response.raise_for_status()
        health_data = health_response.json()

        actual_chat_ids = sorted({
            int(chat_id)
            for chat_id in health_data.get("indexed_chat_ids", [])
        })

        if actual_chat_ids == expected_chat_ids:
            return True, None

        success, result = sync_rag_index(messages=all_messages)
        return success, None if success else str(result)

    except Exception as error:
        return False, str(error)


def ask_rag_question(question: str, chat_id: int) -> dict:
    """Query the Hybrid RAG API scoped strictly to the given chat_id."""
    headers = get_rag_headers()
    payload = {
        "question": question.strip(),
        "chat_id": int(chat_id),
        "top_k": RAG_TOP_K,
    }

    response = requests.post(
        f"{RAG_API_URL}/rag/ask",
        json=payload,
        headers=headers,
        timeout=(15, 360),
    )
    if not response.ok:
        raise RuntimeError(
            f"RAG API Error: HTTP {response.status_code}\n"
            f"Response: {response.text[:5000]}"
        )

    result = response.json()
    if not result.get("success"):
        raise RuntimeError(result.get("detail", "RAG API request failed."))

    return result
