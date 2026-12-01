                                                                                           """AI Privacy Firewall - Streamlit app. Run with:  streamlit run app.py""""
import json
import os

import pandas as pd
import streamlit as st

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass
try:  # Streamlit Cloud secrets -> environment variable
    if "GEMINI_API_KEY" in st.secrets:
        os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

from piifirewall.evaluate import run_selftest
from piifirewall.images import faces_available, ocr_available, sanitise_image
from piifirewall.llm import make_client
from piifirewall.pipeline import SENSITIVITY, protect, run_ai_task

ROOT = os.path.dirname(os.path.abspath(__file__))
st.set_page_config(page_title="AI Privacy Firewall", page_icon="🛡️", layout="wide")
st.markdown(
    """
<style>
.block-container {padding-top: 2rem; max-width: 1250px;}
.hero {background: linear-gradient(120deg,#0b3c5d 0%,#328cc1 60%,#1d7874 100%); color:#fff; padding: 28px 32px; border-radius: 16px; margin-bottom: 18px;}
.hero h1 {margin:0; font-size: 2.1rem; color:#fff;} .hero p {margin:6px 0 0 0; font-size:1.05rem; opacity:.93;}
.card {border:1px solid #e3e8ef; border-radius:14px; padding:14px 18px; background:#fff; text-align:center;}
.card .n {font-size:2rem; font-weight:700; line-height:1.1;} .card .l {color:#667085; font-size:.85rem;}
.ok {border-color:#12b76a; background:#ecfdf3;} .bad {border-color:#f04438; background:#fef3f2;}
</style>
""",
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="hero"><h1>🛡️ AI Privacy Firewall</h1><p>Use cloud AI without sharing your private data. Aadhaar, PAN, cards, passwords and more are '
    "found and hidden <b>on your own device</b> before anything is sent — and the real values are put back only on your screen.</p></div>",
    unsafe_allow_html=True,
)


@st.cache_resource
def get_client():
    return make_client()


client = get_client()
ss = st.session_state
ss.setdefault("res", None)
ss.setdefault("ai", None)

with st.sidebar:
    st.header("⚙️ Settings")
    sens = st.radio("Sensitivity", list(SENSITIVITY), help="balanced = mask confident matches; paranoid = also mask weak guesses (fewer misses, more false alarms)")
    use_ai = st.toggle("AI second opinion (Leak-Hunter)", value=bool(client), disabled=not client,
                       help="Gemini reads the ALREADY-REDACTED text and points out anything the rules missed (names, addresses...).")
    st.markdown(f"**Gemini:** {'connected ✅' if client else 'not connected (local-only mode)'}")
    st.markdown(f"**Face blur:** {'ready ✅' if faces_available() else 'unavailable'}  \n**Screenshot text (OCR):** {'ready ✅' if ocr_available() else 'optional, not installed'}")
    st.caption("Everything except the final AI step runs locally. Nothing is stored.")

tab1, tab2, tab3 = st.tabs(["🛡️ Protect", "🧪 Self-test", "ℹ️ How it works"])

# ============================================================== PROTECT
with tab1:
    st.subheader("1 · Give it a document")
    src = st.radio("Source", ["Demo: loan application (HTML)", "Demo: support chat", "Upload a file", "Paste text"], horizontal=True, label_visibility="collapsed")
    text, image_bytes = "", None
    if src.startswith("Demo: loan"):
        text = open(os.path.join(ROOT, "data", "sample_loan_application.html"), encoding="utf-8").read()
    elif src.startswith("Demo: support"):
        text = open(os.path.join(ROOT, "data", "sample_support_chat.txt"), encoding="utf-8").read()
   elif src == "Upload a file":
        up = st.file_uploader("PDF, Text, HTML, CSV, Markdown or a screenshot (PNG/JPG)", type=["pdf", "txt", "html", "htm", "csv", "md", "json", "png", "jpg", "jpeg"])
        if up:
            if up.name.lower().endswith((".png", ".jpg", ".jpeg")):
                image_bytes = up.getvalue()
            elif up.name.lower().endswith(".pdf"):
                import fitz
                doc = fitz.open(stream=up.getvalue(), filetype="pdf")
                text = "\n\n".join(page.get_text("text") for page in doc).strip()
                if not text and len(doc) > 0:
                    image_bytes = doc[0].get_pixmap(dpi=150).tobytes("png")
            else:
                text = up.getvalue().decode("utf-8", errors="ignore")
            else:
                text = up.getvalue().decode("utf-8", errors="ignore")
    else:
        text = st.text_area("Paste any text here", height=200)
    with st.expander("Optional: use the bundled demo screenshot"):
        if st.checkbox("Use demo screenshot instead"):
            image_bytes = open(os.path.join(ROOT, "data", "sample_screenshot.png"), "rb").read()

    st.subheader("2 · What should the AI do with it?")
    c1, c2 = st.columns([1, 2])
    choice = c1.selectbox("Task", ["Summarise this document", "List the key facts", "Draft a polite reply", "Custom…"])
    custom = c2.text_input("Custom instruction", disabled=choice != "Custom…")
    task = custom if choice == "Custom…" else choice

    if st.button("🛡️ Protect my data", type="primary"):
        ss["ai"] = None
        if not text.strip() and not image_bytes:
            st.warning("Please provide some text or an image first.")
        else:
            with st.spinner("Scanning on your device…"):
                try:
                    report, red = protect(text, task, sens, client, use_ai) if text.strip() else (None, None)
                    img = sanitise_image(image_bytes, SENSITIVITY[sens]) if image_bytes else None
                    ss["res"] = {"report": report, "red": red, "text": text, "img": img, "orig_img": image_bytes}
                except Exception as e:
                    ss["res"] = None
                    st.error(f"Something went wrong: {e}")

    res = ss.get("res")
    if res and res["report"]:
        rep, red = res["report"], res["red"]
        st.subheader("3 · Result")
        risk = rep["risk"]
        clean = rep["audit"]["clean"]
        cols = st.columns(4)
        cards = [
            (risk["total"], "Sensitive items hidden", ""),
            (len(risk["by_type"]), "Kinds of data found", ""),
            (risk["highest"].title(), "Highest risk level", ""),
            ("0 ✅" if clean else f"{len(rep['audit']['leaks'])} ⛔", "Raw sensitive data in outbound payload", "ok" if clean else "bad"),
        ]
        for col, (n, l, cls) in zip(cols, cards):
            col.markdown(f'<div class="card {cls}"><div class="n">{n}</div><div class="l">{l}</div></div>', unsafe_allow_html=True)
        st.caption(f"AI second opinion: {rep['ai_status']}")

        left, right = st.columns(2)
        left.markdown("**🔒 Original — stays on your device**")
        left.text_area("original", res["text"], height=330, label_visibility="collapsed", disabled=True)
        right.markdown("**✅ Sanitised — the only version that may leave**")
        right.text_area("sanitised", rep["safe_text"], height=330, label_visibility="collapsed", disabled=True)

        st.markdown("**Redaction audit log** (never contains the real values)")
        log_df = pd.DataFrame(rep["log"])
        if not log_df.empty:
            show = log_df[["placeholder", "type", "severity", "confidence", "found_by", "checksum_valid", "where"]]
            st.dataframe(show, hide_index=True)
        a, b, c = st.columns(3)
        a.download_button("⬇️ Sanitised text", rep["safe_text"].encode("utf-8"), "sanitised.txt")
        b.download_button("⬇️ Audit log (JSON)", json.dumps(rep["log"], indent=2).encode("utf-8"), "audit_log.json")
        c.download_button("⬇️ Outbound payload (JSON)", json.dumps(rep["payload"], indent=2).encode("utf-8"), "outbound_payload.json")

        with st.expander("📦 Exactly what would be sent to the cloud AI", expanded=False):
            st.json(rep["payload"])
            st.success("Outbound audit passed: no raw sensitive data found.") if clean else st.error("Outbound audit FAILED - sending is blocked.")

        st.subheader("4 · Let the AI work on the safe version")
        if not client:
            st.info("Add a free Gemini key (see README) to run this step. Everything above already works without it.")
        elif st.button("🤖 Send sanitised payload to Gemini", disabled=not clean):
            with st.spinner("Asking Gemini…"):
                ss["ai"] = run_ai_task(rep, red, client)
        ai = ss.get("ai")
        if ai:
            if "error" in ai:
                st.error(ai["error"])
            else:
                x, y = st.columns(2)
                x.markdown("**What the cloud AI answered** (placeholders only)")
                x.info(ai["answer"])
                y.markdown("**Restored on your device** (real values back in)")
                y.success(ai["restored"])

    if res and res["img"]:
        st.subheader("Screenshot protection")
        im = res["img"]
        i1, i2 = st.columns(2)
        i1.image(res["orig_img"], caption="Original (local only)")
        i2.image(im["png"], caption=f"Sanitised — faces blurred: {im['faces_blurred']}, text lines blacked out: {im['text_boxes_blacked_out']}")
        for n in im["notes"]:
            st.caption("ℹ️ " + n)
        st.download_button("⬇️ Sanitised image", im["png"], "sanitised.png", "image/png")

# ============================================================== SELF TEST
with tab2:
    st.subheader("How well does it catch planted secrets?")
    st.write("Runs the firewall on the bundled test files (26 planted secrets + 13 normal phrases that must stay untouched).")
    if st.button("▶️ Run self-test"):
        r = run_selftest(sens)
        m = st.columns(4)
        m[0].metric("Recall (secrets removed)", f"{r['recall']:.0%}", f"{r['removed']}/{r['planted']}")
        m[1].metric("Clean text kept", f"{r['clean_text_kept']:.0%}", f"{r['kept']}/{r['must_keep']}")
        m[2].metric("Files passing outbound audit", r["files_passing_audit"])
        m[3].metric("Sensitivity", sens)
        st.dataframe(pd.DataFrame(r["rows"]), hide_index=True)
        st.caption("These test files were written by us, so scores are high. Real organiser test cases may be harder.")

# ============================================================== HOW IT WORKS
with tab3:
    st.markdown(
        """
**The idea in one line:** a security guard that stands between you and the cloud AI.

1. **Detector (local)** – patterns + maths checks (Verhoeff for Aadhaar, Luhn for cards, GSTIN checksum) + labels like “Name:”.
2. **Risk scorer (local)** – rates what was found: critical / high / medium / low.
3. **Redactor (local)** – swaps each secret for a placeholder such as `[AADHAAR_1]`; real values stay in a local vault.
4. **Outbound auditor (local)** – last gate: re-scans the outgoing text and searches for every masked value. Anything found = sending is blocked.
5. **Leak-Hunter (AI)** – Gemini reads only the already-redacted text and flags what rules cannot know (names, addresses). Its findings are verified, then masked locally.
6. **Task agent (AI)** – Gemini does the useful work (summary, reply...) on the safe text.
7. **Restorer (local)** – puts the real values back into the answer, only on your screen.
"""
    )
