import hashlib
import uuid
from pathlib import Path

import streamlit as st

from src.asr.jais_provider import JaisProvider
from src.config.settings import AUDIO_DIR, PROJECT_ROOT
from src.database.models import add_message
from src.processing.text_normalizer import TextNormalizer
from src.rag.rag_client import sync_rag_index
from src.summarization.service import generate_and_save_summary


@st.cache_resource
def get_asr_provider():
    """Return a cached Jais ASR provider instance."""
    return JaisProvider()


@st.cache_resource
def get_text_normalizer():
    """Return a cached TextNormalizer instance."""
    return TextNormalizer()


def render_voice_processing(uploaded_file, chat_id, process_key):
    """Render voice note preview and execute ASR -> Normalization -> DB -> RAG -> Summary."""
    if not uploaded_file:
        return

    audio_bytes = uploaded_file.getvalue()
    upload_hash = hashlib.sha256(audio_bytes).hexdigest()
    upload_token = f"{chat_id}_{upload_hash}"

    st.audio(audio_bytes)
    st.caption(f"Selected file: {uploaded_file.name}")

    if upload_token in st.session_state.processed_upload_tokens:
        st.success("This audio has already been processed in this conversation.")
        return

    if not st.button(
        "Process & Save Voice Note",
        type="primary",
        width="stretch",
        key=process_key,
    ):
        return

    audio_path = None
    message_saved = False

    try:
        audio_extension = Path(uploaded_file.name).suffix.lower() or ".wav"
        audio_filename = f"{uuid.uuid4().hex}{audio_extension}"
        audio_path = AUDIO_DIR / audio_filename
        audio_path.write_bytes(audio_bytes)

        relative_audio_path = audio_path.relative_to(PROJECT_ROOT).as_posix()

        # 1. ASR
        with st.spinner("Transcribing your voice note..."):
            asr_provider = get_asr_provider()
            asr_result = asr_provider.transcribe(str(audio_path))

        raw_transcript = asr_result["transcript"]
        if not raw_transcript or not raw_transcript.strip():
            raise ValueError("ASR returned an empty transcript.")

        # 2. Text normalization
        with st.spinner("Formatting the transcript..."):
            normalizer = get_text_normalizer()
            normalized_transcript = normalizer.normalize(raw_transcript)

        if not normalized_transcript or not normalized_transcript.strip():
            raise ValueError("Normalized transcript is empty.")

        # 3. Save voice message
        with st.spinner("Saving your voice note..."):
            message_id = add_message(
                chat_id=chat_id,
                message_type="voice",
                audio_path=relative_audio_path,
                raw_transcription=raw_transcript,
                transcription=normalized_transcript,
            )

        message_saved = True
        st.session_state.processed_upload_tokens.add(upload_token)
        st.session_state.processed_upload_tokens_by_message[message_id] = upload_token

        # 4. Update RAG index
        with st.spinner("Updating your conversation knowledge..."):
            sync_success, sync_result = sync_rag_index()

        if not sync_success:
            st.session_state.last_error = (
                "Voice note was saved, but RAG indexing failed: "
                f"{sync_result}"
            )

        # 5. Gemini summarization
        try:
            with st.spinner("Generating your summary with Gemini..."):
                generate_and_save_summary(
                    message_id=message_id,
                    transcript=normalized_transcript,
                )

            st.success("Voice note transcribed, summarized, validated, and saved.")

        except Exception as summary_error:
            st.session_state.last_error = (
                "The voice note and transcript were saved, "
                f"but summarization failed: {summary_error}"
            )

        if message_saved:
            st.rerun()

    except Exception as error:
        if audio_path and not message_saved and audio_path.exists():
            audio_path.unlink()

        st.error(f"Audio processing failed: {error}")
