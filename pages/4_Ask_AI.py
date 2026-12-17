"""Streamlit chat page for questions about the COVID-19 country data."""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login
from app_model.ui import page_header

st.set_page_config(page_title="Ask AI", page_icon=":material/smart_toy:", layout="wide")
require_login()

page_header(
    "Ask AI",
    "Ask about country statistics. The assistant receives grouped totals and averages, not the full country table.",
    ":material/smart_toy:",
)
st.badge(f"Provider: {AI_PROVIDER}", icon=":material/cloud:", color="blue")


def find_api_key():
    """Read the key from the environment first, then Streamlit secrets."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


api_key = find_api_key()
if not api_key:
    st.info(
        "Add an AI provider key to enable chat. Copy `.streamlit/secrets.toml.example` to "
        "`.streamlit/secrets.toml` and put your key in `AI_API_KEY`. Keep the real key private.",
        title="AI chat is not set up yet",
        icon=":material/key_off:",
    )
    st.stop()

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

if df.empty:
    st.info("The database is empty. Run `python fetch_data.py` and `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()

with st.expander("What the AI can see", icon=":material/info:"):
    st.write(
        "The provider receives overall statistics, totals and averages for small categories such as "
        "continents, five sample rows and recent messages. It does not receive the full database. "
        "Avoid entering private information."
    )

if not st.session_state["chat"]:
    with st.container(border=True):
        st.subheader("Start with a question")
        st.caption("For example: “Which continent has the most reported cases?” or “What does the average show?”")

for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask about cases, countries or continents")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state["chat"])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state["chat"].extend(
        [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]
    )
