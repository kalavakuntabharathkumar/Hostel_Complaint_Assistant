import os
import tempfile
from pathlib import Path
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from database import init_db, add_complaint, list_complaints, update_status, CATEGORY_OPTIONS
from services.transcription import transcribe_audio
from services.classification import classify_complaint
from services.speech import make_speech

load_dotenv()
init_db()
st.set_page_config(page_title="Mess Voice Assistant", page_icon="🎙️", layout="wide")
st.title("Hostel Mess Complaint Voice Assistant")
st.caption("Speak or type a mess issue. Review the extracted details before logging it.")

with st.sidebar:
    st.subheader("About")
    st.write("A prototype for organizing mess feedback by issue type.")
    st.info("Do not use this demo for urgent health or safety incidents.")

left, right = st.columns([1, 1])
with left:
    st.subheader("Submit a complaint")
    audio = st.audio_input("Record your complaint")
    uploaded = st.file_uploader("Or upload an audio clip", type=["wav", "mp3", "m4a", "webm"])
    typed = st.text_area("Or type the complaint", placeholder="The lunch rice was undercooked today...")
    student = st.text_input("Student name or room (optional)")
    submitted = st.button("Transcribe and classify", type="primary", use_container_width=True)

if submitted:
    if not os.getenv("OPENAI_API_KEY"):
        st.error("Add OPENAI_API_KEY to your .env file and restart Streamlit.")
    else:
        complaint_text = typed.strip()
        source = audio or uploaded
        try:
            if source is not None:
                suffix = Path(getattr(source, "name", "recording.wav")).suffix or ".wav"
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(source.getvalue())
                    audio_path = tmp.name
                try:
                    with st.spinner("Transcribing audio with Whisper..."):
                        complaint_text = transcribe_audio(audio_path)
                finally:
                    Path(audio_path).unlink(missing_ok=True)
            if not complaint_text:
                st.warning("Record, upload, or type a complaint first.")
            else:
                with st.spinner("Classifying complaint..."):
                    details = classify_complaint(complaint_text)
                st.session_state["pending_complaint"] = {**details, "transcript": complaint_text, "student": student}
        except Exception as exc:
            st.error(f"Could not process the complaint: {exc}")

pending = st.session_state.get("pending_complaint")
if pending:
    st.subheader("Review before saving")
    st.write("**Transcript:**", pending["transcript"])
    category = st.selectbox("Category", CATEGORY_OPTIONS, index=CATEGORY_OPTIONS.index(pending["category"]) if pending["category"] in CATEGORY_OPTIONS else 0)
    priority = st.selectbox("Priority", ["low", "normal", "high"], index=["low", "normal", "high"].index(pending["priority"]) if pending["priority"] in ["low", "normal", "high"] else 1)
    location = st.text_input("Location", value=pending.get("location", ""))
    if st.button("Save complaint"):
        complaint_id = add_complaint(pending["transcript"], category, priority, location, pending.get("student", ""))
        st.success(f"Complaint #{complaint_id} saved.")
        confirmation = f"Your {category.lower()} complaint has been recorded. Thank you for letting us know."
        try:
            audio_bytes = make_speech(confirmation)
            st.audio(audio_bytes, format="audio/mp3")
        except Exception as exc:
            st.warning(f"Complaint saved, but voice confirmation was unavailable: {exc}")
        del st.session_state["pending_complaint"]

st.divider()
st.subheader("Mess committee dashboard")
filters = st.columns(3)
with filters[0]:
    selected_category = st.selectbox("Filter category", ["All"] + CATEGORY_OPTIONS)
with filters[1]:
    selected_status = st.selectbox("Filter status", ["All", "Open", "In progress", "Resolved"])
with filters[2]:
    st.metric("Total complaints", len(list_complaints()))
rows = list_complaints(category=None if selected_category == "All" else selected_category,
                       status=None if selected_status == "All" else selected_status)
if rows:
    frame = pd.DataFrame(rows)
    st.dataframe(frame, use_container_width=True, hide_index=True)
    with st.expander("Update complaint status"):
        ids = [row["id"] for row in rows]
        chosen = st.selectbox("Complaint ID", ids)
        new_status = st.selectbox("New status", ["Open", "In progress", "Resolved"])
        if st.button("Update status"):
            update_status(chosen, new_status)
            st.rerun()
else:
    st.info("No complaints match these filters yet.")
