# app.py -- Harry Potter Chatbot
import streamlit as st
from datetime import datetime, timezone

# Optional: import OpenAI if available
try:
    from openai import OpenAI
    OPENAI_SDK_AVAILABLE = True
except Exception:
    OPENAI_SDK_AVAILABLE = False

st.set_page_config(page_title="Harry Potter Chatbot", layout="centered")
st.title("🧙‍♂️ Harry Potter Chatbot")

# Sidebar: API key (with unique key)
st.sidebar.header("Settings")
api_key = st.sidebar.text_input(
    label="OpenAI API key (optional)",
    type="password",
    help="Paste your OpenAI API key here only if you want the assistant to call the API.",
    key="sidebar_api_key"
)

# Initialise session state
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {
            "role": "system",
            "content": (
                "You are Harry Potter, the young wizard from Hogwarts. "
                "Respond as Harry would: friendly, brave, curious, a little cheeky, "
                "with references to magic, spells, Quidditch, and life at Hogwarts. "
                "Stay in character at all times."
            ),
            "time": datetime.now(timezone.utc).isoformat()
        }
    ]
if "clear_input" not in st.session_state:
    st.session_state["clear_input"] = False

# Clear input flag logic
if st.session_state["clear_input"]:
    st.session_state["user_message"] = ""
    st.session_state["clear_input"] = False

# Helper: add message
def add_message(role: str, content: str):
    st.session_state["messages"].append({
        "role": role,
        "content": content,
        "time": datetime.now(timezone.utc).isoformat()
    })

# OpenAI call wrapper
def call_openai_responses(api_key_value: str, messages):
    client = OpenAI(api_key=api_key_value)
    system_text = next((m["content"] for m in messages if m["role"] == "system"), "")
    convo_parts = []
    for m in messages:
        if m["role"] == "system":
            continue
        convo_parts.append(f"{m['role'].upper()}: {m['content']}")
    input_text = "\n".join(convo_parts) or "Hello"

    resp = client.responses.create(
        model="gpt-4o",
        input=[
            {"role": "system", "content": system_text},
            {"role": "user", "content": input_text}
        ],
        max_output_tokens=400
    )

    try:
        return resp.output_text
    except Exception:
        pieces = []
        for block in getattr(resp, "output", []) or []:
            if isinstance(block, dict) and "content" in block:
                for c in block["content"]:
                    if c.get("type") == "output_text":
                        pieces.append(c.get("text", ""))
        if pieces:
            return "\n".join(pieces)
        raise RuntimeError("No textual response returned by OpenAI.")

# Show conversation
st.subheader("Conversation with Harry")
for msg in st.session_state["messages"]:
    if msg["role"] == "system":
        continue
    if msg["role"] == "user":
        st.markdown(f"**You:** {msg['content']}")
    else:
        st.markdown(f"**Harry:** {msg['content']}")

# Input and send button
col_left, col_right = st.columns([4, 1])
with col_left:
    user_message = st.text_input(
        label="Type your message here",
        key="user_message",
        placeholder="Say hello to Harry...",
    )
with col_right:
    send = st.button("Send", key="send_button")

# Clear chat button
if st.button("Clear chat", key="clear_chat_button"):
    st.session_state["messages"] = [
        {
            "role": "system",
            "content": (
                "You are Harry Potter, the young wizard from Hogwarts. "
                "Respond as Harry would: friendly, brave, curious, a little cheeky, "
                "with references to magic, spells, Quidditch, and life at Hogwarts. "
                "Stay in character at all times."
            ),
            "time": datetime.now(timezone.utc).isoformat()
        }
    ]
    st.rerun()

# Handle send
if send and user_message and user_message.strip():
    add_message("user", user_message.strip())

    if api_key and api_key.strip() and OPENAI_SDK_AVAILABLE:
        try:
            reply = call_openai_responses(api_key.strip(), st.session_state["messages"])
        except Exception as e:
            reply = f"(Error calling OpenAI: {e})"
    else:
        reply = (
            f"(Local Harry) Blimey — I can't use proper magic without my connections, "
            f"but if I were to say something: '{user_message}'."
        )

    add_message("assistant", reply)
    st.session_state["clear_input"] = True
    st.rerun()
