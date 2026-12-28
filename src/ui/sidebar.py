from datetime import datetime
from html import escape

import streamlit as st

from src.database.models import create_chat, get_chat_summaries

MIC_SVG = (
    '<svg class="wa-inline-icon" width="13" height="13" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/>'
    '<path d="M19 10v2a7 7 0 0 1-14 0v-2"/>'
    '<line x1="12" x2="12" y1="19" y2="22"/>'
    '</svg>'
)


def _format_chat_time(value):
    if not value:
        return ""

    try:
        message_time = datetime.fromisoformat(str(value))
    except ValueError:
        return ""

    days_ago = (datetime.now().date() - message_time.date()).days
    if days_ago == 0:
        return message_time.strftime("%I:%M %p").lstrip("0")
    if days_ago == 1:
        return "Yesterday"
    return message_time.strftime("%b %d")


def render_sidebar():
    if "show_new_chat_form" not in st.session_state:
        st.session_state.show_new_chat_form = False

    if "new_chat_name" not in st.session_state:
        st.session_state.new_chat_name = ""

    if "chat_filter" not in st.session_state:
        st.session_state.chat_filter = "all"

    with st.sidebar:
        heading_col, add_col = st.columns([4.5, 1], vertical_alignment="center")

        with heading_col:
            st.markdown('<div class="wa-chats-title">Chats</div>', unsafe_allow_html=True)

        with add_col:
            if st.button("＋", key="new_chat_button", help="New chat", use_container_width=True):
                st.session_state.show_new_chat_form = not st.session_state.show_new_chat_form
                st.rerun()

        if st.session_state.show_new_chat_form:
            with st.form("new_chat_form", clear_on_submit=True):
                chat_name = st.text_input(
                    "Conversation name",
                    placeholder="Enter chat name...",
                    key="new_chat_name",
                    label_visibility="collapsed",
                )

                form_col, cancel_col = st.columns(2)
                with form_col:
                    create_clicked = st.form_submit_button("Create", use_container_width=True)
                with cancel_col:
                    cancel_clicked = st.form_submit_button("Cancel", use_container_width=True)

                if create_clicked and chat_name.strip():
                    chat_id = create_chat(chat_name.strip())
                    st.session_state.selected_chat_id = chat_id
                    st.session_state.show_new_chat_form = False
                    st.rerun()

                if cancel_clicked:
                    st.session_state.show_new_chat_form = False
                    st.rerun()

        search_query = st.text_input(
            "Search conversations",
            placeholder="Search or start a new chat",
            key="chat_search",
            label_visibility="collapsed",
        )

        filter_all_col, filter_voice_col, _ = st.columns([1.1, 1.3, 2.2])
        with filter_all_col:
            if st.button(
                "All",
                key="chat_filter_all",
                type="primary" if st.session_state.chat_filter == "all" else "secondary",
                use_container_width=True,
            ):
                st.session_state.chat_filter = "all"
        with filter_voice_col:
            if st.button(
                "Voice",
                key="chat_filter_voice",
                type="primary" if st.session_state.chat_filter == "voice" else "secondary",
                use_container_width=True,
            ):
                st.session_state.chat_filter = "voice"

        chats = get_chat_summaries()
        chat_ids = [chat["id"] for chat in chats]

        selected_chat_id = st.session_state.get("selected_chat_id")
        if selected_chat_id not in chat_ids:
            st.session_state.selected_chat_id = None
            selected_chat_id = None

        if search_query.strip():
            query = search_query.strip().casefold()
            chats = [chat for chat in chats if query in chat["name"].casefold()]

        if st.session_state.chat_filter == "voice":
            chats = [chat for chat in chats if chat["message_type"] == "voice"]

        st.markdown('<div class="wa-list-divider"></div>', unsafe_allow_html=True)

        if not chats:
            message = (
                "No voice conversations yet."
                if st.session_state.chat_filter == "voice"
                else "No conversations found."
            )
            st.caption(message)

        for chat in chats:
            chat_id = chat["id"]
            is_selected = chat_id == selected_chat_id
            raw_preview = str(chat.get("preview") or "No messages yet").replace("\n", " ").strip()
            if len(raw_preview) > 42:
                raw_preview = raw_preview[:39].rstrip() + "..."

            is_voice = chat.get("message_type") == "voice"
            preview_html = (
                f"{MIC_SVG}<span>{escape(raw_preview)}</span>"
                if is_voice
                else f"<span>{escape(raw_preview)}</span>"
            )
            timestamp = _format_chat_time(chat.get("last_message_at") or chat.get("created_at"))

            row_key = (
                f"wa_chat_row_selected_{chat_id}"
                if is_selected
                else f"wa_chat_row_{chat_id}"
            )
            with st.container(key=row_key):
                clicked = st.button(
                    chat["name"],
                    key=f"chat_{chat_id}",
                    type="primary" if is_selected else "secondary",
                    use_container_width=True,
                )

                avatar_col, details_col = st.columns([0.9, 4], vertical_alignment="center")

                with avatar_col:
                    initials = "".join(part[0] for part in chat["name"].split() if part)[:2].upper() or "?"
                    st.markdown(
                        f'<div class="wa-avatar">{escape(initials)}</div>',
                        unsafe_allow_html=True,
                    )

                with details_col:
                    name_col, time_col = st.columns([3.5, 1.3], vertical_alignment="center")
                    with name_col:
                        name_class = (
                            "wa-sidebar-chat-name wa-sidebar-chat-name-active"
                            if is_selected
                            else "wa-sidebar-chat-name"
                        )
                        st.markdown(
                            f'<div class="{name_class}">{escape(chat["name"])}</div>',
                            unsafe_allow_html=True,
                        )
                    with time_col:
                        st.markdown(
                            f'<div class="wa-chat-time">{escape(timestamp)}</div>',
                            unsafe_allow_html=True,
                        )

                    st.markdown(
                        f'<div class="wa-chat-preview">{preview_html}</div>',
                        unsafe_allow_html=True,
                    )

            if clicked:
                st.session_state.selected_chat_id = chat_id
                st.session_state.show_new_chat_form = False
                st.session_state.pop("audio_uploader_key", None)
                st.rerun()

        st.markdown('<div class="wa-list-divider"></div>', unsafe_allow_html=True)

        with st.expander("Settings", expanded=False):
            current_theme = st.session_state.get("theme", "dark")
            theme = st.radio(
                "Appearance",
                ["dark", "light"],
                index=0 if current_theme == "dark" else 1,
                format_func=lambda value: "Dark" if value == "dark" else "Light",
                horizontal=True,
            )
            if theme != current_theme:
                st.session_state.theme = theme
                st.rerun()