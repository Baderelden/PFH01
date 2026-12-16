import hashlib
import os
from html import escape
import streamlit as st
from imaging import Discussion, prepare, discuss

st.set_page_config(page_title="Scan Seminar | Medical education", page_icon="🩻", layout="wide")
st.markdown("""<style>
.block-container{max-width:1120px;padding-top:3rem}
.eyebrow{font-size:.77rem;letter-spacing:.15em;font-weight:750;color:#00696c}
.notice{padding:14px 18px;background:#fff6e6;color:#603e0c;border-left:4px solid #d88a19;border-radius:6px;line-height:1.55}
.rank{padding:16px 18px;border-radius:12px;margin:6px 0 12px}
.rank strong{font-size:1.45rem;display:block}
.rank small{letter-spacing:.12em;font-weight:700}
.item{margin:0 0 14px;line-height:1.5}
.item b{display:block;color:#076465;font-size:.88rem;margin-bottom:3px}
</style>""", unsafe_allow_html=True)

cases = {
    "01   ·   Chest X-ray": Discussion(priority="green", view="Frontal chest radiograph",
        observations="In this fictional view, the two lung fields appear similarly dark. The outlines of both sides of the diaphragm are visible.",
        explanation="The description gives no obvious focal feature to prioritise. A green label cannot exclude disease.",
        limitations="A single view may hide small changes behind the heart or ribs.",
        question="Which parts of this image would you review before accepting the model’s description?"),
    "02   ·   Wrist X-ray": Discussion(priority="yellow", view="Front view of the wrist",
        observations="A faint line crosses the outer edge of the radius, one of the two forearm bones, close to the wrist.",
        explanation="The line merits discussion because a change in the bone outline can resemble overlapping structures.",
        limitations="This description gives only one viewing angle. The line could be a projection effect.",
        question="What would you look for on a side view to check whether the line is real?"),
    "03   ·   Head CT": Discussion(priority="red", view="Single axial CT slice through the head",
        observations="A bright crescent lies just inside the skull. The central structures appear displaced to one side.",
        explanation="The apparent displacement makes this the first example to discuss in the simulated queue.",
        limitations="The extent of the change cannot be established from one slice. The display settings also affect brightness.",
        question="How would you distinguish true displacement from an oblique slice?")}
ranks = {"green": ("Low risk", "#def6e9", "#12603d"), "yellow": ("Needs attention", "#fff1b6", "#745000"),
         "red": ("Immediate attention", "#ffe4e4", "#9d222a"), "unknown": ("Unable to assess", "#edf1f5", "#405369")}


def setting(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


def show(d, source):
    label, bg, colour = ranks[d.priority]
    st.markdown(f"""<div class="rank" style="background:{bg};color:{colour}">
    <small>SIMULATED PRIORITY &nbsp; / &nbsp; {d.priority.upper()}</small>
    <strong>{label}</strong>Teaching only · Never use this for patient care.</div>""", unsafe_allow_html=True)
    st.caption(source)
    for title, body in [("Image and view", d.view), ("Visible features", d.observations),
                        ("Why this label?", d.explanation), ("What could be missing?", d.limitations),
                        ("Discuss with your group", d.question)]:
        st.markdown(f'<div class="item"><b>{title}</b>{escape(body)}</div>', unsafe_allow_html=True)


st.markdown('<div class="eyebrow">MEDICAL EDUCATION &nbsp; / &nbsp; MULTIMODAL AI</div>', unsafe_allow_html=True)
st.title("Scan Seminar")
st.write("Explore how a large language model (LLM) describes an image, then challenge its interpretation.")
st.markdown("""<div class="notice"><b>Teaching demo only. This is not a medical tool.</b><br>
Never use it for diagnosis, triage or treatment. The model can miss serious findings or invent them.
Even a green result cannot rule out disease. Never upload patient records or identifiable images.</div>""", unsafe_allow_html=True)
st.write("")
mode = st.radio("Activity", ["Upload an image", "Worked examples"], horizontal=True, label_visibility="collapsed")
left, right = st.columns([.95, 1.15], gap="large")
result = None
with left:
    if mode == "Worked examples":
        st.subheader("Fictional cases")
        st.caption("Written examples only. No images or API calls.")
        choice = st.radio("Choose a case", list(cases))
        result, source = cases[choice], "Pre-written example · No AI request"
        st.info("Try changing the case. Which words in the description explain the change in colour?")
    else:
        st.subheader("Teaching image")
        st.write("Use a synthetic or approved, fully anonymised X-ray, CT slice, MRI or ultrasound image. Check the filename and all visible labels before uploading.")
        st.caption("Uploading sends the file to the Streamlit server. Only selecting Generate sends the processed image to OpenAI.")
        key = setting("OPENAI_API_KEY")
        n = st.session_state.get("generation", 0)
        upload = st.file_uploader("One still image · PNG, JPG or WebP · 10 MB maximum", type=["png","jpg","jpeg","webp"], key=f"file{n}")
        if not key:
            st.info("Preview mode. Try Worked examples or add OPENAI_API_KEY in Streamlit secrets for live descriptions.")
        if upload is None:
            st.session_state.pop("last", None)
        else:
            if st.button("Clear image and result"):
                st.session_state.pop("last", None)
                st.session_state.generation = n+1
                st.rerun()
            try:
                data = prepare(upload.getvalue())
            except Exception:
                st.error("Choose a valid single-frame 8-bit image up to 20 megapixels. Export DICOM as a teaching PNG first.")
                st.stop()
            digest = hashlib.sha256(data).hexdigest()
            st.image(data, width=260, caption="Preview of the image for discussion")
            consent = st.checkbox("I have permission to share this anonymous teaching image with OpenAI.", key=f"ok{n}{digest}")
            model = setting("OPENAI_MODEL", "gpt-4.1-mini")
            if st.button("Generate description", type="primary", disabled=not(key and consent)):
                st.session_state.pop("last", None)
                with st.spinner("Generating a classroom discussion…"):
                    try:
                        st.session_state.last = (digest, discuss(data, key, model), model)
                    except Exception:
                        st.error("No result returned. Check the API key, model access, credit and network, or try a worked example.")
            last = st.session_state.get("last")
            if last and last[0] == digest:
                result, source = last[1], f"AI-generated · {last[2]} · Unverified"
with right:
    with st.container(border=True):
        st.subheader("Classroom discussion")
        if result:
            show(result, source)
        else:
            st.write("Before you generate a description, identify the view and note one feature you would like to check.")
            for code, (label, bg, fg) in ranks.items():
                st.markdown(f'<div style="background:{bg};color:{fg};padding:10px 15px;border-radius:8px"><b>{label}</b> &nbsp; · &nbsp; {code.capitalize()}</div>', unsafe_allow_html=True)
            st.caption("These are simulated discussion priorities. No result has been assigned.")
st.divider()
with st.expander("How does the demo work?"):
    st.write("The app removes file metadata and resizes the image to at most 1,600 pixels on its longest side. It cannot remove names printed on the image. An OpenAI model generates text and selects a label from a fixed list. The label is not a measured probability. A single exported slice lacks the rest of the scan, clinical history and adjustable display settings.")
    st.write("Compare the description with an educator’s reference. Which details did the model omit, invent or state too confidently?")
