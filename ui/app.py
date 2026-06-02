import asyncio
import os
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

load_dotenv()

from agents.scout import gather_signals
from agents.publisher import generate_article

st.set_page_config(page_title="Daily Brief", layout="wide")
st.title("Daily Brief")

topic = st.text_input("Topic", value="Artificial Intelligence")
city = st.text_input("City", value="San Francisco")

if st.button("Generate Brief", type="primary"):
    with st.status("Gathering signals from MCP servers…", expanded=True) as status:
        st.write("Connecting to news, weather, financial, and image servers…")
        signals = asyncio.run(gather_signals(topic, city))
        status.update(label="Signals collected", state="complete")

    with st.status("Writing article with LLM…", expanded=True) as status:
        api_key = os.getenv("LLM_API_KEY")
        model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        base_url = os.getenv("LLM_BASE_URL")
        article = generate_article(topic, city, signals, api_key, model, base_url)
        status.update(label="Article ready", state="complete")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown(article)

    with col2:
        st.subheader("Source Data")

        with st.expander("News", expanded=True):
            st.code(signals.get("news", "No data"), language="json")

        with st.expander("Weather", expanded=True):
            st.code(signals.get("weather", "No data"), language="json")

        with st.expander("Financial", expanded=True):
            st.code(signals.get("financial", "No data"), language="json")

        with st.expander("Image", expanded=True):
            st.code(signals.get("image", "No data"), language="json")
