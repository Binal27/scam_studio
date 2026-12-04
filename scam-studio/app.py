
import os
import shutil
import tempfile
from pathlib import Path

import streamlit as st

from studio.ingest import ingest_input
from studio.analyze import analyze_scam
from studio.adapt import adapt_content
from studio.guard import validate_content, repair_once
from studio.render import render_carousel, render_poster, write_alt_text
from studio.reel import create_reel
from studio.package import create_summary, package_outputs


st.set_page_config(
    page_title="EnfoldAI Scam Studio",
    page_icon="🛡️",
    layout="wide"
)

st.title("🛡️ EnfoldAI Scam Studio")
st.caption(
    "Turn suspicious messages into accessible, multilingual "
    "scam-awareness content."
)

# ---------------- INPUT ----------------

st.subheader("1. Submit suspicious content")

source_type = st.radio(
    "Choose input type",
    ["Text", "Upload file"],
    horizontal=True
)

text_input = ""
uploaded_file = None

if source_type == "Text":
    text_input = st.text_area(
        "Paste a suspicious message",
        height=160,
        placeholder="Example: Your KYC is expired. Update immediately..."
    )
else:
    uploaded_file = st.file_uploader(
        "Upload a screenshot or document",
        type=["png", "jpg", "jpeg", "pdf", "txt", "md"]
    )

col1, col2 = st.columns(2)

with col1:
    language = st.selectbox(
        "Output language",
        ["en", "hi", "ta", "bn", "mr"],
        format_func=lambda x: {
            "en": "English",
            "hi": "Hindi",
            "ta": "Tamil",
            "bn": "Bengali",
            "mr": "Marathi"
        }[x]
    )

with col2:
    audience = st.selectbox(
        "Target audience",
        ["student", "elderly", "shopkeeper"],
        format_func=lambda x: x.title()
    )

generate_reel = st.checkbox(
    "Generate video reel (requires Edge TTS and FFmpeg)",
    value=True
)

# ---------------- GENERATION ----------------

if st.button("Generate awareness content", type="primary"):

    source = None
    temp_file = None

    try:
        if uploaded_file:
            suffix = Path(uploaded_file.name).suffix
            temp_file = tempfile.NamedTemporaryFile(
                suffix=suffix,
                delete=False
            )
            temp_file.write(uploaded_file.getbuffer())
            temp_file.close()
            source = temp_file.name
        else:
            source = text_input.strip()

        if not source:
            st.error("Please enter text or upload a file.")
            st.stop()

        output_dir = Path("outputs/dashboard_run")

        if output_dir.exists():
            shutil.rmtree(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        with st.spinner("Extracting and analyzing suspicious content..."):

            ingested = ingest_input(source)

            extracted_text = ingested.get("text", "").strip()

            if not extracted_text:
                st.error(
                    "No text could be extracted. Try another file "
                    "or paste the message directly."
                )
                st.stop()

            use_llm = bool(os.getenv("GEMINI_API_KEY"))

            analysis = analyze_scam(
                extracted_text,
                use_llm=use_llm
            )

            adapted = adapt_content(
                analysis,
                language=language,
                audience=audience,
                use_llm=use_llm
            )

        # ---------------- SAFETY GUARD ----------------

        st.subheader("2. Safety validation")

        ok, errors = validate_content(adapted)

        if not ok:
            adapted = repair_once(adapted)
            ok, errors = validate_content(adapted)

        if not ok:
            st.error("Safety validation failed. Output generation stopped.")
            for error in errors:
                st.write("•", error)
            st.stop()

        st.success("Safety checks passed.")

        # ---------------- RENDER OUTPUTS ----------------

        with st.spinner("Creating awareness materials..."):

            carousel_paths = render_carousel(
                adapted,
                output_dir=output_dir
            )

            poster_path = render_poster(
                adapted,
                output_dir=output_dir
            )

            alt_path = write_alt_text(
                adapted,
                output_dir=output_dir
            )

            summary_path = create_summary(
                analysis,
                adapted,
                output_dir=output_dir
            )

            reel_result = None
            reel_error = None

            if generate_reel:
                try:
                    reel_result = create_reel(
                        adapted,
                        output_dir=output_dir
                    )
                except Exception as exc:
                    reel_error = str(exc)

            bundle_path = package_outputs(
                output_dir=output_dir
            )

        # ---------------- ANALYSIS ----------------

        st.subheader("3. Scam analysis")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Scam type", analysis.scam_type)
            st.metric(
                "Confidence",
                f"{analysis.confidence * 100:.1f}%"
            )

        with col2:
            st.write("**Target audience identified**")
            for item in analysis.target_audience:
                st.write("•", item)

        st.write("**Summary**")
        st.write(analysis.summary)

        st.write("**Warning signs**")
        for sign in analysis.warning_signs:
            st.warning(sign)

        st.write("**Recommended safe action**")
        st.info(analysis.safe_action)

        # ---------------- CAROUSEL ----------------

        st.subheader("4. Awareness carousel")

        carousel_cols = st.columns(2)

        for i, image_path in enumerate(carousel_paths):
            with carousel_cols[i % 2]:
                st.image(
                    image_path,
                    caption=f"Slide {i + 1}",
                    use_container_width=True
                )

                with open(image_path, "rb") as file:
                    st.download_button(
                        f"Download slide {i + 1}",
                        data=file.read(),
                        file_name=f"enfoldai_slide_{i + 1}.png",
                        mime="image/png",
                        key=f"slide_{i}"
                    )

        # ---------------- POSTER ----------------

        st.subheader("5. Awareness poster")

        st.image(
            poster_path,
            caption="EnfoldAI Scam Awareness Poster",
            use_container_width=True
        )

        with open(poster_path, "rb") as file:
            st.download_button(
                "Download poster PNG",
                data=file.read(),
                file_name="enfoldai_poster.png",
                mime="image/png"
            )

        pdf_path = output_dir / "poster_a4.pdf"

        if pdf_path.exists():
            with open(pdf_path, "rb") as file:
                st.download_button(
                    "Download A4 poster PDF",
                    data=file.read(),
                    file_name="enfoldai_poster_a4.pdf",
                    mime="application/pdf"
                )

        # ---------------- REEL ----------------

        st.subheader("6. Video reel")

        if reel_result:
            video_path = reel_result["video"]

            if Path(video_path).exists():
                st.video(video_path)

                with open(video_path, "rb") as file:
                    st.download_button(
                        "Download MP4 reel",
                        data=file.read(),
                        file_name="enfoldai_reel.mp4",
                        mime="video/mp4"
                    )

            for label, key, mime in [
                ("Voiceover MP3", "audio", "audio/mpeg"),
                ("Captions SRT", "srt", "text/plain")
            ]:
                file_path = reel_result[key]

                if Path(file_path).exists():
                    with open(file_path, "rb") as file:
                        st.download_button(
                            f"Download {label}",
                            data=file.read(),
                            file_name=Path(file_path).name,
                            mime=mime,
                            key=f"download_{key}"
                        )

        elif reel_error:
            st.warning(
                "The carousel and poster were generated, but reel "
                f"generation failed: {reel_error}"
            )

        else:
            st.info("Reel generation was skipped.")

        # ---------------- FINAL DOWNLOADS ----------------

        st.subheader("7. Project files")

        with open(summary_path, "rb") as file:
            st.download_button(
                "Download analysis JSON",
                data=file.read(),
                file_name="analysis_summary.json",
                mime="application/json"
            )

        with open(alt_path, "rb") as file:
            st.download_button(
                "Download accessibility alt-text JSON",
                data=file.read(),
                file_name="alt_text.json",
                mime="application/json"
            )

        with open(bundle_path, "rb") as file:
            st.download_button(
                "Download complete EnfoldAI bundle",
                data=file.read(),
                file_name="enfoldai_scam_awareness_bundle.zip",
                mime="application/zip",
                type="primary"
            )

        st.success("Awareness content generation completed!")

    except Exception as exc:
        st.error(f"Something went wrong: {exc}")

    finally:
        if temp_file:
            try:
                os.unlink(temp_file.name)
            except OSError:
                pass
