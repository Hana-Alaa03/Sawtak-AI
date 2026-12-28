import streamlit as st

from src.rag.rag_client import ask_rag_question, ensure_rag_index


def render_conversation_assistant(chat_id, messages):
    """Render the per-chat RAG Q&A assistant inside the Ask Sawtak popover."""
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
                width="stretch",
            )

        if ask_button:
            if not question.strip():
                st.warning("اكتبي سؤالك الأول علشان أقدر أساعدك.")
            else:
                try:
                    with st.spinner("Sawtak is searching your conversation..."):
                        sync_success, sync_error = ensure_rag_index(force_check=True)

                        if not sync_success:
                            raise RuntimeError(
                                f"Knowledge index is unavailable: {sync_error}"
                            )

                        rag_result = ask_rag_question(
                            question=question.strip(),
                            chat_id=chat_id,
                        )

                        st.session_state.rag_answers_by_chat[chat_id] = {
                            "question": question.strip(),
                            "result": rag_result,
                        }

                except Exception as error:
                    st.error(f"Couldn't get an answer: {error}")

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

                        st.markdown(f"**Source {index} · Message #{message_id}**")
                        st.caption(f"{str(message_type).title()} · {created_at}")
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


def render_ask_assistant_popover(chat_id, messages):
    """Render the Ask Sawtak popover button above the message composer."""
    with st.container(key="wa_ask_assistant"):
        with st.popover(
            "Ask Sawtak about your conversation",
            key=f"ask_conversation_{chat_id}",
            help="Ask a question about this conversation",
            width=480,
        ):
            with st.container(key="wa_ask_bubble", border=True):
                render_conversation_assistant(chat_id, messages)
