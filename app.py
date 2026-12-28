import streamlit as st

from src.config.settings import AUDIO_DIR, RAG_API_KEY, RAG_API_URL
from src.database.models import (
    get_all_chats,
    get_chat_messages,
    initialize_database,
)
from src.rag.rag_client import ensure_rag_index
from src.ui.chat_view import (
    render_chat_header,
    render_composer,
    render_home_empty_state,
    render_messages,
)
from src.ui.rag_assistant import render_ask_assistant_popover
from src.ui.sidebar import render_sidebar
from src.ui.styles import apply_chat_styles

# =====================================================
# Configuration & Page Setup
# =====================================================
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
st.set_page_config(
    page_title="Sawtak AI",
    page_icon="S",
    layout="wide",
    initial_sidebar_state="expanded",
)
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
    "rag_sync_checked": False,
    "rag_answers_by_chat": {},
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

def get_chat_name(chat_id):
    for chat in get_all_chats():
        if chat["id"] == chat_id:
            return chat["name"]
    return None

# =====================================================
# Initial RAG Check
# =====================================================
if (
    not st.session_state.rag_sync_checked
    and RAG_API_URL
    and RAG_API_KEY
):
    st.session_state.rag_sync_checked = True
    with st.spinner("Checking Sawtak AI knowledge index..."):
        sync_success, sync_result = ensure_rag_index(force_check=True)
    if not sync_success:
        st.session_state.last_error = (
            f"RAG index could not be synchronized: {sync_result}"
        )

# =====================================================
# Sidebar & Styles
# =====================================================
render_sidebar()
apply_chat_styles(st.session_state.theme)
if st.session_state.last_error:
    st.error(st.session_state.last_error)
    st.session_state.last_error = None

# =====================================================
# Main Chat Area
# =====================================================
selected_chat_id = st.session_state.selected_chat_id

if selected_chat_id is None:
    render_home_empty_state()
    st.stop()
selected_chat_name = get_chat_name(selected_chat_id)
if selected_chat_name is None:
    st.warning("This conversation could not be found.")
    st.stop()

messages = get_chat_messages(selected_chat_id)
render_chat_header(selected_chat_id, selected_chat_name)
render_messages(messages, selected_chat_id)
render_ask_assistant_popover(selected_chat_id, messages)
render_composer(selected_chat_id)