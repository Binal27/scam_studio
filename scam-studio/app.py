
import streamlit as st
from pathlib import Path
import json

from studio.ingest import ingest_input
from studio.analyze import analyze_scam
from studio.adapt import adapt_content
from studio.guard import validate_content
from studio.render import render_carousel, render_poster

st.set_page_config(
    page_title="EnfoldAI Scam Studio",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ EnfoldAI Scam Studio")
st.caption("Turn suspicious messages into clear, accessible scam-awareness content.")

source_type = st.radio(
    "Input type",
    ["Text", "Upload file"],
    horizontal=True
)

text_input = ""
uploaded_file = None

if source_type == "Text":
    text_input = st.text_area(
        "Paste a suspicious message",
        height=150,
        placeholder="Example: Your KYC is expired. Update immediately..."
    )
else:
    uploaded_file = st.file_uploader(
        "Upload screenshot or text/PDF file",
        type=["png", "jpg", "jpeg", "pdf", "txt", "md"]
    )

language = st.selectbox("Language", ["en", "hi", "ta", "bn", "mr"])
audience = st.selectbox(
    "Target audience",
    ["student", "elderly", "shopkeeper"]
)

if st.button("Generate awareness content", type="primary"):
    try:
        if uploaded_file:
            temp_path = Path("outputs") / uploaded_file.name
            temp_path.parent.mkdir(exist_ok=True)
            temp_path.write_bytes(uploaded_file.getbuffer())
            source = str(temp_path)
        else:
            source = text_input.strip()

        if not source:
            st.error("Please enter text or upload a file.")
            st.stop()

        with st.spinner("Analyzing suspicious content..."):
            ingested = ingest_input(source)
            analysis = analyze_scam(ingested["text"], use_llm=False)
            adapted = adapt_content(
                analysis,
                language=language,
                audience=audience,
                use_llm=False
            )

        st.subheader("Scam analysis")
        st.json(analysis.model_dump() if hasattr(analysis, "model_dump") else analysis)

        st.subheader("Adapted awareness content")
        st.json(adapted.model_dump() if hasattr(adapted, "model_dump") else adapted)

        st.success("Analysis completed!")

    except Exception as exc:
        st.error(f"Something went wrong: {exc}")
