import hashlib
import html
from pathlib import Path

import streamlit as st

from src.config.settings import AUDIO_DIR, PROJECT_ROOT
from src.database.models import (
    add_message,
    delete_chat,
    delete_message,
    get_all_chats,
)
from src.rag.rag_client import sync_rag_index
from src.summarization.service import generate_and_save_summary
from src.ui.icons import CHAT_ICON_LG, MIC_ICON_LG, MIC_ICON_SM
from src.ui.summary_view import render_summary_result
from src.ui.voice_uploader import render_voice_processing


def safe_text(value):
    return html.escape(str(value or ""))


def reset_upload_state():
    st.session_state.processed_upload_tokens = set()
    st.session_state.processed_upload_tokens_by_message = {}


def get_audio_path(audio_path):
    if not audio_path:
        return None

    path = Path(audio_path)
    if not path.is_absolute():
        path = PROJECT_ROOT / path

    return path


def delete_voice_message(message_id, audio_path, chat_id):
    """Delete a voice message from SQLite, clear retry state, and remove audio file."""
    path = get_audio_path(audio_path)
    upload_token = st.session_state.processed_upload_tokens_by_message.get(message_id)
    cleanup_warnings = []

    if path:
        if path.is_symlink():
            raise ValueError("Audio path must not be a symbolic link.")

        resolved_audio_dir = AUDIO_DIR.resolve()
        resolved_path = path.resolve()

        if not resolved_path.is_relative_to(resolved_audio_dir):
            raise ValueError("Audio path is outside the audio directory.")

        if resolved_path.exists() and not resolved_path.is_file():
            raise ValueError("Audio path does not point to a file.")

        if upload_token is None and resolved_path.is_file():
            try:
                audio_hash = hashlib.sha256(path.read_bytes()).hexdigest()
                upload_token = f"{chat_id}_{audio_hash}"
            except OSError as error:
                cleanup_warnings.append(
                    f"Upload retry state could not be reset: {error}"
                )

    deleted = delete_message(message_id)
    if not deleted:
        raise RuntimeError("Message could not be deleted from the database.")

    if upload_token:
        st.session_state.processed_upload_tokens.discard(upload_token)

    st.session_state.processed_upload_tokens_by_message.pop(message_id, None)

    if path and (path.exists() or path.is_symlink()):
        try:
            path.unlink()
        except OSError as error:
            cleanup_warnings.append(f"Audio file could not be removed: {error}")

    if cleanup_warnings:
        st.session_state.last_error = "Message deleted. " + " ".join(cleanup_warnings)


def render_message_delete_action(message, chat_id):
    """Render delete confirmation popover for a single message."""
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

                sync_success, sync_result = sync_rag_index()
                if not sync_success:
                    st.session_state.last_error = (
                        "Message deleted, but RAG indexing failed: "
                        f"{sync_result}"
                    )

            except Exception as error:
                st.error(f"Could not delete message: {error}")
            else:
                st.rerun()


def render_home_empty_state():
    """Render the welcome empty state when no conversation is selected."""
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


def render_chat_header(selected_chat_id, selected_chat_name):
    """Render keyboard shortcut bar and top conversation header with delete option."""
    with st.container(key="wa_keyboard_shortcut"):
        if st.button(
            "Return to conversations",
            key=f"wa_back_to_conversations_{selected_chat_id}",
            shortcut="Esc",
            help="Press Esc to return to conversations",
        ):
            st.session_state.selected_chat_id = None
            st.rerun()

    with st.container(key="wa_chat_topbar"):
        header_col, action_col = st.columns(
            [10, 1],
            vertical_alignment="center",
        )

        with header_col:
            avatar_letter = safe_text(selected_chat_name[:1].upper())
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
                st.caption("Delete this conversation and its messages?")

                if st.button(
                    "Delete chat",
                    key="delete_active_chat",
                    type="primary",
                    width="stretch",
                ):
                    delete_chat(selected_chat_id)

                    sync_success, sync_result = sync_rag_index()
                    if not sync_success:
                        st.session_state.last_error = (
                            "Chat deleted, but RAG indexing failed: "
                            f"{sync_result}"
                        )

                    remaining_chats = get_all_chats()
                    st.session_state.selected_chat_id = (
                        remaining_chats[0]["id"] if remaining_chats else None
                    )
                    reset_upload_state()
                    st.session_state.rag_answers_by_chat.pop(selected_chat_id, None)
                    st.rerun()


def render_messages(messages, selected_chat_id):
    """Render all text and voice messages in the active conversation."""
    with st.container(key="wa_messages"):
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
            return

        for message in messages:
            message_type = message["message_type"]
            created_at = safe_text(message.get("created_at", ""))

            if message_type == "text":
                content = safe_text(message.get("content", ""))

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
                        render_message_delete_action(message, selected_chat_id)

                    st.markdown(
                        f"""
                        <div class="wa-text-content">
                            {content}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            elif message_type == "voice":
                audio_path = get_audio_path(message.get("audio_path"))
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
                        render_message_delete_action(message, selected_chat_id)

                    if audio_path and audio_path.exists():
                        st.audio(str(audio_path))
                    else:
                        st.warning("Audio file is missing.")

                    if transcript:
                        with st.expander("View transcription"):
                            st.write(transcript)
                    else:
                        st.caption("No transcription available.")

                    summary_data = message.get("summary")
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
                                with st.spinner("Generating summary..."):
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
                                st.success("Summary generated and saved.")
                                st.rerun()


def render_composer(selected_chat_id):
    """Render the bottom composer for attaching voice notes or sending text messages."""
    with st.container(key="wa_composer"):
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
                    type=["ogg", "wav", "mp3", "m4a", "flac"],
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
                        width="stretch",
                        type="primary",
                    )

            if send_message and message_text.strip():
                add_message(
                    chat_id=selected_chat_id,
                    message_type="text",
                    content=message_text.strip(),
                )

                sync_success, sync_result = sync_rag_index()
                if not sync_success:
                    st.session_state.last_error = (
                        "Text message was saved, but RAG indexing failed: "
                        f"{sync_result}"
                    )

                st.rerun()
