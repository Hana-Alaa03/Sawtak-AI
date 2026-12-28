import streamlit as st


def apply_chat_styles(theme):
    if theme == "dark":
        background = "#0b141a"
        sidebar_bg = "#111b21"
        header_bg = "#202c33"
        text = "#e9edef"
        muted = "#8696a0"
        incoming = "#202c33"
        outgoing = "#005c4b"
        border = "#222e35"
        accent = "#00a884"
        input_bg = "#202c33"
        selected = "#2a3942"
        hover = "#202c33"
        pattern = "rgba(233, 237, 239, 0.03)"
        panel = "#202c33"
        danger = "#ef5350"
        color_scheme = "dark"
    else:
        background = "#efeae2"
        sidebar_bg = "#ffffff"
        header_bg = "#f0f2f5"
        text = "#111b21"
        muted = "#667781"
        incoming = "#ffffff"
        outgoing = "#d9fdd3"
        border = "#e9edef"
        accent = "#00a884"
        input_bg = "#f0f2f5"
        selected = "#f0f2f5"
        hover = "#f5f6f6"
        pattern = "rgba(17, 27, 33, 0.04)"
        panel = "#ffffff"
        danger = "#d32f2f"
        color_scheme = "light"

    st.markdown(
        f"""
        <style>
        :root {{
            --wa-background: {background};
            --wa-sidebar: {sidebar_bg};
            --wa-header: {header_bg};
            --wa-text: {text};
            --wa-muted: {muted};
            --wa-incoming: {incoming};
            --wa-outgoing: {outgoing};
            --wa-border: {border};
            --wa-accent: {accent};
            --wa-input: {input_bg};
            --wa-selected: {selected};
            --wa-hover: {hover};
            --wa-pattern: {pattern};
            --wa-panel: {panel};
            --wa-danger: {danger};
            --wa-color-scheme: {color_scheme};
            --wa-main-gap: clamp(1rem, 2vw, 2rem);
        }}

        html, body, .stApp {{
            background: var(--wa-background);
            color: var(--wa-text);
            font-family: "Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif;
        }}

        [data-testid="stHeader"] {{
            height: 3rem !important;
            min-height: 3rem !important;
            overflow: visible !important;
            background: var(--wa-background) !important;
            border: 0 !important;
        }}

        [data-testid="stToolbar"] {{
            height: 3rem !important;
            min-height: 3rem !important;
            overflow: visible !important;
        }}

        [data-testid="stExpandSidebarButton"] {{
            position: fixed !important;
            top: 8px;
            left: 8px;
            z-index: 1000;
        }}

        /* ================= Sidebar ================= */
        [data-testid="stSidebar"]:not([data-collapsed="true"]) {{
            background-color: var(--wa-sidebar);
            border-right: 1px solid var(--wa-border);
            min-width: 280px !important;
            max-width: 340px !important;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            background-color: var(--wa-sidebar);
        }}

        [data-testid="stSidebarContent"] {{
            padding: 0.2rem 0.75rem 1rem !important;
        }}

        [data-testid="stSidebarHeader"] {{
            position: relative;
            height: 0 !important;
            min-height: 0 !important;
            overflow: visible !important;
        }}

        [data-testid="stSidebarCollapseButton"] {{
            position: fixed !important;
            top: 0;
            left: 8px;
            right: auto;
            width: 28px;
            height: 28px;
            z-index: 1000;
        }}

        [data-testid="stSidebar"] {{
            color: var(--wa-text);
        }}

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {{
            color: var(--wa-text);
        }}

        .wa-sidebar-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0.25rem 0.25rem 0.5rem;
        }}

        .wa-chats-title {{
            color: var(--wa-text);
            font-size: 22px;
            font-weight: 700;
            letter-spacing: -0.02em;
            margin: 0;
        }}

        /* Search Input */
        [data-testid="stSidebar"] .st-key-chat_search input {{
            background: var(--wa-input) !important;
            border: 1px solid transparent !important;
            border-radius: 8px !important;
            padding: 0.55rem 0.9rem !important;
            font-size: 14px !important;
            color: var(--wa-text) !important;
        }}

        [data-testid="stSidebar"] .st-key-chat_search input:focus {{
            border-color: var(--wa-accent) !important;
            outline: none !important;
        }}

        /* Filter Pills (All / Voice) */
        [data-testid="stSidebar"] .st-key-chat_filter_all .stButton button,
        [data-testid="stSidebar"] .st-key-chat_filter_voice .stButton button {{
            min-height: 32px !important;
            height: 32px !important;
            padding: 0 14px !important;
            border-radius: 16px !important;
            font-size: 13px !important;
            font-weight: 500 !important;
            justify-content: center !important;
            background: var(--wa-input) !important;
            color: var(--wa-muted) !important;
            border: 1px solid transparent !important;
        }}

        [data-testid="stSidebar"] .st-key-chat_filter_all .stButton button[kind="primary"],
        [data-testid="stSidebar"] .st-key-chat_filter_voice .stButton button[kind="primary"] {{
            background: rgba(0, 168, 132, 0.16) !important;
            color: var(--wa-accent) !important;
            border: 1px solid rgba(0, 168, 132, 0.35) !important;
        }}

        /* New Chat Circular Button */
        [data-testid="stSidebar"] .st-key-new_chat_button button {{
            width: 38px !important;
            min-width: 38px !important;
            height: 38px !important;
            min-height: 38px !important;
            padding: 0 !important;
            border-radius: 50% !important;
            background: var(--wa-accent) !important;
            color: #ffffff !important;
            border: none !important;
            font-size: 20px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }}

        [data-testid="stSidebar"] .st-key-new_chat_button button p {{
            color: #ffffff !important;
            margin: 0 !important;
            line-height: 3 !important;
        }}

        .wa-list-divider {{
            border-top: 1px solid var(--wa-border);
            margin: 0.65rem 0 0.35rem;
        }}

        /* Chat Row Styling */
        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] {{
            position: relative;
            min-height: 68px;
            padding: 0.4rem 0.4rem 0.75rem;
            border-radius: 10px;
            transition: background-color 0.15s ease;
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"]::after {{
            content: "";
            position: absolute;
            bottom: 0.15rem;
            left: 60px;
            right: 0.4rem;
            border-bottom: 1px solid var(--wa-border);
            pointer-events: none;
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"]:hover {{
            background-color: var(--wa-hover);
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_selected_"] {{
            background-color: var(--wa-selected);
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] [class*="st-key-chat_"] {{
            position: absolute !important;
            inset: 0 !important;
            z-index: 5 !important;
            width: 100% !important;
            height: 100% !important;
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] [class*="st-key-chat_"] [data-testid="stButton"],
        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] [class*="st-key-chat_"] button {{
            width: 100% !important;
            height: 100% !important;
            min-height: 100% !important;
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            color: transparent !important;
            cursor: pointer !important;
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] [class*="st-key-chat_"] button p {{
            color: transparent !important;
            font-size: 0 !important;
            margin: 0 !important;
        }}

        [data-testid="stSidebar"] [class*="st-key-wa_chat_row_"] [class*="st-key-chat_"] button:focus-visible {{
            outline: 2px solid var(--wa-accent) !important;
            outline-offset: -2px;
        }}

        .wa-sidebar-chat-name {{
            overflow: hidden;
            color: var(--wa-text);
            font-size: 15px;
            font-weight: 600;
            text-overflow: ellipsis;
            white-space: nowrap;
        }}

        .wa-sidebar-chat-name-active {{
            color: var(--wa-accent);
        }}

        [data-testid="stSidebar"] .wa-avatar {{
            width: 46px;
            height: 46px;
            font-size: 16px;
            background: var(--wa-accent);
            color: #ffffff;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            flex-shrink: 0;
        }}

        .wa-chat-time {{
            color: var(--wa-muted);
            font-size: 11px;
            text-align: right;
            white-space: nowrap;
            padding-top: 2px;
        }}

        .wa-chat-preview {{
            display: flex;
            align-items: center;
            gap: 5px;
            overflow: hidden;
            color: var(--wa-muted);
            font-size: 13px;
            line-height: 1.3;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-top: 5px;
            padding-bottom: 4px;
        }}

        .wa-inline-icon {{
            display: inline-flex;
            align-items: center;
            vertical-align: middle;
            flex-shrink: 0;
        }}

        /* ================= Main Area ================= */
        .block-container {{
            padding: 128px var(--wa-main-gap) 24px;
            max-width: none;
        }}

        .st-key-wa_chat_topbar {{
            position: fixed;
            top: 3.25rem;
            left: calc(min(340px, max(300px, 26vw)) + var(--wa-main-gap));
            right: var(--wa-main-gap);
            width: auto !important;
            max-width: none !important;
            z-index: 50;
            padding: 0.2rem 0;
            background: var(--wa-background);
        }}

        body:has([data-testid="stSidebar"][data-collapsed="true"]) .st-key-wa_chat_topbar {{
            left: 1rem;
        }}

        .st-key-wa_keyboard_shortcut {{
            position: fixed !important;
            left: -10000px !important;
            top: 0 !important;
            width: 1px !important;
            height: 1px !important;
            overflow: hidden !important;
        }}

        [data-testid="stLayoutWrapper"]:has(.st-key-wa_keyboard_shortcut) {{
            position: fixed !important;
            left: -10000px !important;
            top: 0 !important;
            width: 1px !important;
            height: 0 !important;
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            overflow: hidden !important;
        }}

        .st-key-wa_messages {{
            max-height: max(80px, calc(100dvh - 270px));
            overflow-y: auto;
            overscroll-behavior: contain;
            scrollbar-width: thin;
        }}

        [data-testid="stMain"] {{
            background-color: var(--wa-background);
            background-image: radial-gradient(
                var(--wa-pattern) 1px,
                transparent 1px
            );
            background-size: 20px 20px;
        }}

        .wa-chat-header {{
            background: var(--wa-header);
            border-radius: 12px;
            min-height: 62px;
            box-sizing: border-box;
            padding: 10px 16px;
            margin-bottom: 0;
            display: flex;
            align-items: center;
            gap: 12px;
            border: 1px solid var(--wa-border);
        }}

        .wa-avatar {{
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: var(--wa-accent);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 17px;
            font-weight: 700;
            flex-shrink: 0;
        }}

        .wa-chat-name {{
            color: var(--wa-text);
            font-size: 16px;
            font-weight: 600;
        }}

        .wa-chat-status {{
            color: var(--wa-muted);
            font-size: 12px;
            margin-top: 1px;
        }}

        .wa-message {{
            padding: 10px 14px;
            border-radius: 10px;
            margin: 6px 0 10px;
            max-width: min(82%, 700px);
            width: fit-content;
            overflow-wrap: anywhere;
            border: 1px solid var(--wa-border);
            color: var(--wa-text);
            line-height: 1.55;
            font-size: 14px;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.12);
        }}

        .wa-incoming {{
            background: var(--wa-incoming);
            margin-right: auto;
            border-top-left-radius: 2px;
        }}

        .wa-outgoing {{
            background: var(--wa-outgoing);
            margin-left: auto;
            border-top-right-radius: 2px;
        }}

        .wa-message-meta {{
            display: flex;
            align-items: center;
            gap: 5px;
            color: var(--wa-muted);
            font-size: 11px;
            margin-bottom: 4px;
        }}

        .wa-message-label {{
            color: var(--wa-accent);
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.04em;
        }}

        .wa-home-empty,
        .wa-empty {{
            text-align: center;
            padding: 3rem 1.5rem;
            color: var(--wa-muted);
        }}

        .wa-home-empty {{
            min-height: calc(100vh - 150px);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }}

        .wa-empty-icon {{
            width: 84px;
            height: 84px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            margin-bottom: 1.25rem;
            border-radius: 50%;
            background: var(--wa-panel);
            color: var(--wa-accent);
            border: 1px solid var(--wa-border);
        }}

        .wa-empty-title {{
            font-size: 22px;
            font-weight: 600;
            color: var(--wa-text);
            margin-bottom: 6px;
        }}

        .wa-empty-description {{
            font-size: 13.5px;
            color: var(--wa-muted);
            line-height: 1.6;
        }}

        /* Composer & Uploader */
        .wa-composer-heading {{
            display: flex;
            align-items: center;
            gap: 8px;
            margin-top: 0;
        }}

        .wa-heading-mic {{
            display: inline-flex;
            color: var(--wa-accent);
        }}

        .st-key-wa_composer [data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--wa-panel);
            border-color: var(--wa-border);
            border-radius: 14px;
            padding: 0.5rem 1rem;
        }}

        [data-testid="stFileUploader"] {{
            background: var(--wa-input);
            border: 1px dashed var(--wa-border);
            border-radius: 10px;
            padding: 8px;
        }}

        [data-testid="stPopover"] button[kind="secondary"] {{
            width: 40px;
            height: 40px;
            min-height: 40px;
            padding: 0;
            border-radius: 50%;
            background: var(--wa-header);
            color: var(--wa-danger);
            border: 1px solid var(--wa-border);
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        [data-testid="stPopover"] button div[aria-hidden="true"] {{
            display: none !important;
        }}

        .st-key-wa_chat_topbar [data-testid="stPopoverButton"] {{
            transform: translateY(8px);
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .st-key-wa_chat_topbar [data-testid="stPopoverButton"] p {{
            position: absolute !important;
            width: 1px !important;
            height: 1px !important;
            padding: 0 !important;
            margin: -1px !important;
            overflow: hidden !important;
            clip: rect(0, 0, 0, 0) !important;
            white-space: nowrap !important;
            border: 0 !important;
        }}

        .st-key-wa_chat_topbar [data-testid="stPopoverButton"] [data-testid="stIconMaterial"] {{
            font-size: 16px !important;
            line-height: 3 !important;
            margin-left: 3px;
        }}

        .st-key-delete_active_chat .stButton button {{
            background: var(--wa-danger);
            color: #ffffff;
            border: none;
        }}

        [data-testid="stExpander"] {{
            border: 1px solid var(--wa-border);
            border-radius: 10px;
            background: var(--wa-panel);
        }}

        hr {{
            border-color: var(--wa-border);
        }}

        /* ================= Voice Messages ================= */

        [class*="st-key-wa_voice_"] {{
            background: var(--wa-incoming);
            border: 1px solid var(--wa-border);
            border-radius: 12px;
            padding: 10px 14px;
            margin: 8px 35px 13px;
            max-width: min(82%, 700px);
        }}

        [class*="st-key-wa_message_text_"] {{
            box-sizing: border-box;
            width: 100%;
            max-width: min(82%, 700px);
            margin: 8px 35px 13px auto;
            padding: 10px 14px;
            background: var(--wa-outgoing);
            border: 1px solid var(--wa-border);
            border-radius: 12px;
            color: var(--wa-text);
        }}

        [class*="st-key-message_delete_"] button {{
            width: 32px !important;
            min-width: 32px !important;
            height: 32px !important;
            min-height: 32px !important;
            padding: 0 !important;
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
        }}

        [class*="st-key-message_delete_"] button:hover {{
            background: transparent !important;
        }}

        .wa-text-content {{
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding: 6px 0 10px;
            text-align: right;
            overflow-wrap: anywhere;
            line-height: 1.55;
            font-size: 14px;
            color: var(--wa-text);
        }}

        .wa-text-content p {{
            width: 100%;
            margin: 0;
            text-align: right;
        }}

        [class*="st-key-wa_voice_"] [data-testid="stAudio"] {{
            width: 100%;
        }}

        [class*="st-key-wa_voice_"] [data-testid="stExpander"] {{
            margin-top: 8px;
        }}

        /* ================= Composer ================= */

        .st-key-wa_ask_assistant {{
            position: fixed;
            left: calc(min(340px, max(300px, 26vw)) + var(--wa-main-gap));
            right: var(--wa-main-gap);
            bottom: calc(0.75rem + 60px + 0.5rem);
            width: auto !important;
            max-width: none !important;
            z-index: 41;
            display: flex;
            align-items: flex-end;
            margin: 0 !important;
            padding: 0 !important;
            pointer-events: none;
        }}

        .st-key-wa_ask_assistant [data-testid="stPopover"] {{
            margin: 0 !important;
            pointer-events: auto;
        }}

        .st-key-wa_ask_assistant [data-testid="stPopoverButton"] {{
            width: auto !important;
            min-width: 0 !important;
            height: 38px !important;
            min-height: 38px !important;
            padding: 0 0.75rem !important;
            border: 1px solid #facc15 !important;
            border-radius: 10px !important;
            background: #facc15 !important;
            color: #17212b !important;
            box-shadow: none !important;
            font-weight: 600 !important;
        }}

        .st-key-wa_ask_assistant [data-testid="stPopoverButton"]:hover {{
            border-color: #fde047 !important;
            background: #fde047 !important;
            color: #17212b !important;
        }}

        .st-key-wa_ask_assistant [data-testid="stPopoverButton"] p {{
            margin: 0 !important;
            white-space: nowrap;
            color: #17212b !important;
            font-weight: 600 !important;
        }}

        .st-key-wa_ask_bubble [data-testid="InputInstructions"] {{
            display: none !important;
        }}

        .st-key-wa_ask_bubble [data-testid="stVerticalBlockBorderWrapper"] {{
            position: relative;
            overflow: visible !important;
            padding: 1.1rem !important;
            border: 1px solid var(--wa-accent) !important;
            border-radius: 18px 18px 18px 8px !important;
            background: var(--wa-header) !important;
        }}

        .st-key-wa_ask_bubble [data-testid="stVerticalBlockBorderWrapper"]::after {{
            content: "";
            position: absolute;
            right: 24px;
            bottom: -11px;
            width: 0;
            height: 0;
            border-top: 12px solid var(--wa-header);
            border-left: 12px solid transparent;
        }}

        .st-key-wa_composer {{
            position: fixed;
            left: calc(min(340px, max(300px, 26vw)) + var(--wa-main-gap));
            right: var(--wa-main-gap);
            bottom: 0.75rem;
            width: auto !important;
            max-width: none !important;
            z-index: 40;
            background: var(--wa-panel);
            border: 1px solid var(--wa-border);
            border-radius: 28px;
            padding: 6px 14px;
            height: 60px !important;
            box-sizing: border-box;
            margin-top: 12px;
            box-shadow: 0 2px 12px rgba(0, 0, 0, 0.18);
        }}

        body:has([data-testid="stSidebar"][data-collapsed="true"]) .st-key-wa_composer {{
            left: 1rem;
        }}

        body:has([data-testid="stSidebar"][data-collapsed="true"]) .st-key-wa_ask_assistant {{
            left: 1rem;
        }}

        .st-key-wa_composer [data-testid="stTextInput"] input {{
            min-height: 46px;
            background: transparent !important;
            border: 0 !important;
            border-radius: 0 !important;
            color: var(--wa-text) !important;
            padding: 0 10px !important;
            box-shadow: none !important;
        }}

        .st-key-wa_composer [data-testid="stTextInput"] input:focus {{
            outline: none !important;
            box-shadow: none !important;
        }}

        .st-key-wa_composer [data-testid="InputInstructions"] {{
            display: none !important;
        }}

        .st-key-wa_composer [data-testid="stTextInputRootElement"] {{
            background: transparent !important;
            border: 0 !important;
            border-radius: 0 !important;
            box-shadow: none !important;
        }}

        .st-key-wa_composer [data-testid="stForm"] {{
            min-height: 0 !important;
            margin: 0 !important;
            padding: 0 !important;
            background: transparent !important;
            border: 0 !important;
        }}

        .st-key-wa_composer [data-testid="stPopover"] {{
            position: absolute !important;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            z-index: 2;
        }}

        .st-key-wa_composer [data-testid="stColumn"] {{
            position: relative;
            min-height: 42px;
        }}

        .st-key-wa_composer [data-testid="stHorizontalBlock"] {{
            column-gap: 0.25rem !important;
            gap: 0.25rem !important;
        }}

        .st-key-wa_composer [data-testid="stFormSubmitButton"] {{
            width: 42px !important;
            min-width: 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border-radius: 50% !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            background: transparent !important;
            border: 0 !important;
            color: var(--wa-text) !important;
        }}

        .st-key-wa_composer [data-testid="stFormSubmitButton"]:hover {{
            background: var(--wa-header) !important;
        }}

        .st-key-wa_composer [data-testid="stFormSubmitButton"] button {{
            width: 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            padding: 0 !important;
            border: 0 !important;
            border-radius: 50% !important;
            background: transparent !important;
            color: var(--wa-text) !important;
            box-shadow: none !important;
        }}

        .st-key-wa_composer [data-testid="stFormSubmitButton"] button:hover {{
            background: var(--wa-header) !important;
        }}

        .st-key-wa_composer [data-testid="stPopoverButton"] {{
            width: 42px !important;
            min-width: 42px !important;
            height: 42px !important;
            min-height: 42px !important;
            background: transparent !important;
            border: 0 !important;
            color: var(--wa-muted) !important;
            box-shadow: none !important;
        }}

        .st-key-wa_composer [data-testid="stPopoverButton"]:hover {{
            background: var(--wa-header) !important;
            color: var(--wa-text) !important;
        }}

        .st-key-wa_composer [data-testid="stPopoverButton"] p,
        .st-key-wa_composer [data-testid="stFormSubmitButton"] p {{
            position: absolute !important;
            width: 1px !important;
            height: 1px !important;
            padding: 0 !important;
            margin: -1px !important;
            overflow: hidden !important;
            clip: rect(0, 0, 0, 0) !important;
            white-space: nowrap !important;
            border: 0 !important;
        }}

        .st-key-wa_composer [data-testid="stPopoverButton"] [data-testid="stIconMaterial"],
        .st-key-wa_composer [data-testid="stFormSubmitButton"] [data-testid="stIconMaterial"] {{
            font-size: 22px !important;
            line-height: 1 !important;
        }}

        @media (max-width: 700px) {{
            .st-key-wa_chat_topbar {{
                left: 1rem;
                right: 1rem;
            }}

            .st-key-wa_composer {{
                left: 1rem;
                right: 1rem;
            }}

            .st-key-wa_ask_assistant {{
                left: 1rem;
                right: 1rem;
            }}
        }}

        .st-key-wa_composer [data-testid="stFileUploader"] {{
            background: var(--wa-input);
            border: 1px dashed var(--wa-border);
            border-radius: 10px;
            padding: 10px;
        }}

        .st-key-wa_composer [data-testid="stAudio"] {{
            width: 100%;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )