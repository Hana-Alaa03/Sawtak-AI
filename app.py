
import streamlit as st
import uuid
import html
import hashlib
import json
import os
import requests

from pathlib import Path
from dotenv import load_dotenv
from google.genai import errors as genai_errors

from src.asr.jais_provider import JaisProvider
from src.processing.text_normalizer import TextNormalizer
from src.ui.styles import apply_chat_styles
from src.ui.sidebar import render_sidebar

from src.database.models import (
    initialize_database,
    get_all_chats,
    delete_chat,
    get_chat_messages,
    add_message,
    update_message_summary,
    delete_message,
)

from src.summarization.gemini_summarizer import summarize_text
from src.summarization.validator import validate_summary


# =====================================================
# Configuration
# =====================================================

load_dotenv()

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-4-hydrogen",
)

RAG_API_URL = os.getenv(
    "RAG_API_URL",
    "",
).strip().rstrip("/")

RAG_API_KEY = os.getenv(
    "RAG_API_KEY",
    "",
).strip()

RAG_TOP_K = 4

PROJECT_ROOT = Path(__file__).resolve().parent
AUDIO_DIR = PROJECT_ROOT / "data" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(
    page_title="Sawtak AI",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)


MIC_ICON_SM = (
    '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
    'stroke-linejoin="round">'
    '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>'
    '<path d="M19 10v2a7 7 0 0 1-14 0v-2"/>'
    '<line x1="12" x2="12" y1="19" y2="22"/>'
    "</svg>"
)

MIC_ICON_LG = (
    '<svg width="38" height="38" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
    'stroke-linejoin="round">'
    '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>'
    '<path d="M19 10v2a7 7 0 0 1-14 0v-2"/>'
    '<line x1="12" x2="12" y1="19" y2="22"/>'
    "</svg>"
)

CHAT_ICON_LG = (
    '<svg width="36" height="36" viewBox="0 0 24 24" fill="none" '
    'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
    'stroke-linejoin="round">'
    '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>'
    "</svg>"
)


# =====================================================
# AI Providers
# =====================================================

@st.cache_resource
def get_asr_provider():
    return JaisProvider()


@st.cache_resource
def get_text_normalizer():
    return TextNormalizer()


# =====================================================
# Database
# =====================================================

initialize_database()


# =====================================================
# Session State
# =====================================================

defaults = {
    "selected_chat_id": None,
    "theme": "dark",
    "processed_upload_tokens": set(),
    "processed_upload_tokens_by_message": {},
    "last_error": None,

    # RAG
    "rag_sync_ready": False,
    "rag_sync_checked": False,
    "rag_answers_by_chat": {},
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# Helpers
# =====================================================

def reset_upload_state():
    st.session_state.processed_upload_tokens = set()
    st.session_state.processed_upload_tokens_by_message = {}


def safe_text(value):
    return html.escape(str(value or ""))


def get_audio_path(audio_path):
    if not audio_path:
        return None

    path = Path(audio_path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path


def get_chat_name(chat_id):
    for chat in get_all_chats():
        if chat["id"] == chat_id:
            return chat["name"]

    return None


# =====================================================
# RAG API
# =====================================================

def get_rag_headers():
    if not RAG_API_URL:
        raise RuntimeError("RAG_API_URL is missing in .env.")

    if not RAG_API_KEY:
        raise RuntimeError("RAG_API_KEY is missing in .env.")

    return {
        "Authorization": f"Bearer {RAG_API_KEY}",
        "Content-Type": "application/json",
    }


def get_all_messages_for_rag():
    """
    Collect all messages from all chats.

    The RAG API rebuilds all indexes during synchronization,
    so we must send messages from every chat.
    """

    all_messages = []

    chats = get_all_chats()

    for chat in chats:
        chat_id = int(chat["id"])

        chat_messages = get_chat_messages(chat_id)

        for message in chat_messages:
            message_data = dict(message)
            message_data["chat_id"] = chat_id

            all_messages.append(message_data)

    return all_messages


def sync_rag_index(messages=None):
    """
    Synchronize SQLite messages with the remote RAG API.

    The API rebuilds separate FAISS and BM25 indexes
    for each chat.
    """

    try:
        headers = get_rag_headers()

        if messages is None:
            messages = get_all_messages_for_rag()

        response = requests.post(
            f"{RAG_API_URL}/rag/sync",
            json={
                "messages": messages,
            },
            headers=headers,
            timeout=300,
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("success"):
            raise RuntimeError(
                "RAG API did not confirm successful synchronization."
            )

        st.session_state.rag_sync_ready = True

        return True, result

    except Exception as error:
        st.session_state.rag_sync_ready = False
        return False, str(error)


def ensure_rag_index(force_check=False):
    """
    Force a complete synchronization when requested.
    Otherwise, compare indexed chat IDs.
    """

    try:
        headers = get_rag_headers()

        all_messages = get_all_messages_for_rag()

        print("\n========== RAG SYNC DEBUG ==========")
        print("Total messages:", len(all_messages))

        expected_chat_ids = sorted({
            int(message["chat_id"])
            for message in all_messages
        })

        print("Expected Chat IDs:", expected_chat_ids)

        if force_check:
            print("Force sync enabled.")

            success, result = sync_rag_index(
                messages=all_messages
            )

            print("Sync result:", result)
            print("===================================\n")

            return success, None if success else result

        health_response = requests.get(
            f"{RAG_API_URL}/rag/health",
            headers=headers,
            timeout=15,
        )

        health_response.raise_for_status()

        health_data = health_response.json()

        actual_chat_ids = sorted({
            int(chat_id)
            for chat_id in health_data.get(
                "indexed_chat_ids",
                [],
            )
        })

        print("Actual Chat IDs:", actual_chat_ids)

        if actual_chat_ids == expected_chat_ids:
            return True, None

        success, result = sync_rag_index(
            messages=all_messages
        )

        print("Sync result:", result)
        print("===================================\n")

        return success, None if success else result

    except Exception as error:
        return False, str(error)


def ask_rag_question(question, chat_id):
    """
    Ask a question using only the selected chat.
    """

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
        raise RuntimeError(
            result.get("detail", "RAG API request failed.")
        )

    return result


def render_conversation_assistant(chat_id, messages):
    st.markdown("**Ask this conversation**")
    st.caption("Get answers from messages in this chat.")

    if not messages:
        st.info(
            "This conversation is empty. Add a text message "
            "or upload a voice note before asking a question."
        )
    else:
        with st.form(
            key=f"rag_question_form_{chat_id}",
            clear_on_submit=True,
        ):
            question = st.text_input(
                "Your question",
                placeholder="ASK Sawtak",
                label_visibility="collapsed",
            )

            ask_button = st.form_submit_button(
                "Ask Sawtak AI",
                icon=":material/auto_awesome:",
                type="primary",
                use_container_width=True,
            )

        if ask_button:
            if not question.strip():
                st.warning(
                    "اكتبي سؤالك الأول علشان أقدر أساعدك."
                )
            else:
                try:
                    with st.spinner(
                        "Sawtak is searching your conversation..."
                    ):
                        sync_success, sync_error = ensure_rag_index(
                            force_check=True
                        )

                        if not sync_success:
                            raise RuntimeError(
                                "Knowledge index is unavailable: "
                                f"{sync_error}"
                            )

                        rag_result = ask_rag_question(
                            question=question.strip(),
                            chat_id=chat_id,
                        )

                        st.session_state.rag_answers_by_chat[
                            chat_id
                        ] = {
                            "question": question.strip(),
                            "result": rag_result,
                        }

                except Exception as error:
                    st.error(
                        f"Couldn't get an answer: {error}"
                    )

    saved_answer = st.session_state.rag_answers_by_chat.get(chat_id)

    if saved_answer:
        result = saved_answer["result"]

        st.divider()
        st.markdown("#### Your question")
        st.write(saved_answer["question"])
        st.markdown("#### Sawtak AI")

        if result.get("status") == "answered":
            answer = result.get("answer", "").strip()

            if answer:
                with st.container(border=True):
                    st.markdown(answer)

            sources = result.get("sources", [])

            if sources:
                with st.expander(
                    f"View supporting sources ({len(sources)})",
                    expanded=False,
                ):
                    st.caption(
                        "These are the original messages used "
                        "to generate the answer."
                    )

                    for index, source in enumerate(sources, start=1):
                        message_id = source.get("message_id")
                        created_at = source.get("created_at", "")
                        message_type = source.get("message_type", "")
                        evidence = source.get("evidence", "")

                        st.markdown(
                            f"**Source {index} · Message #{message_id}**"
                        )
                        st.caption(
                            f"{str(message_type).title()} · {created_at}"
                        )
                        st.markdown(f"> {evidence}")

                        if index < len(sources):
                            st.divider()
        else:
            st.info(
                result.get(
                    "answer",
                    "مش لاقي معلومة كافية للإجابة عن السؤال ده "
                    "في المحادثة دي.",
                )
            )


# =====================================================
# Message Deletion
# =====================================================

def delete_voice_message(message_id, audio_path, chat_id):
    path = get_audio_path(audio_path)

    upload_token = (
        st.session_state.processed_upload_tokens_by_message.get(
            message_id
        )
    )

    cleanup_warnings = []

    if path:
        if path.is_symlink():
            raise ValueError(
                "Audio path must not be a symbolic link."
            )

        resolved_audio_dir = AUDIO_DIR.resolve()
        resolved_path = path.resolve()

        if not resolved_path.is_relative_to(
            resolved_audio_dir
        ):
            raise ValueError(
                "Audio path is outside the audio directory."
            )

        if resolved_path.exists() and not resolved_path.is_file():
            raise ValueError(
                "Audio path does not point to a file."
            )

        if upload_token is None and resolved_path.is_file():
            try:
                audio_hash = hashlib.sha256(
                    path.read_bytes()
                ).hexdigest()

                upload_token = f"{chat_id}_{audio_hash}"

            except OSError as error:
                cleanup_warnings.append(
                    f"Upload retry state could not be reset: {error}"
                )

    deleted = delete_message(message_id)

    if not deleted:
        raise RuntimeError(
            "Message could not be deleted from the database."
        )

    if upload_token:
        st.session_state.processed_upload_tokens.discard(
            upload_token
        )

    st.session_state.processed_upload_tokens_by_message.pop(
        message_id,
        None,
    )

    if path and (path.exists() or path.is_symlink()):
        try:
            path.unlink()

        except OSError as error:
            cleanup_warnings.append(
                f"Audio file could not be removed: {error}"
            )

    if cleanup_warnings:
        st.session_state.last_error = (
            "Message deleted. " + " ".join(cleanup_warnings)
        )


def render_message_delete_action(message, chat_id):
    message_type = message["message_type"]

    confirmation = (
        "Delete this voice note, its audio, transcript, and summary?"
        if message_type == "voice"
        else "Delete this text message?"
    )

    with st.popover(
        "",
        icon=":material/delete_outline:",
        help="Delete message",
        key=f"message_delete_{message['id']}",
    ):
        st.warning(confirmation)

        if st.button(
            "Confirm delete",
            key=f"confirm_delete_message_{message['id']}",
            type="primary",
            width="stretch",
        ):
            try:
                if message_type == "voice":
                    delete_voice_message(
                        message_id=message["id"],
                        audio_path=message.get("audio_path"),
                        chat_id=chat_id,
                    )

                elif not delete_message(message["id"]):
                    raise RuntimeError(
                        "Message could not be deleted from the database."
                    )

                # Update the RAG index after deletion.
                sync_success, sync_result = sync_rag_index()

                if not sync_success:
                    st.session_state.last_error = (
                        "Message deleted, but RAG indexing failed: "
                        f"{sync_result}"
                    )

            except Exception as error:
                st.error(
                    f"Could not delete message: {error}"
                )

            else:
                st.rerun()


# =====================================================
# Summary Rendering
# =====================================================

def render_summary_result(summary_data):
    if not summary_data:
        st.caption("Summary is not available yet.")
        return False

    try:
        stored_data = json.loads(summary_data)

        if not isinstance(stored_data, dict):
            raise ValueError(
                "Saved summary must be an object."
            )

        result = stored_data.get("result")

        if (
            not isinstance(result, dict)
            or not isinstance(result.get("summary"), str)
            or not result["summary"].strip()
        ):
            raise ValueError(
                "Saved summary is missing its summary text."
            )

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
                raise ValueError(
                    f"Saved summary section {section} is invalid."
                )

            for item in items:
                if not isinstance(item, dict) or any(
                    item.get(field) is not None
                    and not isinstance(item.get(field), str)
                    for field in fields
                ):
                    raise ValueError(
                        f"Saved summary section {section} is invalid."
                    )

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

            st.markdown(
                "\n".join(
                    f"- {point}"
                    for point in key_points
                )
            )

        decisions = [
            item.get("text", "")
            for item in result.get("decisions", [])
            if item.get("text")
        ]

        action_items = [
            item
            for item in result.get("action_items", [])
            if item.get("task")
            and " ".join(item["task"].split()).casefold()
            not in key_point_texts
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

                    st.markdown(
                        "\n".join(
                            f"- {decision}"
                            for decision in decisions
                        )
                    )

                if action_items:
                    st.markdown("**Action items**")

                    for item in action_items:
                        task = item["task"]
                        details = []

                        if item.get("owner"):
                            details.append(
                                f"Owner: {item['owner']}"
                            )

                        if item.get("deadline"):
                            details.append(
                                f"Deadline: {item['deadline']}"
                            )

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

        uncertain_items = result.get(
            "uncertain_items",
            [],
        )

        if uncertain_items:
            with st.expander(
                f"Uncertain items ({len(uncertain_items)})"
            ):
                for item in uncertain_items:
                    description = item.get("item")
                    reason = item.get("reason")

                    if description:
                        st.markdown(f"- {description}")

                    if reason:
                        st.caption(reason)

    return True


# =====================================================
# Gemini Summarization
# =====================================================

def generate_and_save_summary(message_id, transcript):
    fallback_model = "gemini-3.5-flash-lite"

    models_to_try = [GEMINI_MODEL]

    if fallback_model != GEMINI_MODEL:
        models_to_try.append(fallback_model)

    retryable_status_codes = {
        429,
        500,
        502,
        503,
        504,
    }

    last_error = None
    summary_result = None
    used_model = None

    for model_id in models_to_try:
        print(
            f"Trying summarization model: {model_id}",
            flush=True,
        )

        try:
            summary_result = summarize_text(
                transcript=transcript,
                model_id=model_id,
            )

        except genai_errors.APIError as error:
            last_error = error

            print(
                f"Model {model_id} failed: {error}",
                flush=True,
            )

            if error.code not in retryable_status_codes:
                raise

            continue

        used_model = model_id
        break

    if summary_result is None:
        raise RuntimeError(
            "All summarization models failed. "
            f"Last error: {last_error}"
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
        summary=json.dumps(
            stored_result,
            ensure_ascii=False,
        ),
    )

    if not summary_saved:
        raise RuntimeError(
            "Summary was generated but could not be saved."
        )

    print(
        "Structured summary and validation:\n"
        + json.dumps(
            stored_result,
            ensure_ascii=False,
            indent=2,
        ),
        flush=True,
    )

    return used_model


# =====================================================
# Voice Processing
# =====================================================

def render_voice_processing(
    uploaded_file,
    chat_id,
    process_key,
):
    if not uploaded_file:
        return

    audio_bytes = uploaded_file.getvalue()

    upload_hash = hashlib.sha256(
        audio_bytes
    ).hexdigest()

    upload_token = f"{chat_id}_{upload_hash}"

    st.audio(audio_bytes)

    st.caption(
        f"Selected file: {uploaded_file.name}"
    )

    if upload_token in st.session_state.processed_upload_tokens:
        st.success(
            "This audio has already been processed in this conversation."
        )
        return

    if not st.button(
        "Process & Save Voice Note",
        type="primary",
        use_container_width=True,
        key=process_key,
    ):
        return

    audio_path = None
    message_saved = False

    try:
        audio_extension = (
            Path(uploaded_file.name).suffix.lower()
            or ".wav"
        )

        audio_filename = (
            f"{uuid.uuid4().hex}{audio_extension}"
        )

        audio_path = AUDIO_DIR / audio_filename

        audio_path.write_bytes(audio_bytes)

        relative_audio_path = (
            audio_path.relative_to(
                PROJECT_ROOT
            ).as_posix()
        )

        # 1. ASR
        with st.spinner(
            "Transcribing your voice note..."
        ):
            asr_provider = get_asr_provider()

            asr_result = asr_provider.transcribe(
                str(audio_path)
            )

        raw_transcript = asr_result["transcript"]

        if not raw_transcript or not raw_transcript.strip():
            raise ValueError(
                "ASR returned an empty transcript."
            )

        # 2. Text normalization
        with st.spinner(
            "Formatting the transcript..."
        ):
            normalizer = get_text_normalizer()

            normalized_transcript = normalizer.normalize(
                raw_transcript
            )

        if (
            not normalized_transcript
            or not normalized_transcript.strip()
        ):
            raise ValueError(
                "Normalized transcript is empty."
            )

        # 3. Save voice message
        with st.spinner(
            "Saving your voice note..."
        ):
            message_id = add_message(
                chat_id=chat_id,
                message_type="voice",
                audio_path=relative_audio_path,
                raw_transcription=raw_transcript,
                transcription=normalized_transcript,
            )

        message_saved = True

        st.session_state.processed_upload_tokens.add(
            upload_token
        )

        st.session_state.processed_upload_tokens_by_message[
            message_id
        ] = upload_token

        # 4. Update RAG index
        with st.spinner(
            "Updating your conversation knowledge..."
        ):
            sync_success, sync_result = sync_rag_index()

        if not sync_success:
            st.session_state.last_error = (
                "Voice note was saved, but RAG indexing failed: "
                f"{sync_result}"
            )

        # 5. Gemini summarization
        try:
            with st.spinner(
                "Generating your summary with Gemini..."
            ):
                generate_and_save_summary(
                    message_id=message_id,
                    transcript=normalized_transcript,
                )

            st.success(
                "Voice note transcribed, summarized, validated, and saved."
            )

        except Exception as summary_error:
            st.session_state.last_error = (
                "The voice note and transcript were saved, "
                f"but summarization failed: {summary_error}"
            )

        if message_saved:
            st.rerun()

    except Exception as error:
        if (
            audio_path
            and not message_saved
            and audio_path.exists()
        ):
            audio_path.unlink()

        st.error(
            f"Audio processing failed: {error}"
        )


# =====================================================
# Initial RAG Check
# =====================================================

if (
    not st.session_state.rag_sync_checked
    and RAG_API_URL
    and RAG_API_KEY
):
    st.session_state.rag_sync_checked = True

    with st.spinner(
        "Checking Sawtak AI knowledge index..."
    ):
        sync_success, sync_result = ensure_rag_index(
            force_check=True
        )

    if not sync_success:
        st.session_state.last_error = (
            "RAG index could not be synchronized: "
            f"{sync_result}"
        )


# =====================================================
# Sidebar and Styles
# =====================================================

render_sidebar()

apply_chat_styles(
    st.session_state.theme
)

if st.session_state.last_error:
    st.error(
        st.session_state.last_error
    )

    st.session_state.last_error = None


# =====================================================
# Main Chat Area
# =====================================================

selected_chat_id = st.session_state.selected_chat_id

selected_chat = None
if selected_chat_id is not None:
    selected_chat = next(
        (
            chat
            for chat in get_all_chats()
            if str(chat["id"]) == str(selected_chat_id)
        ),
        None,
    )

st.caption(
    f"DEBUG — Chat: {selected_chat['name'] if selected_chat else 'Unknown'} "
    f"| ID: {selected_chat_id}"
)

if selected_chat_id is None:
    st.markdown(
        f"""
        <div class="wa-home-empty">
            <div class="wa-empty-icon">{MIC_ICON_LG}</div>
            <div class="wa-empty-title">Sawtak AI</div>
            <div class="wa-empty-description">
                Select a conversation or create a new chat to get started.<br>
                Your voice notes and transcripts will appear here.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.stop()


selected_chat_name = get_chat_name(
    selected_chat_id
)

if selected_chat_name is None:
    st.warning(
        "This conversation could not be found."
    )

    st.stop()

messages = get_chat_messages(
    selected_chat_id
)


with st.container(
    key="wa_keyboard_shortcut"
):
    if st.button(
        "Return to conversations",
        key=f"wa_back_to_conversations_{selected_chat_id}",
        shortcut="Esc",
        help="Press Esc to return to conversations",
    ):
        st.session_state.selected_chat_id = None
        st.rerun()


# =====================================================
# Chat Header
# =====================================================

with st.container(
    key="wa_chat_topbar"
):
    header_col, action_col = st.columns(
        [10, 1],
        vertical_alignment="center",
    )

    with header_col:
        avatar_letter = safe_text(
            selected_chat_name[:1].upper()
        )

        st.markdown(
            f"""
            <div class="wa-chat-header">
                <div class="wa-avatar">{avatar_letter}</div>
                <div>
                    <div class="wa-chat-name">{safe_text(selected_chat_name)}</div>
                    <div class="wa-chat-status">Sawtak AI conversation</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with action_col:
        with st.popover(
            "Conversation options",
            help="Conversation options",
            icon=":material/more_vert:",
        ):
            st.caption(
                "Delete this conversation and its messages?"
            )

            if st.button(
                "Delete chat",
                key="delete_active_chat",
                type="primary",
                use_container_width=True,
            ):
                delete_chat(selected_chat_id)

                # Update RAG after deleting the chat.
                sync_success, sync_result = sync_rag_index()

                if not sync_success:
                    st.session_state.last_error = (
                        "Chat deleted, but RAG indexing failed: "
                        f"{sync_result}"
                    )

                remaining_chats = get_all_chats()

                st.session_state.selected_chat_id = (
                    remaining_chats[0]["id"]
                    if remaining_chats
                    else None
                )

                reset_upload_state()

                st.session_state.rag_answers_by_chat.pop(
                    selected_chat_id,
                    None,
                )

                st.rerun()


# =====================================================
# Messages
# =====================================================

with st.container(
    key="wa_messages"
):
    if not messages:
        st.markdown(
            f"""
            <div class="wa-empty">
                <div class="wa-empty-icon">{CHAT_ICON_LG}</div>
                <div class="wa-empty-title">No messages yet</div>
                <div class="wa-empty-description">
                    Upload your first voice note to start this conversation.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:
        for message in messages:
            message_type = message["message_type"]

            created_at = safe_text(
                message.get("created_at", "")
            )

            if message_type == "text":
                content = safe_text(
                    message.get("content", "")
                )

                with st.container(
                    border=True,
                    gap=None,
                    key=f"wa_message_text_{message['id']}",
                ):
                    header_col, delete_col = st.columns(
                        [12, 0.5],
                        vertical_alignment="top",
                    )

                    with header_col:
                        st.markdown(
                            f"""
                            <div class="wa-message-meta">
                                <span>Text message · {created_at}</span>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    with delete_col:
                        render_message_delete_action(
                            message,
                            selected_chat_id,
                        )

                    st.markdown(
                        f"""
                        <div class="wa-text-content">
                            {content}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            elif message_type == "voice":
                audio_path = get_audio_path(
                    message.get("audio_path")
                )

                transcript = (
                    message.get("transcription")
                    or message.get("raw_transcription")
                )

                with st.container(
                    border=True,
                    key=f"wa_voice_{message['id']}",
                ):
                    header_col, delete_col = st.columns(
                        [12, 0.5],
                        vertical_alignment="center",
                    )

                    with header_col:
                        st.markdown(
                            f"""
                            <div class="wa-message-meta">
                                {MIC_ICON_SM}
                                <span>Voice note · {created_at}</span>
                            </div>
                            <div class="wa-message-label">AUDIO MESSAGE</div>
                            """,
                            unsafe_allow_html=True,
                        )

                    with delete_col:
                        render_message_delete_action(
                            message,
                            selected_chat_id,
                        )

                    if audio_path and audio_path.exists():
                        st.audio(
                            str(audio_path)
                        )
                    else:
                        st.warning(
                            "Audio file is missing."
                        )

                    if transcript:
                        with st.expander(
                            "View transcription"
                        ):
                            st.write(transcript)

                    else:
                        st.caption(
                            "No transcription available."
                        )

                    summary_data = message.get(
                        "summary"
                    )

                    summary_rendered = (
                        render_summary_result(summary_data)
                        if summary_data
                        else False
                    )

                    if transcript and not summary_rendered:
                        if st.button(
                            "Retry summarization",
                            key=f"retry_summary_{message['id']}",
                            icon=":material/refresh:",
                        ):
                            try:
                                with st.spinner(
                                    "Generating summary..."
                                ):
                                    generate_and_save_summary(
                                        message_id=message["id"],
                                        transcript=transcript,
                                    )

                            except Exception as summary_error:
                                st.error(
                                    "Could not generate or save the summary: "
                                    f"{summary_error}"
                                )

                            else:
                                st.success(
                                    "Summary generated and saved."
                                )

                                st.rerun()


# =====================================================
# Message Composer
# =====================================================

with st.container(
    key="wa_ask_assistant"
):
    with st.popover(
        "Ask Sawtak about your conversation",
        key=f"ask_conversation_{selected_chat_id}",
        help="Ask a question about this conversation",
        width=480,
    ):
        with st.container(
            key="wa_ask_bubble",
            border=True,
        ):
            render_conversation_assistant(
                selected_chat_id,
                messages,
            )

with st.container(
    key="wa_composer"
):
    attach_col, form_col = st.columns(
        [0.75, 10.75],
        vertical_alignment="center",
    )

    with attach_col:
        with st.popover(
            "Attach",
            help="Attach a voice note",
            icon=":material/attach_file:",
        ):
            uploaded_file = st.file_uploader(
                "Choose an audio file",
                type=[
                    "ogg",
                    "wav",
                    "mp3",
                    "m4a",
                    "flac",
                ],
                key=f"audio_uploader_{selected_chat_id}",
            )

            render_voice_processing(
                uploaded_file,
                selected_chat_id,
                f"process_audio_{selected_chat_id}",
            )

    with form_col:
        with st.form(
            key=f"wa_text_form_{selected_chat_id}",
            clear_on_submit=True,
        ):
            message_col, send_col = st.columns(
                [10, 0.75],
                vertical_alignment="center",
            )

            with message_col:
                message_text = st.text_input(
                    "Message",
                    placeholder="Type a message",
                    key=f"wa_text_message_{selected_chat_id}",
                    label_visibility="collapsed",
                )

            with send_col:
                send_message = st.form_submit_button(
                    "Send",
                    icon=":material/send:",
                    use_container_width=True,
                    type="primary",
                )

        if send_message and message_text.strip():
            add_message(
                chat_id=selected_chat_id,
                message_type="text",
                content=message_text.strip(),
            )

            # Synchronize the new text message with RAG.
            sync_success, sync_result = sync_rag_index()

            if not sync_success:
                st.session_state.last_error = (
                    "Text message was saved, but RAG indexing failed: "
                    f"{sync_result}"
                )

            st.rerun()
