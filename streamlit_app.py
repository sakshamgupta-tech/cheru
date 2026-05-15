import streamlit as st


st.set_page_config(page_title="Recon Suite", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

:root {
    --ink: #172033;
    --muted: #617086;
    --panel: rgba(255, 255, 255, 0.82);
    --line: rgba(94, 113, 143, 0.22);
    --blue: #2563eb;
    --green: #059669;
    --pink: #db2777;
}

html, body, .stApp {
    font-family: 'Inter', sans-serif;
}

.stApp {
    color: var(--ink);
    background:
        radial-gradient(circle at 12% 20%, rgba(37, 99, 235, 0.18), transparent 28%),
        radial-gradient(circle at 82% 12%, rgba(5, 150, 105, 0.18), transparent 26%),
        radial-gradient(circle at 76% 82%, rgba(219, 39, 119, 0.14), transparent 24%),
        linear-gradient(135deg, #f8fbff 0%, #edf5f4 52%, #fff7fb 100%);
    background-size: 140% 140%;
    animation: calmShift 18s ease-in-out infinite;
}

@keyframes calmShift {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(37, 99, 235, 0.05) 1px, transparent 1px),
        linear-gradient(90deg, rgba(37, 99, 235, 0.05) 1px, transparent 1px);
    background-size: 42px 42px;
    mask-image: linear-gradient(to bottom, black, transparent 78%);
}

.main .block-container {
    max-width: 1180px;
    padding: 3.2rem 2rem 4rem;
}

section[data-testid="stSidebar"] {
    background: rgba(255, 255, 255, 0.72);
    border-right: 1px solid var(--line);
    backdrop-filter: blur(18px);
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

.brand {
    padding: 0.2rem 0.4rem 1.2rem;
}

.brand-kicker {
    color: var(--muted);
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
}

.brand-title {
    margin-top: 0.35rem;
    font-size: 2rem;
    font-weight: 800;
    color: var(--ink);
}

.brand-dot {
    display: inline-block;
    width: 0.58rem;
    height: 0.58rem;
    margin-left: 0.25rem;
    border-radius: 99px;
    background: var(--green);
    box-shadow: 0 0 0 8px rgba(5, 150, 105, 0.12);
    animation: pulseDot 2.2s ease-in-out infinite;
}

@keyframes pulseDot {
    0%, 100% { transform: scale(1); opacity: 0.8; }
    50% { transform: scale(1.35); opacity: 1; }
}

.stButton > button {
    min-height: 3rem;
    border-radius: 8px !important;
    border: 1px solid var(--line) !important;
    color: var(--ink) !important;
    background: rgba(255, 255, 255, 0.86) !important;
    box-shadow: 0 12px 30px rgba(23, 32, 51, 0.08) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease !important;
    font-weight: 700 !important;
}

.stButton > button:hover {
    transform: translateY(-2px);
    border-color: rgba(37, 99, 235, 0.42) !important;
    box-shadow: 0 18px 38px rgba(23, 32, 51, 0.13) !important;
}

.hero {
    position: relative;
    padding: 4.2rem 0 2.5rem;
    animation: riseIn 0.7s ease both;
}

.hero h1 {
    max-width: 780px;
    margin: 0;
    font-size: clamp(2.3rem, 6vw, 5.4rem);
    line-height: 1;
    font-weight: 800;
    letter-spacing: 0;
    color: var(--ink);
}

.hero p {
    max-width: 680px;
    margin: 1.2rem 0 0;
    color: var(--muted);
    font-size: 1.12rem;
    line-height: 1.7;
}

.tool-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 1rem;
    margin-top: 1.8rem;
}

.tool-card {
    min-height: 190px;
    padding: 1.35rem;
    border-radius: 8px;
    border: 1px solid var(--line);
    background: var(--panel);
    backdrop-filter: blur(18px);
    box-shadow: 0 20px 50px rgba(23, 32, 51, 0.09);
    animation: riseIn 0.75s ease both;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}

.tool-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 28px 70px rgba(23, 32, 51, 0.14);
}

.tool-card:nth-child(2) { animation-delay: 0.08s; }

.tool-label {
    color: var(--muted);
    font-size: 0.78rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.tool-card h2 {
    margin: 0.55rem 0 0.65rem;
    font-size: 1.45rem;
    color: var(--ink);
}

.tool-card p {
    color: var(--muted);
    line-height: 1.55;
    margin: 0;
}

.sparkline {
    display: flex;
    align-items: end;
    gap: 0.28rem;
    height: 52px;
    margin-top: 1.15rem;
}

.sparkline span {
    width: 13px;
    border-radius: 6px 6px 0 0;
    background: linear-gradient(180deg, var(--blue), var(--green));
    animation: bars 1.6s ease-in-out infinite;
}

.sparkline span:nth-child(2) { animation-delay: 0.12s; }
.sparkline span:nth-child(3) { animation-delay: 0.24s; }
.sparkline span:nth-child(4) { animation-delay: 0.36s; }
.sparkline span:nth-child(5) { animation-delay: 0.48s; }

@keyframes bars {
    0%, 100% { height: 18px; opacity: 0.55; }
    50% { height: 48px; opacity: 1; }
}

@keyframes riseIn {
    from { opacity: 0; transform: translateY(18px); }
    to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 760px) {
    .tool-grid { grid-template-columns: 1fr; }
    .main .block-container { padding: 2rem 1rem 3rem; }
}
</style>
""",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown(
        """
        <div class="brand">
            <div class="brand-kicker">Workspace</div>
            <div class="brand-title">Recon Suite<span class="brand-dot"></span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("Summary Checker", key="p1", width="stretch"):
        st.session_state.from_home = True
        st.switch_page("pages/checker.py")

    if st.button("Orderbook Matcher", key="p2", width="stretch"):
        st.session_state.from_home = True
        st.switch_page("pages/ordermatch.py")

    st.caption("Choose a tool and start checking. No clutter, just the workflow.")

st.markdown(
    """
    <section class="hero">
        <h1>Simple checks, cleaner results.</h1>
        <p>Pick the job, connect your Drive when needed, and let the report build on the same page.</p>
    </section>
    <section class="tool-grid">
        <div class="tool-card">
            <div class="tool-label">Drive workflow</div>
            <h2>Summary Checker</h2>
            <p>Use a reference CSV once, connect Google Drive, and validate the summary folder without pasting auth codes.</p>
            <div class="sparkline"><span></span><span></span><span></span><span></span><span></span></div>
        </div>
        <div class="tool-card">
            <div class="tool-label">File workflow</div>
            <h2>Orderbook Matcher</h2>
            <p>Upload orderbook, summary, and MTM files to compare counts and values in one focused view.</p>
            <div class="sparkline"><span></span><span></span><span></span><span></span><span></span></div>
        </div>
    </section>
    """,
    unsafe_allow_html=True,
)
