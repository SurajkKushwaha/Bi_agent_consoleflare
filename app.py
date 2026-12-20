import json
import uuid
from datetime import datetime
from pathlib import Path
from time import perf_counter

import streamlit as st

from agent import agent


CHATS_FILE = Path("chats.json")
LOGO = "assets/consoleflare_logo.png"

st.set_page_config(
    page_title="BI Agent | ConsoleFlare",
    page_icon="📊",
    layout="centered",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap');

    :root {
        --background: #0d0f12;
        --foreground: #ffffff;
        --muted: #a7a7a7;
        --brand: #7833fe;
        --brand-dark: #652bd6;
        --brand-soft: #c7aaff;
        --brand-secondary: #ffd21f;
        --surface: #1a1a1a;
        --surface-soft: #2a2a2a;
        --font: "DM Sans", Inter, system-ui, "Segoe UI", sans-serif;
    }

    html, body, .stApp, .stMarkdown, p, li, h1, h2, h3, h4, label,
    button, input, textarea, [data-testid="stChatInput"] textarea {
        font-family: var(--font) !important;
    }

    .stApp { background: var(--background); }
    header[data-testid="stHeader"] { background: transparent; }
    .stAppDeployButton, #MainMenu { display: none; }
    .block-container {
        padding-top: 2.2rem;
        padding-bottom: 6rem;
        max-width: 820px;
    }

    section[data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--surface-soft);
    }
    section[data-testid="stSidebar"] .stButton button {
        justify-content: flex-start;
        border-radius: 10px;
        border: 1px solid transparent;
        background: transparent;
        color: var(--foreground);
        min-height: 40px;
    }
    section[data-testid="stSidebar"] .stButton button p {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        text-align: left;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        background: var(--surface-soft);
        border-color: var(--surface-soft);
    }
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: rgba(120, 51, 254, .18);
        border-color: var(--brand);
        color: var(--brand-soft);
    }
    .side-label {
        color: var(--muted);
        font-size: 12px;
        font-weight: 500;
        margin: 18px 0 6px;
    }
    .side-foot {
        color: var(--muted);
        font-size: 12px;
        margin-top: 24px;
        line-height: 1.5;
    }
    .st-key-new_chat button {
        justify-content: center !important;
        background: var(--brand) !important;
        border-color: var(--brand) !important;
        font-weight: 700;
    }
    .st-key-new_chat button:hover {
        background: var(--brand-dark) !important;
    }

    .cf-header { margin-bottom: 18px; }
    .cf-pill {
        display: inline-block;
        background: var(--brand-secondary);
        color: #0d0f12;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
    }
    .cf-title {
        font-size: 34px;
        font-weight: 700;
        line-height: 1.1;
        margin: 10px 0 6px;
    }
    .cf-title span { color: var(--brand-soft); }
    .cf-sub { color: var(--muted); font-size: 16px; margin: 0; }

    .st-key-suggestions .stButton button {
        width: 100%;
        min-height: 64px;
        text-align: left;
        justify-content: flex-start;
        background: var(--surface);
        border: 1px solid var(--surface-soft);
        border-radius: 14px;
        padding: 12px 16px;
        color: var(--foreground);
    }
    .st-key-suggestions .stButton button:hover {
        border-color: var(--brand);
        background: #1f1730;
    }

    [data-testid="stChatMessage"] {
        background: var(--surface);
        border: 1px solid var(--surface-soft);
        border-radius: 16px;
        padding: 14px 16px;
        margin-bottom: 12px;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: rgba(120, 51, 254, .14);
        border-color: rgba(120, 51, 254, .45);
    }
    [data-testid="stChatMessageAvatarAssistant"] {
        background: var(--brand);
        color: white;
    }
    [data-testid="stChatMessageAvatarUser"] {
        background: var(--brand-secondary);
        color: #0d0f12;
    }
    [data-testid="stChatMessage"] code { color: var(--brand-soft); }
    [data-testid="stExpander"] details {
        border-color: var(--surface-soft);
        border-radius: 10px;
    }
    [data-testid="stBottom"] > div { background: var(--background); }
    [data-testid="stChatInput"] {
        border-radius: 14px;
        border: 1px solid var(--surface-soft);
        background: var(--surface);
    }
    [data-testid="stChatInput"]:focus-within { border-color: var(--brand); }
    </style>
    """,
    unsafe_allow_html=True,
)


TEXT = {
    "English": {
        "sub": "Ask questions about your business data in plain language. I find the data, run the queries and explain what I see.",
        "lang": "Answer language",
        "new": "New chat",
        "history": "Previous chats",
        "empty": "No chats yet.",
        "try": "Try one of these",
        "input": "Ask about sales, targets, promotions, reviews...",
        "thinking": "Reading your question…",
        "schema": "Checking the table details…",
        "query": "Running the query…",
        "interpret": "Reading the result…",
        "followup": "Ask a follow-up about this answer…",
        "elapsed": "Answered in {:.1f} s",
        "sql": "Show SQL",
        "error": "Something went wrong:",
        "foot": "Read-only access. You can view the SQL used under each data answer.",
        "examples": [
            "What was total revenue by month in 2018?",
            "Why did revenue drop in June compared to May?",
            "Which regions missed their target in June 2018?",
            "Are late deliveries affecting review scores?",
        ],
    },
    "Hinglish": {
        "sub": "Apne business data ke baare mein simple language mein sawaal poochiye. Main data dhoondh kar, query chala kar, result samjhaunga.",
        "lang": "Jawab ki language",
        "new": "Nayi chat",
        "history": "Pichhli chats",
        "empty": "Abhi tak koi chat nahi.",
        "try": "Inme se koi try kijiye",
        "input": "Sales, targets, promotions, reviews ke baare mein poochiye...",
        "thinking": "Aapka sawaal padh raha hoon…",
        "schema": "Table ki details dekh raha hoon…",
        "query": "Query chal rahi hai…",
        "interpret": "Result dekh raha hoon…",
        "followup": "Is jawab par agla sawaal poochiye…",
        "elapsed": "Jawab {:.1f} s mein mila",
        "sql": "SQL dekhiye",
        "error": "Kuch galat ho gaya:",
        "foot": "Sirf read-only access. Data wale jawab ke neeche aap SQL dekh sakte hain.",
        "examples": [
            "2018 mein har mahine ka total revenue kitna tha?",
            "June mein May ke comparison mein revenue kyun gira?",
            "June 2018 mein kaun se regions ne target miss kiya?",
            "Kya late delivery se review score par asar pada?",
        ],
    },
}

LANG_INSTRUCTION = {
    "English": "Answer in simple English.",
    "Hinglish": (
        "Answer in Hinglish: Hindi written in English letters, the way people "
        "chat in India. For example: 'June mein revenue 8% kam hua'. "
        "Keep numbers, months, region names and business terms like revenue "
        "and target in English."
    ),
}


def load_chats():
    if CHATS_FILE.exists():
        return json.loads(CHATS_FILE.read_text(encoding="utf-8"))
    return {}


def save_chats():
    CHATS_FILE.write_text(
        json.dumps(st.session_state.chats, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def start_new_chat():
    st.session_state.current_id = str(uuid.uuid4())


if "lang" not in st.session_state:
    st.session_state.lang = "English"

if "chats" not in st.session_state:
    st.session_state.chats = load_chats()

if "current_id" not in st.session_state:
    start_new_chat()


# Sidebar
try:
    st.logo(LOGO, size="large")
except TypeError:
    st.logo(LOGO)

with st.sidebar:

    st.divider()
    st.markdown("**Connected data**")

    sources = [
            ("🗄️", "SQL database", "Orders, customers, products, sellers, items and payments"),
            ("📗", "Excel", "Monthly revenue targets and region mapping"),
            ("📊", "Google Sheets", "Promotion calendar"),
            ("📄", "CSV", "Customer reviews"),
                    ]

    for icon, source, description in sources:
            st.markdown(f"{icon} **{source}**")
            st.caption(description)

    st.radio(
        TEXT[st.session_state.lang]["lang"],
        ["English", "Hinglish"],
        key="lang",
        horizontal=True,
    )
    t = TEXT[st.session_state.lang]

    if st.button(
        t["new"],
        key="new_chat",
        icon=":material/add:",
        use_container_width=True,
    ):
        start_new_chat()
        st.rerun()

    st.markdown(
        f'<div class="side-label">{t["history"]}</div>',
        unsafe_allow_html=True,
    )

    chats = st.session_state.chats
    current_id = st.session_state.current_id

    if not chats:
        st.caption(t["empty"])

    for chat_id, chat in sorted(
        chats.items(),
        key=lambda item: item[1]["created"],
        reverse=True,
    ):
        is_current = chat_id == current_id
        open_col, delete_col = st.columns([6, 1], vertical_alignment="center")

        if open_col.button(
            chat["title"],
            key=f"open_{chat_id}",
            use_container_width=True,
            type="primary" if is_current else "secondary",
        ):
            st.session_state.current_id = chat_id
            st.rerun()

        if delete_col.button(
            "",
            key=f"del_{chat_id}",
            icon=":material/delete:",
            help="Delete",
        ):
            del chats[chat_id]
            save_chats()
            if is_current:
                start_new_chat()
            st.rerun()


    st.markdown(
        f'<div class="side-foot">{t["foot"]}</div>',
        unsafe_allow_html=True,
    )


def get_reply(question, thread_id, progress):
    """Read updates for this turn. The thread ID gives the agent its chat memory."""
    queries = []
    answer = ""

    updates = agent.stream(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="updates",
    )

    for update in updates:
        for step in update.values():
            if not isinstance(step, dict):
                continue

            for msg in step.get("messages", []):
                if msg.type == "tool":
                    progress.caption(t["interpret"])
                    continue

                if msg.type != "ai":
                    continue

                if msg.tool_calls:
                    for call in msg.tool_calls:
                        if call["name"] == "run_sql":
                            queries.append(call["args"]["query"])
                            progress.caption(t["query"])
                        else:
                            progress.caption(t["schema"])
                else:
                    answer = msg.content if isinstance(msg.content, str) else msg.text

    if not answer:
        raise RuntimeError("The agent finished without a reply.")

    return answer, queries


def show_message(message):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sql"):
            with st.expander(t["sql"], icon=":material/code:"):
                for query in message["sql"]:
                    st.code(query, language="sql")

        if "seconds" in message:
            st.caption(t["elapsed"].format(message["seconds"]))


# Current conversation
current_id = st.session_state.current_id
current_messages = chats.get(current_id, {}).get("messages", [])

st.markdown(
    f"""
    <div class="cf-header">
        <span class="cf-pill">AI Data Analyst</span>
        <div class="cf-title">Business Intelligence <span>Agent</span></div>
        <p class="cf-sub">{t["sub"]}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if not current_messages:
    st.markdown(
        f'<div class="side-label">{t["try"]}</div>',
        unsafe_allow_html=True,
    )
    with st.container(key="suggestions"):
        columns = st.columns(2)
        for index, example in enumerate(t["examples"]):
            if columns[index % 2].button(
                example,
                key=f"ex_{index}",
                use_container_width=True,
            ):
                st.session_state.pending = example
                st.rerun()

for message in current_messages:
    show_message(message)


# Send a new question or follow-up
question = st.chat_input(t["followup"] if current_messages else t["input"])

if "pending" in st.session_state:
    question = st.session_state.pop("pending")

if question:
    if current_id not in chats:
        chats[current_id] = {
            "title": question[:40] + ("..." if len(question) > 40 else ""),
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "messages": [],
        }

    user_message = {"role": "user", "content": question}
    chats[current_id]["messages"].append(user_message)
    show_message(user_message)

    language_instruction = LANG_INSTRUCTION[st.session_state.lang]
    agent_input = f"{question}\n\n({language_instruction})"

    with st.chat_message("assistant"):
        progress = st.empty()
        progress.caption(t["thinking"])
        started = perf_counter()

        try:
            answer, queries = get_reply(agent_input, current_id, progress)
            reply = {
                "role": "assistant",
                "content": answer,
                "sql": queries,
                "seconds": perf_counter() - started,
            }
        except Exception as exc:
            reply = {
                "role": "assistant",
                "content": f"{t['error']} {exc}",
            }
        finally:
            progress.empty()

    chats[current_id]["messages"].append(reply)
    save_chats()
    st.rerun()