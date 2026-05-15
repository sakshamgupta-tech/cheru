#!/usr/bin/env python
# -*- coding: utf-8 -*-
import streamlit as st

# HIDE SIDEBAR + FULL SCREEN MODE
st.markdown("""
<style>
    section[data-testid="stSidebar"] {display: none !important;}
    .main .block-container {padding: 2rem !important; max-width: 100% !important;}
    .stApp {margin-left: 0 !important;}
</style>
""", unsafe_allow_html=True)

# Clean Top-Left Navigator
st.markdown("""
<div style="position:fixed; top:10px; left:15px; z-index:999999; background:rgba(15,23,42,0.95); 
            padding:0.8rem 1.4rem; border-radius:12px; border:1px solid #334155; backdrop-filter:blur(10px);">
    <b style="color:#00D4FF; font-size:1.4rem;">Recon Suite</b>
</div>
""", unsafe_allow_html=True)

col_back, col_space = st.columns([1, 5])
with col_back:
    if st.button("<- Dashboard", key="back_to_home"):
        st.switch_page("streamlit_app.py")
import os
import re
import tempfile
import io
import json
import html
import logging
from urllib.parse import unquote
from typing import Dict, List, Set
import pandas as pd
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# === ULTRA-MODERN UI ===
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');

:root {
    --primary: #0A2540;
    --accent: #00D2FF;
    --success: #10B981;
    --warning: #FBBF24;
    --error: #EF4444;
    --body-bg: linear-gradient(135deg, #F8FAFC 0%, #E2E8F0 100%);
    --body-text: #1E293B;
    --header-bg: linear-gradient(90deg, #1D4ED8 0%, #10B981 100%);
    --header-text: #FFFFFF;
    --metric-bg: rgba(255, 255, 255, 0.92);
    --metric-glass: rgba(255, 255, 255, 0.65);
    --metric-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
    --metric-border: 1px solid rgba(203, 213, 225, 0.6);
    --success-bg: linear-gradient(90deg, #10B981 0%, #34D399 100%);
    --success-text: #064E3B;
    --success-border: #10B981;
    --warning-bg: linear-gradient(90deg, #FBBF24 0%, #F59E0B 100%);
    --warning-text: #713F12;
    --warning-border: #FBBF24;
    --error-bg: linear-gradient(90deg, #EF4444 0%, #DC2626 100%);
    --error-text: #7F1D1D;
    --error-border: #EF4444;
    --expander-bg: rgba(255, 255, 255, 0.8);
    --footer-bg: rgba(255, 255, 255, 0.97);
    --footer-text: #475569;
    --table-border: #E2E8F0;
    --hover-row-bg: rgba(59, 130, 246, 0.15);
    --divider-bg: linear-gradient(90deg, #3B82F6, #10B981);
    --font-family: 'Poppins', sans-serif;
    --border-radius: 18px;
    --transition: 0.5s cubic-bezier(0.4, 0, 0.2, 1);
    --shadow-light: 0 4px 12px rgba(0, 0, 0, 0.1);
    --shadow-dark: 0 12px 28px rgba(0, 0, 0, 0.2);
    --info-text: #1E293B;
    --markdown-text: #1E293B;
    --metric-title: #1E293B;
    --metric-value: #0F172A;
    --download-btn-bg: linear-gradient(90deg, #1D4ED8, #10B981);
    --download-btn-text: #FFFFFF;
    --pulse-glow: 0 0 25px rgba(0, 210, 255, 0.7);
    --rainbow-glow: 0 0 20px rgba(255, 0, 255, 0.5), 0 0 30px rgba(0, 255, 255, 0.4);
}

@media (prefers-color-scheme: dark) {
    :root {
        --body-bg: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        --body-text: #E2E8F0;
        --header-bg: linear-gradient(90deg, #1D4ED8 0%, #047857 100%);
        --header-text: #F1F5F9;
        --metric-bg: rgba(30, 41, 59, 0.94);
        --metric-glass: rgba(30, 41, 59, 0.7);
        --metric-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
        --metric-border: 1px solid rgba(51, 65, 85, 0.6);
        --success-bg: linear-gradient(90deg, #047857 0%, #065F46 100%);
        --success-text: #DCFCE7;
        --success-border: #047857;
        --warning-bg: linear-gradient(90deg, #92400E 0%, #78350F 100%);
        --warning-text: #FEF3C7;
        --warning-border: #92400E;
        --error-bg: linear-gradient(90deg, #B91C1C 0%, #991B1B 100%);
        --error-text: #FECACA;
        --error-border: #B91C1C;
        --expander-bg: rgba(30, 41, 59, 0.8);
        --footer-bg: rgba(15, 23, 42, 0.97);
        --footer-text: #CBD5E1;
        --hover-row-bg: rgba(59, 130, 246, 0.2);
        --table-border: #475569;
        --divider-bg: linear-gradient(90deg, #1D4ED8, #047857);
        --info-text: #CBD5E1;
        --markdown-text: #E2E8F0;
        --metric-title: #F1F5F9;
        --metric-value: #F8FAFC;
        --download-btn-bg: linear-gradient(90deg, #1E40AF, #059669);
        --download-btn-text: #F1F5F9;
        --pulse-glow: 0 0 30px rgba(34, 211, 238, 0.7);
        --rainbow-glow: 0 0 25px rgba(168, 85, 247, 0.6), 0 0 35px rgba(59, 130, 246, 0.5);
    }
}

body, .main, [data-testid="stAppViewContainer"] {
    background: var(--body-bg) !important;
    color: var(--body-text) !important;
    min-height: 100vh;
    font-family: var(--font-family);
    font-size: 16px;
    line-height: 1.6;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 2rem 1rem;
    margin: 0;
    animation: fadeInBody 1.2s ease-out;
}

@keyframes fadeInBody {
    from { opacity: 0; filter: blur(5px); }
    to { opacity: 1; filter: blur(0); }
}

.main-header {
    font-size: 3rem;
    font-weight: 700;
    background: var(--header-bg);
    background-clip: text;
    -webkit-background-clip: text;
    color: transparent;
    text-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
    padding: 1.2rem 0;
    margin-bottom: 1.8rem;
    text-align: center;
    animation: gradientFlow 8s ease infinite, floatUp 1.5s ease-out;
    max-width: 900px;
    letter-spacing: 1px;
    position: relative;
    overflow: hidden;
}

.main-header::before {
    content: '';
    position: absolute;
    top: 0; left: -150%;
    width: 150%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    animation: shine 3s infinite;
    transform: skewX(-20deg);
}

@keyframes gradientFlow {
    0%, 100% { background: linear-gradient(90deg, #1D4ED8 0%, #10B981 100%); }
    25% { background: linear-gradient(90deg, #10B981 0%, #F59E0B 100%); }
    50% { background: linear-gradient(90deg, #F59E0B 0%, #EF4444 100%); }
    75% { background: linear-gradient(90deg, #EF4444 0%, #1D4ED8 100%); }
}

@keyframes shine {
    0% { left: -150%; }
    100% { left: 150%; }
}

@keyframes floatUp {
    from { opacity: 0; transform: translateY(40px) scale(0.95); }
    to { opacity: 1; transform: translateY(0) scale(1); }
}

.section-container {
    max-width: 900px;
    width: 100%;
    margin: 0 auto 3rem auto;
    padding: 2.2rem;
    background: var(--metric-bg);
    border-radius: var(--border-radius);
    box-shadow: var(--shadow-light);
    backdrop-filter: blur(12px);
    border: var(--metric-border);
    transition: all var(--transition);
    animation: slideInUp 0.8s ease-out;
    position: relative;
    overflow: hidden;
}

.section-container::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 4px;
    background: var(--divider-bg);
    background-size: 200% 100%;
    animation: gradientMove 4s linear infinite;
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    100% { background-position: 200% 50%; }
}

.section-container:hover {
    transform: translateY(-8px);
    box-shadow: var(--shadow-dark);
    border-color: var(--accent);
}

@keyframes slideInUp {
    from { opacity: 0; transform: translateY(50px); }
    to { opacity: 1; transform: translateY(0); }
}

.section-divider {
    height: 5px;
    background: var(--divider-bg);
    background-size: 300% 100%;
    border: none;
    border-radius: 6px;
    margin: 2.5rem 0;
    animation: rainbowFlow 6s ease infinite, expandWidth 1.2s ease-out;
}

@keyframes rainbowFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes expandWidth {
    from { width: 0; opacity: 0; }
    to { width: 100%; opacity: 1; }
}

.metric-card {
    background: var(--metric-glass);
    border-radius: var(--border-radius);
    color: var(--body-text);
    padding: 1.4rem;
    margin-bottom: 1.4rem;
    text-align: center;
    box-shadow: var(--shadow-light);
    backdrop-filter: blur(12px);
    border: var(--metric-border);
    transition: all var(--transition);
    animation: popIn 0.7s ease-out;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 100%;
    background: radial-gradient(circle at 30% 30%, rgba(255,255,255,0.3), transparent 70%);
    opacity: 0;
    transition: opacity 0.6s;
}

.metric-card:hover::before {
    opacity: 1;
}

.metric-card:hover {
    transform: translateY(-10px) scale(1.03);
    box-shadow: var(--shadow-dark), var(--pulse-glow);
    animation: pulseCard 2s infinite;
}

@keyframes popIn {
    0% { transform: scale(0.9); opacity: 0; }
    80% { transform: scale(1.05); }
    100% { transform: scale(1); opacity: 1; }
}

@keyframes pulseCard {
    0%, 100% { box-shadow: var(--shadow-dark), 0 0 20px rgba(0, 210, 255, 0.5); }
    50% { box-shadow: var(--shadow-dark), 0 0 35px rgba(0, 210, 255, 0.9); }
}

.metric-card span {
    color: var(--metric-title);
    font-weight: 600;
}

.metric-card br + span {
    color: var(--metric-value);
    font-size: 2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #1D4ED8, #10B981);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: textGlow 3s ease infinite;
}

@keyframes textGlow {
    0%, 100% { filter: brightness(1); }
    50% { filter: brightness(1.3) drop-shadow(0 0 8px rgba(0,210,255,0.6)); }
}

.stButton > button {
    background: var(--download-btn-bg) !important;
    color: var(--download-btn-text) !important;
    border: none;
    border-radius: var(--border-radius) !important;
    padding: 1rem 2.2rem !important;
    font-weight: 700 !important;
    font-size: 1.15rem !important;
    box-shadow: var(--shadow-light), 0 0 15px rgba(0, 210, 255, 0.4) !important;
    transition: all var(--transition) !important;
    width: 100%;
    max-width: 500px;
    margin: 1.8rem auto;
    display: block;
    letter-spacing: 0.8px;
    position: relative;
    overflow: hidden;
    animation: buttonPulse 2.5s infinite;
    text-transform: uppercase;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0; left: -100%;
    width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.4), transparent);
    transition: 0.8s;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:hover {
    transform: translateY(-6px) scale(1.05) !important;
    box-shadow: 0 12px 30px rgba(0, 210, 255, 0.6), var(--rainbow-glow) !important;
    background: linear-gradient(90deg, #10B981, #1D4ED8) !important;
    animation: rainbowShift 1.5s infinite;
}

@keyframes buttonPulse {
    0%, 100% { box-shadow: var(--shadow-light), 0 0 15px rgba(0, 210, 255, 0.4); }
    50% { box-shadow: var(--shadow-light), 0 0 30px rgba(0, 210, 255, 0.8); }
}

@keyframes rainbowShift {
    0% { filter: hue-rotate(0deg); }
    100% { filter: hue-rotate(360deg); }
}

.stButton > button:focus {
    outline: 3px solid var(--accent);
    outline-offset: 4px;
    animation: focusGlow 1.5s infinite;
}

@keyframes focusGlow {
    0%, 100% { outline-color: #00D2FF; }
    50% { outline-color: #10B981; }
}

.success-box, .warning-box, .error-box, .info-box {
    padding: 1.2rem 1.4rem;
    border-radius: var(--border-radius);
    font-size: 1.05rem;
    font-weight: 600;
    margin-bottom: 1.2rem;
    box-shadow: var(--shadow-light);
    display: flex;
    align-items: center;
    gap: 0.9rem;
    text-align: left;
    max-width: 900px;
    margin-left: auto;
    margin-right: auto;
    transition: all var(--transition);
    animation: slideInLeft 0.6s ease-out;
    position: relative;
    overflow: hidden;
}

.success-box::before, .warning-box::before, .error-box::before, .info-box::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 5px; height: 100%;
    background: inherit;
    filter: brightness(1.4);
    animation: borderPulse 2s infinite;
}

@keyframes borderPulse {
    0%, 100% { transform: scaleY(1); }
    50% { transform: scaleY(1.1); }
}

@keyframes slideInLeft {
    from { opacity: 0; transform: translateX(-40px); }
    to { opacity: 1; transform: translateX(0); }
}

.success-box { background: var(--success-bg); color: var(--success-text) !important; border-left: 6px solid var(--success-border); }
.warning-box { background: var(--warning-bg); color: var(--warning-text) !important; border-left: 6px solid var(--warning-border); }
.error-box   { background: var(--error-bg);   color: var(--error-text) !important;   border-left: 6px solid var(--error-border); }
.info-box    { background: linear-gradient(90deg, #6366F1, #8B5CF6); color: #E0E7FF; border-left: 6px solid #6366F1; }

.success-box:hover, .warning-box:hover, .error-box:hover, .info-box:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: var(--shadow-dark);
}

.stExpander {
    border: 1px solid var(--table-border);
    border-radius: var(--border-radius);
    background: var(--expander-bg);
    margin-bottom: 1.8rem;
    backdrop-filter: blur(10px);
    box-shadow: var(--shadow-light);
    transition: all var(--transition);
    max-width: 900px;
    margin-left: auto;
    margin-right: auto;
}

.stExpander:hover {
    box-shadow: var(--shadow-dark);
    border-color: var(--accent);
}

.stTextInput > div > div > input {
    border-radius: var(--border-radius);
    border: 1.5px solid var(--table-border);
    padding: 1rem;
    font-size: 1.05rem;
    transition: all var(--transition);
    max-width: 900px;
    width: 100%;
    margin: 0 auto;
    box-shadow: var(--shadow-light);
    background: var(--metric-bg);
    color: var(--body-text);
}

.stTextInput > div > div > input:focus {
    border-color: var(--accent);
    box-shadow: 0 0 0 4px rgba(0, 210, 255, 0.3);
    transform: scale(1.02);
    background: white;
}

[data-testid="stDataFrameResizable"] {
    background: var(--metric-bg) !important;
    border-radius: var(--border-radius);
    box-shadow: var(--shadow-light) !important;
    overflow: hidden !important;
    margin-top: 1.2rem !important;
    border: 1px solid var(--table-border);
    max-width: 900px;
    margin-left: auto;
    margin-right: auto;
    animation: fadeIn 1s ease-out;
}

th {
    background: var(--header-bg) !important;
    color: var(--header-text) !important;
    font-weight: 700;
    font-size: 1.05rem;
    padding: 1.2rem !important;
    text-align: left !important;
    border-bottom: 2px solid var(--table-border) !important;
    position: sticky;
    top: 0;
    z-index: 10;
    white-space: normal;
    text-overflow: ellipsis;
    overflow: hidden;
    transition: all 0.4s;
    background-size: 200% 100%;
    animation: headerGradient 6s ease infinite;
}

@keyframes headerGradient {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

td {
    padding: 1.2rem !important;
    font-size: 0.98rem !important;
    color: var(--body-text) !important;
    border-bottom: 1px solid var(--table-border) !important;
    white-space: normal;
    text-overflow: ellipsis;
    overflow: hidden;
    transition: all var(--transition);
}

tr:last-child td {
    border-bottom: none !important;
}

tr:nth-child(even) {
    background: rgba(243, 244, 246, 0.5) !important;
    transition: background 0.4s;
}

@media (prefers-color-scheme: dark) {
    tr:nth-child(even) {
        background: rgba(51, 65, 85, 0.5) !important;
    }
}

tr:hover {
    background: var(--hover-row-bg) !important;
    transform: scale(1.008);
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.1);
    z-index: 1;
    position: relative;
}

.footer {
    background: var(--footer-bg) !important;
    padding: 1.8rem;
    border-top: 1px solid var(--table-border) !important;
    text-align: center;
    font-size: 0.98rem;
    color: var(--footer-text) !important;
    margin-top: 4rem !important;
    border-radius: var(--border-radius) var(--border-radius) 0 0;
    box-shadow: var(--shadow-light) !important;
    max-width: 900px;
    width: 100%;
    margin-left: auto;
    margin-right: auto;
    transition: all var(--transition);
    animation: fadeIn 1.5s ease-out;
}

.footer:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-dark);
}

::-webkit-scrollbar {
    width: 10px;
    height: 10px;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(#00D2FF, #10B981);
    border-radius: 6px;
    box-shadow: 0 0 10px rgba(0, 210, 255, 0.6);
}

::-webkit-scrollbar-track {
    background: transparent;
    border-radius: 6px;
}

@media (max-width: 768px) {
    .main-header { font-size: 2.3rem; }
    .section-container { padding: 1.6rem; }
    .metric-card { padding: 1.1rem; }
    .stButton > button { padding: 0.9rem 1.8rem; font-size: 1rem; }
}
</style>
""", unsafe_allow_html=True)

# === CLIENT SECRETS ===
def get_client_secrets():
    candidates = [
        os.path.abspath("client_secrets.json"),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "client_secrets.json")),
    ]
    source_path = next((path for path in candidates if os.path.exists(path)), None)
    if not source_path:
        raise FileNotFoundError("client_secrets.json was not found in the project root.")

    with open(source_path, "r", encoding="utf-8") as f:
        client_config = json.load(f)

    client_type = "installed" if "installed" in client_config else "web" if "web" in client_config else None
    if not client_type:
        raise ValueError('client_secrets.json must contain an "installed" or "web" OAuth client config.')

    redirect_uris = client_config[client_type].setdefault("redirect_uris", [])
    redirect_uri = get_streamlit_redirect_uri()
    if redirect_uri not in redirect_uris:
        redirect_uris.append(redirect_uri)

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        json.dump(client_config, f)
        temp_path = f.name
    return temp_path

def build_google_auth() -> GoogleAuth:
    client_json = get_client_secrets()
    gauth = GoogleAuth()
    gauth.settings['client_config_file'] = client_json
    gauth.settings['oauth_scope'] = [
        'https://www.googleapis.com/auth/drive.readonly',
        'https://www.googleapis.com/auth/userinfo.email'
    ]
    gauth.LoadClientConfigFile(client_json)
    return gauth

def get_streamlit_redirect_uri() -> str:
    try:
        from streamlit import config as st_config

        port = st_config.get_option("server.port") or 8501
    except Exception:
        port = 8501
    return f"http://localhost:{port}/checker"

def get_drive_auth_url() -> str:
    gauth = build_google_auth()
    gauth.GetFlow()
    gauth.flow.redirect_uri = get_streamlit_redirect_uri()
    return gauth.GetAuthUrl()

def disable_broken_local_proxy() -> List[str]:
    removed_vars: List[str] = []
    blocked_proxy = "http://127.0.0.1:9"
    for env_name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        if os.environ.get(env_name, "").strip().lower() == blocked_proxy:
            removed_vars.append(env_name)
            os.environ.pop(env_name, None)

    if removed_vars:
        logger.warning("Removed broken proxy settings for Google auth: %s", ", ".join(removed_vars))
    return removed_vars

def extract_auth_code(auth_input: str) -> str:
    auth_input = auth_input.strip()
    if "code=" not in auth_input:
        return unquote(auth_input)

    match = re.search(r"[?&]code=([^&]+)", auth_input)
    if not match:
        return unquote(auth_input)
    return unquote(match.group(1))

def make_drive_client(gauth: GoogleAuth) -> GoogleDrive:
    disable_broken_local_proxy()
    drive = GoogleDrive(gauth)
    credentials = Credentials(
        token=gauth.credentials.access_token,
        refresh_token=gauth.credentials.refresh_token,
        token_uri=gauth.credentials.token_uri,
        client_id=gauth.credentials.client_id,
        client_secret=gauth.credentials.client_secret
    )
    service = build('oauth2', 'v2', credentials=credentials)
    user_info = service.userinfo().get().execute()
    email = user_info.get('email', 'Unknown')
    st.markdown(f'<div class="success-box">Authenticated as: {email}</div>', unsafe_allow_html=True)
    st.session_state.drive_email = email
    return drive

def authenticate_drive(auth_input: str) -> GoogleDrive:
    code = extract_auth_code(auth_input)
    if not code:
        raise ValueError("Please paste the Google authorization code.")

    removed_proxy_vars = disable_broken_local_proxy()
    if removed_proxy_vars:
        st.info("Ignored a broken local proxy setting so Google authentication can continue.")

    gauth = build_google_auth()
    gauth.GetFlow()
    gauth.flow.redirect_uri = get_streamlit_redirect_uri()
    gauth.Auth(code)
    return make_drive_client(gauth)

def extract_folder_id(drive_link: str) -> str:
    m = re.search(r"(?:folders/|id=)([a-zA-Z0-9_-]+)", drive_link)
    if not m:
        st.markdown('<div class="error-box">Invalid Google Drive folder link.</div>', unsafe_allow_html=True)
        st.stop()
    return m.group(1)

def normalize_drive_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip().upper())

def display_drive_name(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip())

def strip_drive_extension(value: str) -> str:
    return re.sub(r"\.(CSV|XLSX?|TXT|LOG|ZIP|PDF)$", "", value, flags=re.IGNORECASE)

def clean_user_id(uid) -> str:
    if pd.isna(uid): return ""
    s = str(uid).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return s

def expected_category_from_folder(folder_name: str) -> str:
    category = normalize_drive_text(folder_name)
    known_categories = {
        "SUMMARY": "SUMMARY",
        "POSITION": "POSITION",
        "ORDERBOOK": "ORDERBOOK",
        "MULTI GRIDLOG": "MULTI GRIDLOG",
        "GRIDLOG": "GRIDLOG",
        "MTM SS": "MTM SS",
        "JAINAM OB": "JAINAM OB",
    }
    return known_categories.get(category, category)

def comparable_category_group(category: str) -> str:
    normalized = normalize_drive_text(category)
    if "SUMMARY" in normalized:
        return "SUMMARY"
    if "POSITION" in normalized:
        return "POSITION"
    if "ORDERBOOK" in normalized or "OB" in normalized:
        return "ORDERBOOK"
    if "GRIDLOG" in normalized:
        return "GRIDLOG"
    if "MTM" in normalized:
        return "MTM"
    return ""

def parse_drive_name_parts(name: str, expected_category: str) -> Dict[str, object]:
    clean_name = normalize_drive_text(strip_drive_extension(name))
    issues = []

    server_match = re.search(r"\bVS\d+\b", clean_name)
    loose_vs_match = re.search(r"\bVS(?:\s+|_+|-+)\d+\b|\bVS\b(?!\d)", clean_name)
    if not server_match:
        if loose_vs_match:
            issues.append("VS code must be written like VS22. Do not leave a space after VS.")
        else:
            issues.append("Missing VS code like VS22.")

    date_matches = re.findall(
        r"\b([0-3]?\d)\s+(JAN|JANUARY|FEB|FEBRUARY|MAR|MARCH|APR|APRIL|MAY|JUN|JUNE|JUL|JULY|AUG|AUGUST|SEP|SEPT|SEPTEMBER|OCT|OCTOBER|NOV|NOVEMBER|DEC|DECEMBER)\s+(\d{4})\b",
        clean_name,
    )
    date_values = [f"{int(day)} {month[:3]} {year}" for day, month, year in date_matches]
    if not date_values:
        issues.append("Missing date like 10 APR 2026.")
    elif len(set(date_values)) > 1:
        issues.append("Name contains more than one date.")

    if expected_category and expected_category.upper() not in clean_name:
        issues.append(f'Missing folder type "{expected_category}" in name.')

    return {
        "Server": server_match.group(0) if server_match else "",
        "Date": date_values[0] if date_values else "",
        "Issues": issues,
    }

def audit_drive_folder_names(drive: GoogleDrive, folder_id: str) -> pd.DataFrame:
    root_children = drive.ListFile({"q": f"'{folder_id}' in parents and trashed=false"}).GetList()
    category_folders = [
        item for item in root_children
        if item.get("mimeType") == "application/vnd.google-apps.folder"
    ]

    rows = []
    for folder in category_folders:
        folder_name = display_drive_name(folder.get("title", ""))
        expected_category = expected_category_from_folder(folder_name)
        try:
            children = drive.ListFile({"q": f"'{folder['id']}' in parents and trashed=false"}).GetList()
        except Exception as e:
            rows.append({
                "Folder": folder_name,
                "Name": "(could not open folder)",
                "Expected Type": expected_category,
                "Server": "",
                "Date": "",
                "Status": "Issue",
                "Issue Details": f"Could not read folder: {e}",
            })
            continue

        if not children:
            rows.append({
                "Folder": folder_name,
                "Name": "(empty folder)",
                "Expected Type": expected_category,
                "Server": "",
                "Date": "",
                "Status": "Issue",
                "Issue Details": "Folder is empty.",
            })
            continue

        for item in children:
            name = display_drive_name(item.get("title", ""))
            parsed = parse_drive_name_parts(name, expected_category)
            rows.append({
                "Folder": folder_name,
                "Name": name,
                "Expected Type": expected_category,
                "Compare Group": comparable_category_group(expected_category),
                "Server": parsed["Server"],
                "Date": parsed["Date"],
                "Status": "OK" if not parsed["Issues"] else "Issue",
                "Issue Details": "; ".join(parsed["Issues"]) if parsed["Issues"] else "None",
            })

    compare_groups = {"SUMMARY", "POSITION", "ORDERBOOK", "GRIDLOG", "MTM"}
    comparable_rows = [
        row for row in rows
        if row.get("Compare Group") in compare_groups and row.get("Server") and row.get("Date")
    ]
    dates_by_server = {}
    for row in comparable_rows:
        server = row["Server"]
        dates_by_server.setdefault(server, {})
        dates_by_server[server][row["Compare Group"]] = row["Date"]

    for row in comparable_rows:
        server_dates = dates_by_server.get(row["Server"], {})
        unique_dates = sorted(set(server_dates.values()))
        if len(unique_dates) <= 1:
            continue

        date_to_groups = {}
        for group, date in server_dates.items():
            date_to_groups.setdefault(date, []).append(group)

        odd_groups = []
        expected_date = ""
        for date, groups in date_to_groups.items():
            if len(groups) == 1:
                odd_groups.extend(groups)
            else:
                expected_date = date

        if len(odd_groups) == 1 and expected_date:
            odd_group = odd_groups[0]
            odd_date = server_dates[odd_group]
            mismatch_msg = (
                f"Date mismatch for {row['Server']}: {odd_group} has {odd_date}, "
                f"but the other folders have {expected_date}. "
                f"All dates: " + ", ".join(f"{group}={date}" for group, date in sorted(server_dates.items()))
            )
        else:
            mismatch_msg = (
                f"Date mismatch for {row['Server']} across folders: " +
                ", ".join(f"{group}={date}" for group, date in sorted(server_dates.items()))
            )
        current_issue = row.get("Issue Details", "None")
        row["Issue Details"] = mismatch_msg if current_issue == "None" else f"{current_issue}; {mismatch_msg}"
        row["Status"] = "Issue"

    for row in rows:
        row.pop("Compare Group", None)

    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["Folder", "Name", "Expected Type", "Server", "Date", "Status", "Issue Details"])

def render_drive_name_audit(drive: GoogleDrive, folder_id: str) -> None:
    st.markdown('<div class="section-title">Drive naming check</div>', unsafe_allow_html=True)
    with st.spinner("Checking Drive folder names..."):
        try:
            audit_df = audit_drive_folder_names(drive, folder_id)
        except Exception as e:
            st.markdown(f'<div class="error-box">Drive naming check failed: {e}</div>', unsafe_allow_html=True)
            return

    if audit_df.empty:
        st.markdown('<div class="warning-box">No folders found inside the selected Drive folder.</div>', unsafe_allow_html=True)
        return

    issue_df = audit_df[audit_df["Status"] != "OK"]
    ok_count = len(audit_df) - len(issue_df)

    # --- FOLDER-WISE FILE COUNTS ---
    st.markdown('<div style="margin-top:1.5rem; font-weight:800; font-size:1.1rem; color:var(--text-soft); text-transform:uppercase; letter-spacing:0.05em;">Folder File Counts</div>', unsafe_allow_html=True)
    if not audit_df.empty and "Folder" in audit_df.columns:
        counts = audit_df.groupby("Folder").size().reset_index(name="n")
        stats_html = "".join([f'<div class="audit-stat"><div class="audit-label">{html.escape(str(r["Folder"]))}</div><div class="audit-value">{r["n"]}</div></div>' for _, r in counts.iterrows()])
        st.markdown(f'<div class="audit-grid">{stats_html}</div>', unsafe_allow_html=True)

    st.markdown('<div style="margin-top:1.5rem; font-weight:800; font-size:1.1rem; color:var(--text-soft); text-transform:uppercase; letter-spacing:0.05em;">Overall Status</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="audit-grid">
            <div class="audit-stat">
                <div class="audit-label">Total Files</div>
                <div class="audit-value">{len(audit_df)}</div>
            </div>
            <div class="audit-stat">
                <div class="audit-label">Total OK</div>
                <div class="audit-value">{ok_count}</div>
            </div>
            <div class="audit-stat">
                <div class="audit-label">Total Issues</div>
                <div class="audit-value">{len(issue_df)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not issue_df.empty:
        st.markdown('<div class="error-box">Some Drive names do not match the required format: VS22 10 APR 2026 SUMMARY.</div>', unsafe_allow_html=True)
        issue_cards = []
        for _, row in issue_df.head(12).iterrows():
            folder = html.escape(str(row.get("Folder", "")))
            name = html.escape(str(row.get("Name", "")))
            expected_type = html.escape(str(row.get("Expected Type", "")))
            server = html.escape(str(row.get("Server", "")) or "Missing VS")
            date = html.escape(str(row.get("Date", "")) or "Missing date")
            details = html.escape(str(row.get("Issue Details", "")))
            issue_cards.append(
                '<div class="audit-issue-card">'
                '<div class="audit-issue-top">'
                f'<div class="audit-name">{name}</div>'
                f'<div class="audit-folder">{folder}</div>'
                '</div>'
                '<div class="audit-issue-body">'
                f'{details}'
                '<div class="audit-meta">'
                f'<span class="audit-chip">Expected: {expected_type}</span>'
                f'<span class="audit-chip">{server}</span>'
                f'<span class="audit-chip">{date}</span>'
                '</div>'
                '</div>'
                '</div>'
            )
        st.markdown('<div class="audit-list">' + "".join(issue_cards) + '</div>', unsafe_allow_html=True)
        if len(issue_df) > 12:
            st.caption(f"Showing first 12 issues. Open the full details below to see all {len(issue_df)} issue rows.")
    else:
        st.markdown('<div class="success-box">All checked Drive names match the required naming format and date.</div>', unsafe_allow_html=True)

    with st.expander("Full Drive naming details"):
        display_df = audit_df[["Folder", "Name", "Expected Type", "Server", "Date", "Status", "Issue Details"]]
        st.dataframe(
            display_df,
            width="stretch",
            height=360,
            hide_index=True,
            column_config={
                "Folder": st.column_config.TextColumn("Folder", width="small"),
                "Name": st.column_config.TextColumn("Name", width="large"),
                "Expected Type": st.column_config.TextColumn("Expected", width="small"),
                "Server": st.column_config.TextColumn("Server", width="small"),
                "Date": st.column_config.TextColumn("Date", width="small"),
                "Status": st.column_config.TextColumn("Status", width="small"),
                "Issue Details": st.column_config.TextColumn("Issue", width="large"),
            },
        )

# === MAIN VALIDATION FUNCTION ===
def check_summary_users(drive: GoogleDrive, folder_id: str, ref_lookup: Dict[str, Dict[str, List[str]]], results_container) -> None:
    print(ref_lookup)
    logger.info(f"Starting validation for folder ID: {folder_id}")
    progress_bar = results_container.progress(0.0)
    status_text = results_container.empty()
    try:
        root_folder = drive.CreateFile({"id": folder_id})
        root_folder.FetchMetadata(fields="title,permissions")
        status_text.text("Fetching folder structure...")
        progress_bar.progress(0.1)
    except Exception as e:
        error_msg = f"Failed to access folder: {str(e)}"
        if "insufficient permissions" in str(e).lower():
            error_msg += " Ensure the folder is shared with the authenticated account."
        results_container.markdown(f'<div class="error-box">{error_msg}</div>', unsafe_allow_html=True)
        return

    children = drive.ListFile({"q": f"'{folder_id}' in parents and trashed=false"}).GetList()
    folder_map = {f["title"].lower(): f["id"] for f in children if f["mimeType"] == "application/vnd.google-apps.folder"}
    if "summary" not in folder_map:
        results_container.markdown('<div class="warning-box">No "summary" sub-folder found.</div>', unsafe_allow_html=True)
        return

    summary_id = folder_map["summary"]
    summary_files = drive.ListFile({"q": f"'{summary_id}' in parents and trashed=false"}).GetList()
    summary_file_count = sum(
        1 for f in summary_files
        if f.get("mimeType") != "application/vnd.google-apps.folder"
    )
    excel_files = [f for f in summary_files if f["title"].lower().endswith((".xlsx", ".xls"))]
    results_container.markdown(
        f"""
        <div class="audit-grid">
            <div class="audit-stat">
                <div class="audit-label">Summary Items</div>
                <div class="audit-value">{len(summary_files)}</div>
            </div>
            <div class="audit-stat">
                <div class="audit-label">Summary Files</div>
                <div class="audit-value">{summary_file_count}</div>
            </div>
            <div class="audit-stat">
                <div class="audit-label">Excel Matched</div>
                <div class="audit-value">{len(excel_files)}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if not excel_files:
        results_container.markdown('<div class="warning-box">No Excel files found in "summary" folder.</div>', unsafe_allow_html=True)
        return
    results_container.markdown(f'<div class="success-box">Found {len(excel_files)} Excel files to analyze.</div>', unsafe_allow_html=True)

    all_results = []
    total_files = len(excel_files)
    for idx, file_meta in enumerate(excel_files):
        title = file_meta["title"]
        status_text.text(f"Processing {title} ({idx + 1}/{total_files})...")
        progress_value = 0.15 + (0.85 * (idx / max(total_files, 1)))
        progress_bar.progress(min(progress_value, 1.0))

        try:
            content_buffer = file_meta.GetContentIOBuffer()
            excel_bytes = content_buffer.read()
        except Exception as e:
            results_container.markdown(f'<div class="error-box">Download failed for {title}: {e}</div>', unsafe_allow_html=True)
            continue

        try:
            xl = pd.read_excel(io.BytesIO(excel_bytes), sheet_name=None, engine="openpyxl")
        except Exception as e:
            results_container.markdown(f'<div class="error-box">Could not read {title}: {e}</div>', unsafe_allow_html=True)
            continue

        sheet_count = len(xl)
        users_sheet_name = next((name for name in xl if name.strip().lower() == "users"), None)
        if not users_sheet_name:
            continue

        users_df = xl[users_sheet_name]
        users_df_columns = [col.lower() for col in users_df.columns]
        if "userid" not in users_df_columns:
            continue

        userid_col = users_df.columns[users_df_columns.index("userid")]
        algo_col = users_df.columns[users_df_columns.index("algo")] if "algo" in users_df_columns else None
        server_col = users_df.columns[users_df_columns.index("server")] if "server" in users_df_columns else None
        algos = users_df[algo_col].unique() if algo_col else []
        servers = users_df[server_col].unique() if server_col else []
        algo_ok = len(algos) == 1
        server_ok = len(servers) == 1
        multiple_algo_msg = f"File contains {len(algos)} different ALGO values - expected 1." if len(algos) > 1 else None
        multiple_server_msg = f"File contains {len(servers)} different SERVER values - expected 1." if len(servers) > 1 else None

        all_users_in_excel_set: Set[str] = {clean_user_id(uid) for uid in users_df[userid_col].dropna()}
        users_count_msg = f"Found {len(all_users_in_excel_set)} distinct users in '{users_sheet_name}'."

        ref_algo = str(algos[0]) if algo_ok and len(algos) > 0 else None
        ref_server = str(servers[0]) if server_ok and len(servers) > 0 else None

        str_lookup = {
            str(algo): {str(srv): users for srv, users in srv_dict.items()}
            for algo, srv_dict in ref_lookup.items()
        }
        raw_user_list = str_lookup.get(ref_algo, {}).get(ref_server, []) if ref_algo and ref_server else []
        ref_user_set = {
            clean_user_id(uid)
            for uid in raw_user_list
            if pd.notna(uid) and str(uid).strip()
        }

        missing_in_excel = sorted(ref_user_set - all_users_in_excel_set)
        extra_in_excel = sorted(all_users_in_excel_set - ref_user_set)
        reference_match = (ref_algo and ref_server) and (ref_user_set == all_users_in_excel_set)
        match_text = "match" if reference_match else "DO NOT match"
        reference_msg = (
            f"**Reference check (algo={ref_algo}, server={ref_server}):** user lists {match_text}."
            if ref_algo and ref_server
            else "ALGO or SERVER missing - skipping reference check."
        )

        file_issues = []
        if not algo_ok:
            file_issues.append("Algo mismatch")
        if not server_ok:
            file_issues.append("Server mismatch")
        if ref_algo and ref_server and not reference_match:
            file_issues.append("Reference mismatch")

        skipped_sheets = []
        sheet_results = {}
        sheet_issue_count = 0
        for sheet_name, sheet_df in xl.items():
            if sheet_name == users_sheet_name:
                continue
            sheet_df_columns = [col.lower() for col in sheet_df.columns]
            if "user id" not in sheet_df_columns:
                skipped_sheets.append(sheet_name)
                continue
            user_id_col = sheet_df.columns[sheet_df_columns.index("user id")]
            present_set: Set[str] = {clean_user_id(uid) for uid in sheet_df[user_id_col].dropna()}
            missing = sorted(all_users_in_excel_set - present_set)
            extra = sorted(present_set - all_users_in_excel_set)
            if missing or extra:
                sheet_issue_count += 1
                item_msgs = []
                if missing:
                    item_msgs.append(f"Missing: {', '.join(missing)}")
                if extra:
                    item_msgs.append(f"Extra: {', '.join(extra)}")
                file_issues.append(f"{sheet_name}: {' | '.join(item_msgs)}")
            status = "All match" if not (missing or extra) else "Issue"
            sheet_results[sheet_name] = {"status": status, "missing": missing, "extra": extra}

        total_issues = len(file_issues)
        algo_str = ref_algo if algo_ok else ", ".join(map(str, algos))
        server_str = ref_server if server_ok else ", ".join(map(str, servers))

        all_results.append({
            "File": title,
            "Algo": algo_str,
            "Server": server_str,
            "Sheet Count": f"{sheet_count} / 7",
            "Algo OK": algo_ok,
            "Server OK": server_ok,
            "Reference Match": reference_match if ref_algo and ref_server else "N/A",
            "Sheet Issues": sheet_issue_count,
            "Total Issues": total_issues,
            "Issues Details": ", ".join(file_issues) if file_issues else "None",
            "multiple_algo_msg": multiple_algo_msg,
            "multiple_server_msg": multiple_server_msg,
            "users_count_msg": users_count_msg,
            "reference_msg": reference_msg,
            "skipped_sheets": skipped_sheets,
            "sheet_results": sheet_results,
            "Missing in Excel (ref only)": ", ".join(missing_in_excel) if missing_in_excel else "None",
            "Extra in Excel (Excel only)": ", ".join(extra_in_excel) if extra_in_excel else "None",
            "_found_users": all_users_in_excel_set,
            "_algo_val": ref_algo,
            "_srv_val": ref_server
        })

    progress_bar.progress(1.0)
    status_text.text("Analysis complete!")

    with results_container.container():
        st.markdown("""
        <div style='font-size:1.6rem;padding-bottom:0.75rem;background:linear-gradient(90deg,#1D4ED8,#10B981);background-clip:text;-webkit-background-clip:text;color:transparent;font-weight:700;letter-spacing:0.02em;text-align:center;'>
        Summary Report
        </div>
        """, unsafe_allow_html=True)

        expected_pairs = set()
        expected_users_list = []
        for algo, srv_dict in ref_lookup.items():
            for srv, users in srv_dict.items():
                expected_pairs.add((str(algo), str(srv)))
                for u in users:
                    expected_users_list.append((str(algo), str(srv), clean_user_id(u)))

        processed_pairs = set()
        processed_users = set()
        for res in all_results:
            if res.get("_algo_val") and res.get("_srv_val"):
                a, s = str(res["_algo_val"]), str(res["_srv_val"])
                processed_pairs.add((a, s))
                for u in res["_found_users"]:
                    processed_users.add((a, s, clean_user_id(u)))

        missing_files = sorted(list(expected_pairs - processed_pairs))
        missing_users = sorted(list(set(expected_users_list) - processed_users))
        summary_df = pd.DataFrame(all_results)

        def highlight_errors(row):
            styles = [''] * len(row)
            if not row['Algo OK']:
                styles[summary_df.columns.get_loc('Algo OK')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if not row['Server OK']:
                styles[summary_df.columns.get_loc('Server OK')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if row['Reference Match'] is False:
                styles[summary_df.columns.get_loc('Reference Match')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if row['Sheet Issues'] > 0:
                styles[summary_df.columns.get_loc('Sheet Issues')] = 'background: var(--warning-bg);color:var(--warning-text);font-weight:600;'
            if row['Total Issues'] > 0:
                styles[summary_df.columns.get_loc('Total Issues')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            return styles

        styled_df = summary_df.style.apply(highlight_errors, axis=1).set_table_styles([
            {'selector': 'th', 'props': [('background', 'var(--header-bg)'), ('color', 'var(--header-text)'), ('font-weight', '600'), ('padding', '1rem'), ('text-align', 'left'), ('font-size', '1rem'), ('position', 'sticky'), ('top', '0'), ('z-index', '1'), ('white-space', 'normal'), ('text-overflow', 'ellipsis'), ('overflow', 'hidden')]},
            {'selector': 'td', 'props': [('padding', '1rem'), ('font-size', '0.95rem'), ('border-bottom', '1px solid var(--table-border)'), ('white-space', 'normal'), ('text-overflow', 'ellipsis'), ('overflow', 'hidden')]},
            {'selector': 'tr:nth-child(even)', 'props': [('background-color', 'rgba(243,244,246,0.4)')]},
            {'selector': 'tr:hover', 'props': [('background', 'var(--hover-row-bg)'), ('transform', 'scale(1.005)')]}
        ]).set_properties(**{'border': '1px solid var(--table-border)', 'border-radius': 'var(--border-radius)', 'background': 'var(--metric-bg)'})

        st.dataframe(styled_df, width="stretch", height=450)

        total_processed = len(all_results)
        ok_files = sum(1 for r in all_results if r["Total Issues"] == 0)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Files Processed</b></span><br>{total_processed}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Files OK</b></span><br>{ok_files}</div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Missing Files</b></span><br>{len(missing_files)}</div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Missing Users</b></span><br>{len(missing_users)}</div>', unsafe_allow_html=True)

        if missing_files:
            with st.expander(f"Missing Files ({len(missing_files)})"):
                st.markdown('<div class="warning-box">The following Expected (Algo, Server) pairs from CSV were not found in the summary folder:</div>', unsafe_allow_html=True)
                st.table(pd.DataFrame(missing_files, columns=["Expected Algo", "Expected Server"]))

        if missing_users:
            with st.expander(f"Missing Users (Total: {len(missing_users)})"):
                st.markdown('<div class="error-box">User IDs present in Reference CSV but NOT found in their respective Summary files:</div>', unsafe_allow_html=True)
                st.dataframe(pd.DataFrame(missing_users, columns=["Algo", "Server", "User ID"]), width="stretch", hide_index=True)

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            summary_df_reordered = summary_df[["File", "Algo", "Server", "Sheet Count", "Algo OK", "Server OK", "Reference Match", "Sheet Issues", "Total Issues", "Issues Details", "Missing in Excel (ref only)", "Extra in Excel (Excel only)"]]
            summary_df_reordered.to_excel(writer, sheet_name='Summary', index=False)

            details_rows = []
            for result in all_results:
                row = {"File": result["File"], "Algo": result["Algo"], "Server": result["Server"]}
                for sheet_name, data in result["sheet_results"].items():
                    row[f"{sheet_name}_Status"] = data["status"]
                    row[f"{sheet_name}_Missing"] = ", ".join(data["missing"]) if data["missing"] else ""
                    row[f"{sheet_name}_Extra"] = ", ".join(data["extra"]) if data["extra"] else ""
                details_rows.append(row)
            pd.DataFrame(details_rows).to_excel(writer, sheet_name='Details', index=False)

        st.download_button(
            "Download Summary Excel",
            buffer.getvalue(),
            file_name="summary_check_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )

    with results_container.container():
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
        st.markdown("""
        <div style='font-size:1.6rem;padding-bottom:0.75rem;background:linear-gradient(90deg,#10B981,#1D4ED8);background-clip:text;-webkit-background-clip:text;color:transparent;font-weight:700;letter-spacing:0.02em;text-align:center;'>
        Detailed Reports
        </div>
        """, unsafe_allow_html=True)
        for result in all_results:
            with st.expander(f"{result['File']} | {result['Total Issues']} Issues"):
                m1, m2, m3 = st.columns(3)
                m1.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Users in Excel</span><br>{len(result["_found_users"])}</div>', unsafe_allow_html=True)
                m2.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Algo/Server</span><br>{result["Algo"]}/{result["Server"]}</div>', unsafe_allow_html=True)
                status_color = "var(--success)" if result["Total Issues"] == 0 else "var(--error)"
                m3.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Status</span><br><span style="color:{status_color};">{"OK" if result["Total Issues"] == 0 else "Action Required"}</span></div>', unsafe_allow_html=True)

                if result['multiple_algo_msg'] or result['multiple_server_msg']:
                    st.markdown('<div class="warning-box"><b>Structural Mismatches:</b></div>', unsafe_allow_html=True)
                    if result['multiple_algo_msg']:
                        st.caption(f"- {result['multiple_algo_msg']}")
                    if result['multiple_server_msg']:
                        st.caption(f"- {result['multiple_server_msg']}")

                if result["Missing in Excel (ref only)"] != "None" or result["Extra in Excel (Excel only)"] != "None":
                    st.markdown('<div class="info-box"><b>User List Discrepancies (Reference vs Users Sheet):</b></div>', unsafe_allow_html=True)
                    if result["Missing in Excel (ref only)"] != "None":
                        st.error(f"Missing in Excel (exists in CSV): {result['Missing in Excel (ref only)']}")
                    if result["Extra in Excel (Excel only)"] != "None":
                        st.warning(f"Extra in Excel (not in CSV): {result['Extra in Excel (Excel only)']}")

                st.markdown("---")
                st.markdown("#### Per-Sheet User Validation")

                sheet_data = []
                for sheet_name, data in result['sheet_results'].items():
                    sheet_data.append({
                        "Sheet Name": sheet_name,
                        "Status": "OK" if data['status'] == "All match" else "Issue",
                        "Missing": ", ".join(data['missing']) if data['missing'] else "-",
                        "Extra": ", ".join(data['extra']) if data['extra'] else "-"
                    })

                for s in result['skipped_sheets']:
                    sheet_data.append({"Sheet Name": s, "Status": "No User ID Col", "Missing": "N/A", "Extra": "N/A"})

                st.table(pd.DataFrame(sheet_data))

# ---- New: process local uploaded Excel files (same logic as Drive-version but for UploadedFile list) ----
def check_summary_local(uploaded_files: List[io.BytesIO], ref_lookup: Dict[str, Dict[str, List[str]]], results_container) -> None:
    logger.info("Starting local validation for uploaded files")
    progress_bar = results_container.progress(0.0)
    status_text = results_container.empty()

    if not uploaded_files:
        results_container.markdown('<div class="warning-box">No files uploaded.</div>', unsafe_allow_html=True)
        return

    results_container.markdown(f'<div class="success-box">Found {len(uploaded_files)} local Excel files to analyze.</div>', unsafe_allow_html=True)
    all_results = []
    total = len(uploaded_files)
    for idx, uploaded_file in enumerate(uploaded_files):
        try:
            title = uploaded_file.name if hasattr(uploaded_file, "name") else f"uploaded_{idx+1}.xlsx"
        except Exception:
            title = f"uploaded_{idx+1}.xlsx"
        status_text.text(f"Processing {title} ({idx+1}/{total})...")
        progress_bar.progress(0.05 + 0.9 * (idx / max(1, total)))

        try:
            data = uploaded_file.read() if hasattr(uploaded_file, "read") else uploaded_file.getvalue()
            xl = pd.read_excel(io.BytesIO(data), sheet_name=None, engine="openpyxl")
        except Exception as e:
            results_container.markdown(f'<div class="error-box">Could not read {title}: {e}</div>', unsafe_allow_html=True)
            continue

        # reuse same per-file processing as above
        sheet_count = len(xl)
        users_sheet_name = next((name for name in xl if name.strip().lower() == "users"), None)
        if not users_sheet_name:
            continue
        users_df = xl[users_sheet_name]
        users_df_columns = [col.lower() for col in users_df.columns]
        if "userid" not in users_df_columns:
            continue
        userid_col = users_df.columns[users_df_columns.index("userid")]
        algo_col = users_df.columns[users_df_columns.index("algo")] if "algo" in users_df_columns else None
        server_col = users_df.columns[users_df_columns.index("server")] if "server" in users_df_columns else None
        algos = users_df[algo_col].unique() if algo_col else []
        servers = users_df[server_col].unique() if server_col else []
        algo_ok = len(algos) == 1
        server_ok = len(servers) == 1
        multiple_algo_msg = f"File contains {len(algos)} different ALGO values â€“ expected 1." if len(algos) > 1 else None
        multiple_server_msg = f"File contains {len(servers)} different SERVER values â€“ expected 1." if len(servers) > 1 else None

        all_users_in_excel_set: Set[str] = {str(uid).strip() for uid in users_df[userid_col].dropna()}
        users_count_msg = f"Found {len(all_users_in_excel_set)} distinct users in '{users_sheet_name}'."

        ref_algo   = str(algos[0]) if algo_ok and len(algos) > 0 else None
        ref_server = str(servers[0]) if server_ok and len(servers) > 0 else None

        lookup_algo   = ref_algo
        lookup_server = ref_server

        str_lookup = {
            str(algo): {
                str(srv): users
                for srv, users in srv_dict.items()
            }
            for algo, srv_dict in ref_lookup.items()
        }

        raw_user_list = (
            str_lookup.get(lookup_algo, {}).get(lookup_server, [])
            if lookup_algo and lookup_server
            else []
        )

        ref_user_set = {
            str(uid).strip()
            for uid in raw_user_list
            if pd.notna(uid) and str(uid).strip()
        }

        missing_in_excel = sorted(ref_user_set - all_users_in_excel_set)
        extra_in_excel   = sorted(all_users_in_excel_set - ref_user_set)
        reference_match = (ref_algo and ref_server) and (ref_user_set == all_users_in_excel_set)
        match_text = "match" if reference_match else "DO NOT match"
        reference_msg = (
            f"**Reference check (algo={ref_algo}, server={ref_server}):** user lists {match_text}."
            if ref_algo and ref_server
            else "ALGO or SERVER missing â€“ skipping reference check."
        )

        file_issues = []
        if not algo_ok: file_issues.append("Algo mismatch")
        if not server_ok: file_issues.append("Server mismatch")
        if ref_algo and ref_server and not reference_match: file_issues.append("Reference mismatch")

        skipped_sheets = []
        sheet_results = {}
        sheet_issue_count = 0
        for sheet_name, sheet_df in xl.items():
            if sheet_name == users_sheet_name: continue
            sheet_df_columns = [col.lower() for col in sheet_df.columns]
            if "user id" not in sheet_df_columns:
                skipped_sheets.append(sheet_name)
                continue
            user_id_col = sheet_df.columns[sheet_df_columns.index("user id")]
            present_set: Set[str] = {clean_user_id(uid) for uid in sheet_df[user_id_col].dropna()}
            missing = sorted(all_users_in_excel_set - present_set)
            extra = sorted(present_set - all_users_in_excel_set)
            if missing or extra:
                sheet_issue_count += 1
                item_msgs = []
                if missing: item_msgs.append(f"Missing: {', '.join(missing)}")
                if extra: item_msgs.append(f"Extra: {', '.join(extra)}")
                file_issues.append(f"{sheet_name}: {' | '.join(item_msgs)}")
            status = "All match" if not (missing or extra) else "Issue"
            sheet_results[sheet_name] = {"status": status, "missing": missing, "extra": extra}

        total_issues = len(file_issues)
        algo_str = ref_algo if algo_ok else ", ".join(map(str, algos))
        server_str = ref_server if server_ok else ", ".join(map(str, servers))

        all_results.append({
            "File": title,
            "Algo": algo_str,
            "Server": server_str,
            "Sheet Count": f"{sheet_count} / 7",
            "Algo OK": algo_ok,
            "Server OK": server_ok,
            "Reference Match": reference_match if ref_algo and ref_server else "N/A",
            "Sheet Issues": sheet_issue_count,
            "Total Issues": total_issues,
            "Issues Details": ", ".join(file_issues) if file_issues else "None",
            "multiple_algo_msg": multiple_algo_msg,
            "multiple_server_msg": multiple_server_msg,
            "users_count_msg": users_count_msg,
            "reference_msg": reference_msg,
            "skipped_sheets": skipped_sheets,
            "sheet_results": sheet_results,
            "Missing in Excel (ref only)": ", ".join(missing_in_excel) if missing_in_excel else "None",
            "Extra in Excel (Excel only)": ", ".join(extra_in_excel) if extra_in_excel else "None",
            "_found_users": all_users_in_excel_set,
            "_algo_val": ref_algo,
            "_srv_val": ref_server
        })

    progress_bar.progress(1.0)
    status_text.text("Analysis complete!")

    # Reuse the same summary/render logic as in drive-version by injecting into a temporary container
    with results_container.container():
        st.markdown("""
        <div style='font-size:1.6rem;padding-bottom:0.75rem;background:linear-gradient(90deg,#1D4ED8,#10B981);background-clip:text;-webkit-background-clip:text;color:transparent;font-weight:700;letter-spacing:0.02em;text-align:center;'>
        Summary Report
        </div>
        """, unsafe_allow_html=True)

        # --- CALCULATE MISSING FILES & USERS (LOCAL) ---
        expected_pairs = set()
        expected_users_list = []
        for algo, srv_dict in ref_lookup.items():
            for srv, users in srv_dict.items():
                expected_pairs.add((str(algo), str(srv)))
                for u in users:
                    expected_users_list.append((str(algo), str(srv), str(u)))
        
        processed_pairs = set()
        processed_users = set()
        for res in all_results:
            if res.get("_algo_val") and res.get("_srv_val"):
                a, s = str(res["_algo_val"]), str(res["_srv_val"])
                processed_pairs.add((a, s))
                for u in res["_found_users"]:
                    processed_users.add((a, s, str(u)))
        
        missing_files = sorted(list(expected_pairs - processed_pairs))
        missing_users = sorted(list(set(expected_users_list) - processed_users))

        summary_df = pd.DataFrame(all_results) if all_results else pd.DataFrame()
        if summary_df.empty:
            st.markdown('<div class="warning-box">No valid "Users" sheets found in uploaded files.</div>', unsafe_allow_html=True)
            return

        def highlight_errors(row):
            styles = [''] * len(row)
            if not row['Algo OK']:
                styles[summary_df.columns.get_loc('Algo OK')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if not row['Server OK']:
                styles[summary_df.columns.get_loc('Server OK')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if row['Reference Match'] == False:
                styles[summary_df.columns.get_loc('Reference Match')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            if row['Sheet Issues'] > 0:
                styles[summary_df.columns.get_loc('Sheet Issues')] = 'background: var(--warning-bg);color:var(--warning-text);font-weight:600;'
            if row['Total Issues'] > 0:
                styles[summary_df.columns.get_loc('Total Issues')] = 'background: var(--error-bg);color:var(--error-text);font-weight:600;'
            return styles

        styled_df = summary_df.style.apply(highlight_errors, axis=1)
        st.dataframe(styled_df, width="stretch", height=450)

        total_files = len(all_results)
        ok_files = sum(1 for r in all_results if r["Total Issues"] == 0)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Files Processed</b></span><br>{total_files}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Files OK</b></span><br>{ok_files}</div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Missing Files</b></span><br>{len(missing_files)}</div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.2rem;"><b>Missing Users</b></span><br>{len(missing_users)}</div>', unsafe_allow_html=True)

        if missing_files:
            with st.expander(f"âš ï¸ Missing Files ({len(missing_files)})"):
                st.markdown('<div class="warning-box">The following Expected (Algo, Server) pairs from CSV were not found in the uploaded files:</div>', unsafe_allow_html=True)
                mdf = pd.DataFrame(missing_files, columns=["Expected Algo", "Expected Server"])
                st.table(mdf)

        if missing_users:
            with st.expander(f"âŒ Missing Users (Total: {len(missing_users)})"):
                st.markdown('<div class="error-box">User IDs present in Reference CSV but NOT found in their respective Summary files:</div>', unsafe_allow_html=True)
                mudf = pd.DataFrame(missing_users, columns=["Algo", "Server", "User ID"])
                st.dataframe(mudf, width="stretch", hide_index=True)

        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
            summary_df_reordered = summary_df[["File", "Algo", "Server", "Sheet Count",
                                               "Algo OK", "Server OK", "Reference Match",
                                               "Sheet Issues", "Total Issues", "Issues Details",
                                               "Missing in Excel (ref only)", "Extra in Excel (Excel only)"]]
            summary_df_reordered.to_excel(writer, sheet_name='Summary', index=False)

            details_rows = []
            for result in all_results:
                row = {"File": result["File"], "Algo": result["Algo"], "Server": result["Server"]}
                for sheet_name, data in result["sheet_results"].items():
                    row[f"{sheet_name}_Status"] = data["status"]
                    row[f"{sheet_name}_Missing"] = ", ".join(data["missing"]) if data["missing"] else ""
                    row[f"{sheet_name}_Extra"]   = ", ".join(data["extra"])   if data["extra"]   else ""
                details_rows.append(row)
            details_df = pd.DataFrame(details_rows)
            details_df.to_excel(writer, sheet_name='Details', index=False)

        st.download_button(
            "Download Summary Excel",
            buffer.getvalue(),
            file_name="summary_check_report_local.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch"
        )
        
        # === DETAILED REPORTS (LOCAL) ===
        with results_container.container():
            st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)
            st.markdown("""
            <div style='font-size:1.6rem;padding-bottom:0.75rem;background:linear-gradient(90deg,#10B981,#1D4ED8);background-clip:text;-webkit-background-clip:text;color:transparent;font-weight:700;letter-spacing:0.02em;text-align:center;'>
            Detailed Reports
            </div>
            """, unsafe_allow_html=True)
            for result in all_results:
                with st.expander(f"ðŸ” {result['File']} | {result['Total Issues']} Issues"):
                    # Header metrics for this specific file
                    m1, m2, m3 = st.columns(3)
                    m1.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Users in Excel</span><br>{len(result["_found_users"])}</div>', unsafe_allow_html=True)
                    m2.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Algo/Server</span><br>{result["Algo"]}/{result["Server"]}</div>', unsafe_allow_html=True)
                    status_color = "var(--success)" if result["Total Issues"] == 0 else "var(--error)"
                    m3.markdown(f'<div class="metric-card"><span style="font-size:0.9rem;">Status</span><br><span style="color:{status_color};">{"OK" if result["Total Issues"] == 0 else "Action Required"}</span></div>', unsafe_allow_html=True)

                    if result['multiple_algo_msg'] or result['multiple_server_msg']:
                        st.markdown('<div class="warning-box"><b>Structural Mismatches:</b></div>', unsafe_allow_html=True)
                        if result['multiple_algo_msg']: st.caption(f"â€¢ {result['multiple_algo_msg']}")
                        if result['multiple_server_msg']: st.caption(f"â€¢ {result['multiple_server_msg']}")
                    
                    if result["Missing in Excel (ref only)"] != "None" or result["Extra in Excel (Excel only)"] != "None":
                        st.markdown('<div class="info-box"><b>User List Discrepancies:</b></div>', unsafe_allow_html=True)
                        if result["Missing in Excel (ref only)"] != "None":
                            st.error(f"Missing in Excel (exists in CSV): {result['Missing in Excel (ref only)']}")
                        if result["Extra in Excel (Excel only)"] != "None":
                            st.warning(f"Extra in Excel (not in CSV): {result['Extra in Excel (Excel only)']}")

                    st.markdown("---")
                    st.markdown("#### Per-Sheet User Validation")
                    
                    sheet_data = []
                    for sheet_name, data in result['sheet_results'].items():
                        sheet_data.append({
                            "Sheet Name": sheet_name,
                            "Status": "âœ… OK" if data['status'] == "All match" else "âŒ Issue",
                            "Missing": ", ".join(data['missing']) if data['missing'] else "-",
                            "Extra": ", ".join(data['extra']) if data['extra'] else "-"
                        })
                    
                    for s in result['skipped_sheets']:
                        sheet_data.append({"Sheet Name": s, "Status": "âš ï¸ No User ID Col", "Missing": "N/A", "Extra": "N/A"})
                    
                    st.table(pd.DataFrame(sheet_data))


# === SIMPLE WORKFLOW UI ===
def apply_simple_workflow_ui():
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

:root {
    --page-bg: #f7fafc;
    --text-main: #162033;
    --text-soft: #5f6f86;
    --panel-bg: rgba(255, 255, 255, 0.86);
    --panel-line: rgba(95, 111, 134, 0.22);
    --brand-blue: #2563eb;
    --brand-green: #059669;
    --brand-pink: #db2777;
}

html, body, .stApp, .main, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
    color: var(--text-main) !important;
}

.stApp, [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 15% 16%, rgba(37, 99, 235, 0.16), transparent 26%),
        radial-gradient(circle at 86% 20%, rgba(5, 150, 105, 0.16), transparent 24%),
        radial-gradient(circle at 72% 88%, rgba(219, 39, 119, 0.11), transparent 26%),
        linear-gradient(135deg, #f8fbff 0%, #edf7f3 52%, #fff7fb 100%) !important;
    background-size: 145% 145% !important;
    animation: simpleBg 18s ease-in-out infinite !important;
}

@keyframes simpleBg {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

[data-testid="stAppViewContainer"]::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(37, 99, 235, 0.045) 1px, transparent 1px),
        linear-gradient(90deg, rgba(37, 99, 235, 0.045) 1px, transparent 1px);
    background-size: 44px 44px;
    mask-image: linear-gradient(to bottom, black, transparent 78%);
}

div[style*="position:fixed"][style*="top:10px"] {
    display: none !important;
}

.main .block-container {
    max-width: 1120px !important;
    padding: 2.3rem 1.3rem 4rem !important;
}

.top-nav {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.85rem 1rem;
    margin-bottom: 1.2rem;
    border: 1px solid var(--panel-line);
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.75);
    backdrop-filter: blur(16px);
    box-shadow: 0 16px 38px rgba(22, 32, 51, 0.08);
    animation: slideDown 0.55s ease both;
}

.top-nav b {
    color: var(--text-main);
    font-size: 1.02rem;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.45rem 0.7rem;
    border-radius: 8px;
    color: var(--brand-green);
    background: rgba(5, 150, 105, 0.1);
    font-weight: 700;
    font-size: 0.88rem;
}

.status-pill::before {
    content: "";
    width: 0.5rem;
    height: 0.5rem;
    border-radius: 99px;
    background: var(--brand-green);
    box-shadow: 0 0 0 6px rgba(5, 150, 105, 0.12);
    animation: dotPulse 2s ease-in-out infinite;
}

.main-header {
    color: var(--text-main) !important;
    background: none !important;
    -webkit-text-fill-color: currentColor !important;
    text-shadow: none !important;
    font-size: clamp(2.1rem, 5vw, 4.2rem) !important;
    line-height: 1.03 !important;
    margin: 1.1rem auto 0.6rem !important;
    letter-spacing: 0 !important;
    overflow: visible !important;
}

.main-header::before { display: none !important; }

.workflow-subtitle {
    max-width: 760px;
    margin: 0 auto 1.5rem;
    color: var(--text-soft);
    text-align: center;
    font-size: 1.08rem;
    line-height: 1.65;
    animation: fadeUp 0.65s ease both;
}

.section-container {
    max-width: 100% !important;
    padding: 1.25rem !important;
    border-radius: 8px !important;
    border: 1px solid var(--panel-line) !important;
    background: var(--panel-bg) !important;
    box-shadow: 0 20px 52px rgba(22, 32, 51, 0.09) !important;
    backdrop-filter: blur(18px) !important;
    animation: fadeUp 0.7s ease both !important;
}

.section-container::before {
    height: 3px !important;
    background: linear-gradient(90deg, var(--brand-blue), var(--brand-green), var(--brand-pink)) !important;
    animation: stripeFlow 5s ease infinite !important;
}

.section-container:hover,
.metric-card:hover,
.success-box:hover,
.warning-box:hover,
.error-box:hover,
.info-box:hover {
    transform: translateY(-2px) !important;
}

.section-title {
    margin-bottom: 0.9rem;
    color: var(--text-main);
    font-size: 1.35rem;
    font-weight: 800;
}

.stMarkdown, .stMarkdown p, .stCaptionContainer, label,
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p,
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] span,
[data-testid="stRadio"] label,
[data-testid="stRadio"] p,
[data-testid="stExpander"] p,
[data-testid="stExpander"] summary,
.stTextInput input,
.stTextArea textarea {
    color: var(--text-main) !important;
    -webkit-text-fill-color: currentColor !important;
}

.stCaptionContainer, [data-testid="stFileUploader"] small {
    color: var(--text-soft) !important;
}

[data-testid="stFileUploader"] section,
.stTextInput input,
.stTextArea textarea {
    border-radius: 8px !important;
    border-color: var(--panel-line) !important;
    background: rgba(255, 255, 255, 0.9) !important;
}

[data-testid="stFileUploader"] button {
    color: var(--text-main) !important;
}

.step-row {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.75rem 0 1rem;
}

.step-card {
    padding: 0.95rem;
    min-height: 96px;
    border: 1px solid var(--panel-line);
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.68);
    animation: fadeUp 0.65s ease both;
}

.step-card:nth-child(2) { animation-delay: 0.08s; }
.step-card:nth-child(3) { animation-delay: 0.16s; }

.step-number {
    color: var(--brand-blue);
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.step-card b {
    display: block;
    margin: 0.28rem 0;
}

.step-card span {
    color: var(--text-soft);
    font-size: 0.9rem;
    line-height: 1.42;
}

.auth-action {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 3.1rem;
    padding: 0 1.2rem;
    border-radius: 8px;
    color: #fff !important;
    text-decoration: none !important;
    font-weight: 800;
    background: linear-gradient(90deg, var(--brand-blue), var(--brand-green));
    box-shadow: 0 16px 34px rgba(37, 99, 235, 0.2);
    transition: transform 0.22s ease, box-shadow 0.22s ease;
    animation: softPulse 2.8s ease-in-out infinite;
}

.auth-action:hover {
    transform: translateY(-2px);
    box-shadow: 0 22px 42px rgba(37, 99, 235, 0.25);
}

.audit-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.8rem 0 1rem;
}

.audit-stat, .audit-issue-card {
    border: 1px solid var(--panel-line);
    border-radius: 8px;
    background: rgba(255, 255, 255, 0.82);
    box-shadow: 0 12px 28px rgba(22, 32, 51, 0.08);
}

.audit-stat {
    padding: 1rem;
}

.audit-label {
    color: var(--text-soft);
    font-size: 0.76rem;
    font-weight: 800;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}

.audit-value {
    margin-top: 0.25rem;
    color: var(--text-main);
    font-size: 1.75rem;
    font-weight: 800;
}

.audit-list {
    display: grid;
    gap: 0.75rem;
    margin: 0.8rem 0 1rem;
}

.audit-issue-card {
    overflow: hidden;
    animation: fadeUp 0.45s ease both;
}

.audit-issue-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.85rem 0.95rem;
    background: rgba(239, 68, 68, 0.08);
    border-bottom: 1px solid rgba(239, 68, 68, 0.16);
}

.audit-name {
    min-width: 0;
    color: var(--text-main);
    font-weight: 800;
    overflow-wrap: anywhere;
}

.audit-folder {
    flex: 0 0 auto;
    padding: 0.25rem 0.5rem;
    border-radius: 8px;
    color: #b42318;
    background: rgba(239, 68, 68, 0.12);
    font-size: 0.78rem;
    font-weight: 800;
}

.audit-issue-body {
    padding: 0.9rem 0.95rem;
    color: var(--text-soft);
    line-height: 1.5;
}

.audit-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.65rem;
}

.audit-chip {
    padding: 0.25rem 0.5rem;
    border-radius: 8px;
    color: var(--text-main);
    background: rgba(37, 99, 235, 0.08);
    font-size: 0.78rem;
    font-weight: 700;
}

.success-box, .warning-box, .error-box, .info-box, .metric-card {
    border-radius: 8px !important;
    box-shadow: 0 12px 28px rgba(22, 32, 51, 0.08) !important;
}

.stButton > button,
.stDownloadButton > button {
    border-radius: 8px !important;
    text-transform: none !important;
    letter-spacing: 0 !important;
    animation: none !important;
}

.section-divider {
    height: 1px !important;
    opacity: 0.5;
}

@keyframes slideDown {
    from { opacity: 0; transform: translateY(-12px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(16px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes dotPulse {
    0%, 100% { transform: scale(1); opacity: 0.8; }
    50% { transform: scale(1.35); opacity: 1; }
}

@keyframes softPulse {
    0%, 100% { filter: saturate(1); }
    50% { filter: saturate(1.25) brightness(1.06); }
}

@keyframes stripeFlow {
    0%, 100% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
}

@media (max-width: 760px) {
    .step-row { grid-template-columns: 1fr; }
    .audit-grid { grid-template-columns: 1fr; }
    .audit-issue-top { align-items: flex-start; flex-direction: column; }
    .top-nav { align-items: flex-start; flex-direction: column; }
}
</style>
""",
        unsafe_allow_html=True,
    )


# === MAIN APP ===
def main_app():
    apply_simple_workflow_ui()
    connected_email = st.session_state.get("drive_email")
    st.markdown(
        f"""
        <div class="top-nav">
            <b>Recon Suite</b>
            <span class="status-pill">{connected_email if connected_email else "Ready"}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<h1 class="main-header">Google Drive Summary Checker</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div class="workflow-subtitle">
        Connect Google Drive first, then import your reference CSV and run the report from the same page.
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("""
        <div class="section-title">
        Connect data source
        </div>
        """, unsafe_allow_html=True)

        st.markdown(
            """
            <div class="step-row">
                <div class="step-card">
                    <div class="step-number">Step 1</div>
                    <b>Connect Drive</b>
                    <span>Paste the folder link and sign in with Google Drive.</span>
                </div>
                <div class="step-card">
                    <div class="step-number">Step 2</div>
                    <b>Import reference</b>
                    <span>Upload the running-users CSV after authentication.</span>
                </div>
                <div class="step-card">
                    <div class="step-number">Step 3</div>
                    <b>Run report</b>
                    <span>Review matches and download the Excel result.</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.query_params.get("code"):
            st.session_state.data_source = "Google Drive"
        source = st.radio("Source", options=["Google Drive", "Local Upload"], index=0, horizontal=True, key="data_source")

        folder_link = ""
        uploaded_excels = None
        if source == "Google Drive":
            folder_link = st.text_input("Google Drive Folder Link", placeholder="https://drive.google.com/drive/folders/ABC123...", key="folder_link")
            if folder_link:
                st.session_state.saved_folder_link = folder_link
            elif st.session_state.get("saved_folder_link"):
                folder_link = st.session_state.saved_folder_link
                st.markdown('<div class="success-box">Using saved Google Drive folder link.</div>', unsafe_allow_html=True)

            if not folder_link:
                st.markdown('<div class="warning-box">Please enter the Drive folder link.</div>', unsafe_allow_html=True)
                st.stop()
            fid = extract_folder_id(folder_link)
            st.markdown(f'<div class="success-box">Folder ID extracted: {fid}</div>', unsafe_allow_html=True)

            auth_url = get_drive_auth_url()
            query_code = st.query_params.get("code")
            if query_code and not st.session_state.get("drive_client"):
                with st.spinner("Completing Google Drive authentication..."):
                    try:
                        drive_client = authenticate_drive(query_code)
                        st.session_state.drive_client = drive_client
                        st.session_state.auto_run_drive_validation = True
                        st.query_params.clear()
                        st.markdown('<div class="success-box">Authentication successful!</div>', unsafe_allow_html=True)
                    except Exception as e:
                        st.markdown(f'<div class="error-box">Authentication failed: {e}</div>', unsafe_allow_html=True)

            if st.session_state.get("drive_client"):
                email = st.session_state.get("drive_email", "Google Drive")
                st.markdown(f'<div class="success-box">Connected to {email}. You can import the reference CSV now.</div>', unsafe_allow_html=True)
                render_drive_name_audit(st.session_state.drive_client, fid)
            else:
                safe_auth_url = auth_url.replace("&", "&amp;")
                st.markdown(
                    f"""
                    <div class="info-box">
                        Sign in once. Google will return to this same checker page, and the validation will start automatically.
                    </div>
                    <div style="text-align:center;margin:1rem 0 0.8rem;">
                        <a class="auth-action" target="_self" href="{safe_auth_url}">Sign in with Google Drive</a>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander("Trouble returning to this page?"):
                    st.caption("Use this only if your browser blocks the automatic return.")
                    st.text_area("Google auth link", value=auth_url, height=90, key="google_auth_url_display")
                    auth_input = st.text_area(
                        "Paste returned URL or code",
                        key="google_auth_code",
                        height=80,
                    )
                    if st.button("Connect manually", type="primary", disabled=not auth_input.strip()):
                        try:
                            drive_client = authenticate_drive(auth_input)
                            st.session_state.drive_client = drive_client
                            st.session_state.auto_run_drive_validation = True
                            st.markdown('<div class="success-box">Authentication successful!</div>', unsafe_allow_html=True)
                            st.rerun()
                        except Exception as e:
                            st.session_state.drive_client = None
                            st.markdown(f'<div class="error-box">Authentication failed: {e}</div>', unsafe_allow_html=True)
                st.stop()
        else:
            uploaded_excels = st.file_uploader("Upload Excel files (multiple allowed)", type=["xlsx", "xls"], accept_multiple_files=True, key="local_excels")
            if not uploaded_excels:
                st.markdown('<div class="warning-box">Please upload one or more Excel files from your system.</div>', unsafe_allow_html=True)
                st.stop()

        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("""
        <div class="section-title">
        Import reference CSV
        </div>
        """, unsafe_allow_html=True)

        uploaded_csv = st.file_uploader("Upload Reference CSV (e.g., running-users)", type="csv", key="csv_upload")
        if uploaded_csv is not None:
            with st.spinner("Processing CSV..."):
                df = pd.read_csv(uploaded_csv)
                if df.empty:
                    st.error("CSV is empty.")
                    st.stop()
                df_columns = [col.lower() for col in df.columns]
                required = ["algo", "server", "userid"]
                if not all(col in df_columns for col in required):
                    st.error(f"CSV must contain: {', '.join(required)}")
                    st.stop()

                ref_lookup = {}
                for algo, algo_grp in df.groupby(df.columns[df_columns.index("algo")]):
                    srv_dict = {}
                    for srv, grp in algo_grp.groupby(df.columns[df_columns.index("server")]):
                        # Clean and normalize user IDs from CSV reference
                        user_list = [clean_user_id(uid) for uid in grp[df.columns[df_columns.index("userid")]].dropna()]
                        srv_dict[str(srv)] = user_list
                    ref_lookup[str(algo)] = srv_dict
            st.session_state.ref_df = df
            st.session_state.ref_lookup = ref_lookup
            st.markdown('<div class="success-box">CSV uploaded successfully!</div>', unsafe_allow_html=True)
        elif st.session_state.get("ref_lookup") is not None and st.session_state.get("ref_df") is not None:
            df = st.session_state.ref_df
            ref_lookup = st.session_state.ref_lookup
            st.markdown('<div class="success-box">Using saved running-users CSV data.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="warning-box">Please upload the reference CSV to continue.</div>', unsafe_allow_html=True)
            st.stop()

        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<hr class='section-divider'>", unsafe_allow_html=True)

    with st.container():
        st.markdown('<div class="section-container">', unsafe_allow_html=True)
        st.markdown("""
        <div class="section-title">
        Data overview
        </div>
        """, unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.35rem;"><b>Total Algos</b></span><br>{len(ref_lookup)}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card"><span style="font-size:1.35rem;"><b>Total Servers</b></span><br>{sum(len(s) for s in ref_lookup.values())}</div>', unsafe_allow_html=True)
        with col3:
            total_users = sum(len(u) for s in ref_lookup.values() for u in s.values())
            st.markdown(f'<div class="metric-card"><span style="font-size:1.35rem;"><b>Total Users</b></span><br>{total_users}</div>', unsafe_allow_html=True)

        with st.expander("Preview Reference Data"):
            st.dataframe(df.head(10), width="stretch")

        should_run_validation = st.button("Run Validation", type="primary", width="stretch")
        if source == "Google Drive" and st.session_state.pop("auto_run_drive_validation", False):
            should_run_validation = st.session_state.get("ref_lookup") is not None

        if should_run_validation:
            with st.container():
                st.markdown('<div class="section-container">', unsafe_allow_html=True)
                if source == "Google Drive":
                    check_summary_users(st.session_state.drive_client, fid, ref_lookup, st)
                else:
                    check_summary_local(uploaded_excels, ref_lookup, st)
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
        Developed by <b>Sahil</b> | Designed by <b>Saksham</b> | Built with â¤ï¸ using Streamlit<br>
        <span style="font-size:0.9rem;color:var(--footer-text);">2025 &copy; All Rights Reserved</span>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    if 'drive_client' not in st.session_state:
        st.session_state.drive_client = None
    main_app()

