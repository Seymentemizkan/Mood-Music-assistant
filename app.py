import os
import base64
import requests
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
import json
import random
import importlib.util
from database import MoodMusicDatabase
import reccobeats

HAS_SEARCHBOX = importlib.util.find_spec("streamlit_searchbox") is not None

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SPOTIFY_CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
SPOTIFY_CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")

client = OpenAI(api_key=OPENAI_API_KEY)

# Page config
st.set_page_config(
    page_title="Ruh Haline Göre Müzik",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS — Spotify-inspired dark design system
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    :root {
        --bg-base: #121212;
        --bg-elevated: #181818;
        --bg-elevated-hover: #1f1f1f;
        --bg-tinted: #282828;
        --bg-sidebar: #000000;
        --text-primary: #ffffff;
        --text-secondary: #b3b3b3;
        --text-muted: #6a6a6a;
        --accent: #1DB954;
        --accent-hover: #1ED760;
        --accent-dim: rgba(29, 185, 84, 0.15);
        --border: #2a2a2a;
        --border-strong: #404040;
        --danger: #e22134;
        --warning: #f6b73c;
        --shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.5);
        --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.5);
    }

    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background-color: var(--bg-base) !important;
        color: var(--text-primary);
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        -webkit-font-smoothing: antialiased;
    }

    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { background: transparent; }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 4rem;
        max-width: 1200px;
    }

    h1, h2, h3, h4, h5 {
        color: var(--text-primary) !important;
        letter-spacing: -0.02em;
        font-weight: 700;
    }

    p, span, label, div, .stMarkdown {
        color: var(--text-secondary);
    }

    .stMarkdown strong { color: var(--text-primary); }

    /* ── Sidebar ────────────────────────────────────────── */
    [data-testid="stSidebar"] {
        background-color: var(--bg-sidebar) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * {
        color: var(--text-secondary);
    }
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: var(--text-primary) !important;
    }
    [data-testid="stSidebar"] hr {
        border-color: var(--border);
        background: var(--border);
        height: 1px;
    }

    /* ── Buttons ────────────────────────────────────────── */
    .stButton > button {
        background: var(--accent) !important;
        color: #000 !important;
        border: none !important;
        border-radius: 500px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 700 !important;
        font-size: 0.95rem !important;
        letter-spacing: 0.02em;
        transition: transform 0.15s ease, background 0.15s ease;
        box-shadow: none !important;
        text-transform: none;
    }
    .stButton > button *,
    .stButton > button p,
    .stButton > button span,
    .stButton > button div {
        color: #000 !important;
        font-weight: 700 !important;
    }
    .stButton > button:hover {
        background: var(--accent-hover) !important;
        transform: scale(1.04);
    }
    .stButton > button:hover *,
    .stButton > button:hover p,
    .stButton > button:hover span {
        color: #000 !important;
    }
    .stButton > button:active { transform: scale(0.98); }
    .stButton > button:focus, .stButton > button:focus-visible {
        outline: none !important;
        box-shadow: 0 0 0 2px var(--text-primary) !important;
    }

    /* Secondary buttons: outlined, white text on dark bg */
    .stButton > button[kind="secondary"] {
        background: transparent !important;
        color: #ffffff !important;
        border: 1px solid var(--border-strong) !important;
    }
    .stButton > button[kind="secondary"] *,
    .stButton > button[kind="secondary"] p,
    .stButton > button[kind="secondary"] span {
        color: #ffffff !important;
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: #ffffff !important;
        background: rgba(255, 255, 255, 0.06) !important;
    }
    .stButton > button[kind="secondary"]:hover *,
    .stButton > button[kind="secondary"]:hover p {
        color: #ffffff !important;
    }

    /* ── Text inputs / textarea ─────────────────────────── */
    .stTextArea textarea, .stTextInput input {
        background-color: var(--bg-tinted) !important;
        color: var(--text-primary) !important;
        border: 1px solid transparent !important;
        border-radius: 8px !important;
        font-family: inherit;
        font-size: 0.95rem;
        padding: 1rem !important;
    }
    .stTextArea textarea:focus, .stTextInput input:focus {
        border-color: var(--text-primary) !important;
        box-shadow: none !important;
    }
    .stTextArea textarea::placeholder, .stTextInput input::placeholder {
        color: var(--text-muted) !important;
    }

    /* ── Metric cards ───────────────────────────────────── */
    [data-testid="stMetric"] {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem;
        transition: background 0.2s ease;
    }
    [data-testid="stMetric"]:hover { background: var(--bg-elevated-hover); }
    [data-testid="stMetricValue"] {
        font-size: 1.5rem !important;
        font-weight: 700;
        color: var(--text-primary) !important;
        font-feature-settings: 'tnum';
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.78rem !important;
        font-weight: 500;
        color: var(--text-secondary) !important;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    [data-testid="stMetricDelta"] { font-size: 0.85rem; }

    /* ── Expanders ──────────────────────────────────────── */
    [data-testid="stExpander"] {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 8px;
        margin: 0.5rem 0;
    }
    [data-testid="stExpander"] summary {
        background: transparent !important;
        color: var(--text-primary) !important;
        font-weight: 600;
        padding: 1rem 1.25rem;
    }
    [data-testid="stExpander"] summary:hover { background: var(--bg-elevated-hover) !important; }
    [data-testid="stExpander"] details[open] summary { border-bottom: 1px solid var(--border); }

    /* ── Link buttons (Spotify CTA) ─────────────────────── */
    .stLinkButton > a,
    a[data-testid="stBaseLinkButton-secondary"],
    a[data-testid="stLinkButton"] {
        background: var(--accent) !important;
        color: #000 !important;
        border-radius: 500px !important;
        padding: 0.55rem 1.4rem !important;
        font-weight: 700 !important;
        text-decoration: none !important;
        transition: transform 0.15s ease, background 0.15s ease !important;
        box-shadow: none !important;
        border: none !important;
        font-size: 0.85rem !important;
        letter-spacing: 0.02em;
    }
    .stLinkButton > a *,
    .stLinkButton > a p,
    .stLinkButton > a span,
    .stLinkButton > a div,
    a[data-testid="stBaseLinkButton-secondary"] *,
    a[data-testid="stBaseLinkButton-secondary"] p,
    a[data-testid="stBaseLinkButton-secondary"] span {
        color: #000 !important;
        font-weight: 700 !important;
    }
    .stLinkButton > a:hover,
    a[data-testid="stBaseLinkButton-secondary"]:hover {
        background: var(--accent-hover) !important;
        transform: scale(1.04);
        color: #000 !important;
    }
    .stLinkButton > a:hover *,
    .stLinkButton > a:hover p,
    .stLinkButton > a:hover span {
        color: #000 !important;
    }

    /* ── Alerts ─────────────────────────────────────────── */
    .stAlert {
        background: var(--bg-elevated) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
        color: var(--text-primary) !important;
        box-shadow: none !important;
    }
    .stAlert > div { color: var(--text-primary) !important; }

    /* ── Progress bar ───────────────────────────────────── */
    .stProgress > div > div > div > div {
        background: var(--accent) !important;
        background-image: none !important;
    }
    .stProgress > div > div > div { background: var(--bg-tinted) !important; }

    /* ── Slider ─────────────────────────────────────────── */
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div > div {
        background: var(--accent) !important;
    }
    [data-testid="stSlider"] [role="slider"] {
        background: var(--text-primary) !important;
        border: none !important;
    }

    /* ── Dividers ───────────────────────────────────────── */
    hr {
        margin: 1.5rem 0 !important;
        border: none !important;
        height: 1px !important;
        background: var(--border) !important;
    }

    /* ── Images ─────────────────────────────────────────── */
    img {
        border-radius: 4px;
        box-shadow: var(--shadow-sm);
    }

    /* ── App-level components ───────────────────────────── */
    .app-header {
        display: flex;
        align-items: center;
        gap: 1.25rem;
        padding: 2.5rem 0 2rem 0;
        border-bottom: 1px solid var(--border);
        margin-bottom: 2rem;
    }
    .app-header-icon {
        width: 64px; height: 64px;
        background: var(--accent);
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        flex-shrink: 0;
    }
    .app-header-title {
        font-size: 2.5rem;
        font-weight: 800;
        color: var(--text-primary);
        margin: 0;
        letter-spacing: -0.04em;
        line-height: 1.1;
    }
    .app-header-subtitle {
        color: var(--text-secondary);
        font-size: 0.95rem;
        margin: 0.4rem 0 0 0;
        font-weight: 400;
    }

    .section-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: var(--text-primary);
        margin: 2rem 0 1rem 0;
        letter-spacing: -0.02em;
    }
    .section-subtitle {
        font-size: 0.85rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }

    /* Chip / badge */
    .chip {
        display: inline-block;
        background: var(--bg-tinted);
        color: var(--text-primary);
        padding: 0.35rem 0.85rem;
        border-radius: 500px;
        font-size: 0.8rem;
        font-weight: 500;
        margin: 0.2rem 0.3rem 0.2rem 0;
        border: 1px solid transparent;
        transition: all 0.15s ease;
    }
    .chip:hover { background: var(--bg-elevated-hover); border-color: var(--border-strong); }
    .chip-accent {
        background: var(--accent-dim);
        color: var(--accent-hover);
        border-color: rgba(29, 185, 84, 0.3);
    }

    /* Sidebar info card */
    .side-card {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0;
    }
    .side-card-label {
        color: var(--text-secondary);
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
        margin: 0;
    }
    .side-card-value {
        color: var(--text-primary);
        font-size: 1.75rem;
        font-weight: 800;
        margin: 0.25rem 0 0 0;
        font-feature-settings: 'tnum';
    }
    .side-step {
        display: flex; align-items: center; gap: 0.6rem;
        color: var(--text-secondary);
        font-size: 0.88rem;
        margin: 0.45rem 0;
    }
    .side-step-num {
        background: var(--bg-tinted);
        color: var(--accent);
        width: 22px; height: 22px;
        border-radius: 50%;
        display: inline-flex; align-items: center; justify-content: center;
        font-weight: 700; font-size: 0.75rem;
        flex-shrink: 0;
    }

    /* AI evaluation panel */
    .ai-card {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .ai-card-header {
        display: flex; align-items: center; justify-content: space-between;
        margin-bottom: 1rem;
    }
    .ai-card-title {
        display: flex; align-items: center; gap: 0.6rem;
        color: var(--text-primary);
        font-weight: 700;
        font-size: 1.05rem;
    }
    .ai-card-score {
        display: inline-flex; align-items: baseline; gap: 0.25rem;
        padding: 0.4rem 0.9rem;
        background: var(--bg-tinted);
        border-radius: 500px;
        font-feature-settings: 'tnum';
    }
    .ai-card-score-value { font-size: 1.4rem; font-weight: 800; }
    .ai-card-score-max { color: var(--text-muted); font-size: 0.85rem; font-weight: 500; }
    .ai-card-body {
        color: var(--text-secondary);
        line-height: 1.6;
        font-size: 0.95rem;
    }
    .ai-card-divider {
        height: 1px; background: var(--border);
        margin: 1rem 0;
    }
    .ai-best-match {
        display: flex; align-items: center; gap: 0.5rem;
        padding: 0.5rem 0;
        color: var(--text-primary);
        font-size: 0.92rem;
    }
    .ai-best-match::before {
        content: '♪';
        color: var(--accent);
        font-size: 1.1rem;
    }

    /* Song card */
    .song-card {
        display: flex; align-items: center; gap: 1rem;
        background: transparent;
        border-radius: 6px;
        padding: 0.75rem;
        transition: background 0.2s ease;
        border: none;
        margin: 0;
    }
    .song-card:hover { background: var(--bg-elevated-hover); }
    .song-rank {
        width: 28px;
        color: var(--text-muted);
        font-weight: 600;
        font-size: 0.95rem;
        font-feature-settings: 'tnum';
        text-align: center;
        flex-shrink: 0;
    }
    .song-card:hover .song-rank { color: var(--accent); }
    .song-art {
        width: 56px; height: 56px;
        border-radius: 4px;
        background: var(--bg-tinted);
        flex-shrink: 0;
        object-fit: cover;
    }
    .song-meta { flex: 1; min-width: 0; }
    .song-title {
        color: var(--text-primary);
        font-weight: 600;
        font-size: 0.98rem;
        margin: 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .song-artist {
        color: var(--text-secondary);
        font-size: 0.85rem;
        margin: 0.2rem 0 0 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    .song-extras {
        display: flex; align-items: center; gap: 1rem;
        color: var(--text-muted);
        font-size: 0.82rem;
        font-feature-settings: 'tnum';
        flex-shrink: 0;
    }

    /* Audio feature bar */
    .af-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 0.75rem 1.5rem;
        padding: 0.5rem 0;
    }
    .af-row {
        display: flex; flex-direction: column; gap: 0.3rem;
    }
    .af-row-head {
        display: flex; justify-content: space-between; align-items: baseline;
        font-size: 0.8rem;
    }
    .af-row-label { color: var(--text-secondary); font-weight: 500; }
    .af-row-value { color: var(--text-primary); font-weight: 700; font-feature-settings: 'tnum'; }
    .af-bar {
        position: relative;
        height: 4px;
        background: var(--bg-tinted);
        border-radius: 2px;
        overflow: hidden;
    }
    .af-bar-fill {
        position: absolute; top: 0; left: 0; bottom: 0;
        background: var(--accent);
        border-radius: 2px;
    }
    .af-bar-target {
        position: absolute; top: -2px; bottom: -2px; width: 2px;
        background: var(--text-primary);
        opacity: 0.65;
    }

    /* Empty state */
    .empty-state {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 3rem 2rem;
        text-align: center;
    }
    .empty-state-icon {
        font-size: 2.5rem;
        margin-bottom: 0.75rem;
        opacity: 0.6;
    }
    .empty-state-title {
        color: var(--text-primary);
        font-size: 1.15rem;
        font-weight: 700;
        margin: 0 0 0.5rem 0;
    }
    .empty-state-body {
        color: var(--text-secondary);
        font-size: 0.95rem;
        margin: 0;
    }

    /* History stat tile */
    .stat-tile {
        background: var(--bg-elevated);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1.25rem;
        transition: background 0.2s ease;
    }
    .stat-tile:hover { background: var(--bg-elevated-hover); }
    .stat-tile-label {
        color: var(--text-secondary);
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
        margin: 0;
    }
    .stat-tile-value {
        color: var(--text-primary);
        font-size: 2rem;
        font-weight: 800;
        margin: 0.4rem 0 0 0;
        font-feature-settings: 'tnum';
    }
    .stat-tile-icon {
        color: var(--accent);
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
    }

    /* Source song hero */
    .source-hero {
        display: flex; gap: 1.5rem; align-items: center;
        background: linear-gradient(180deg, var(--bg-elevated-hover) 0%, var(--bg-elevated) 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .source-hero img { width: 140px; height: 140px; border-radius: 6px; box-shadow: var(--shadow-md); }
    .source-hero-eyebrow {
        color: var(--text-secondary);
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-weight: 600;
        margin: 0;
    }
    .source-hero-title {
        color: var(--text-primary);
        font-size: 2rem;
        font-weight: 800;
        margin: 0.25rem 0;
        letter-spacing: -0.02em;
    }
    .source-hero-artist {
        color: var(--text-secondary);
        font-size: 0.95rem;
        margin: 0;
    }

    /* Hide Streamlit branding */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# Initialize database
@st.cache_resource
def get_database():
    return MoodMusicDatabase()

db = get_database()

# Initialize session state for history
if 'history' not in st.session_state:
    # Load mood search history from database
    st.session_state.history = db.get_all_searches()

if 'song_discovery_history' not in st.session_state:
    # Load song discovery history from database
    st.session_state.song_discovery_history = db.get_all_song_discoveries()

if 'combined_history' not in st.session_state:
    # Load combined history
    st.session_state.combined_history = db.get_all_history_combined()

if 'db_initialized' not in st.session_state:
    st.session_state.db_initialized = True

# Header — Spotify-style
st.markdown("""
<div class="app-header">
    <div class="app-header-icon">
        <svg viewBox="0 0 24 24" width="36" height="36" xmlns="http://www.w3.org/2000/svg">
            <path fill="#000" d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/>
        </svg>
    </div>
    <div>
        <h1 class="app-header-title">Mood Music</h1>
        <p class="app-header-subtitle">Duygularını anlat — AI senin için doğru şarkıları bulsun</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<p class="side-card-label" style="margin-top:1rem;">Ayarlar</p>', unsafe_allow_html=True)

    num_songs = st.slider(
        "Şarkı sayısı",
        min_value=5,
        max_value=20,
        value=10,
        step=1,
        help="Önerilecek şarkı sayısını belirleyin"
    )

    total_searches = len(st.session_state.history)
    if total_searches > 0:
        st.markdown(f"""
        <div class="side-card">
            <p class="side-card-label">Toplam Arama</p>
            <p class="side-card-value">{total_searches}</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="side-card">
        <p class="side-card-label" style="margin-bottom:0.6rem;">Nasıl Çalışır</p>
        <div class="side-step"><span class="side-step-num">1</span><span>Ruh halinizi yazın</span></div>
        <div class="side-step"><span class="side-step-num">2</span><span>AI analiz yapar</span></div>
        <div class="side-step"><span class="side-step-num">3</span><span>ReccoBeats şarkı bulur</span></div>
        <div class="side-step"><span class="side-step-num">4</span><span>AI önerileri değerlendirir</span></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="side-card" style="border-left: 3px solid var(--accent);">
        <p class="side-card-label" style="color: var(--accent);">İpucu</p>
        <p style="color: var(--text-secondary); font-size: 0.88rem; margin: 0.4rem 0 0 0; line-height: 1.5;">
            Duygularını detaylı anlat — daha iyi sonuçlar alırsın.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <p style="color: var(--text-muted); font-size: 0.75rem; margin-top: 2rem; letter-spacing: 0.05em;">
        Powered by OpenAI · ReccoBeats · Spotify
    </p>
    """, unsafe_allow_html=True)

# Function definitions
def get_spotify_token():
    if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
        raise RuntimeError("Spotify env vars missing: SPOTIFY_CLIENT_ID / SPOTIFY_CLIENT_SECRET")
    auth_str = f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}"
    b64_auth = base64.b64encode(auth_str.encode()).decode()
    headers = {"Authorization": f"Basic {b64_auth}"}
    data = {"grant_type": "client_credentials"}
    r = requests.post("https://accounts.spotify.com/api/token", headers=headers, data=data)
    if not r.ok:
        raise RuntimeError(f"Spotify token error {r.status_code}: {r.text}")

    payload = r.json()
    token = payload.get("access_token")
    if not token:
        raise RuntimeError(f"Spotify token missing in response: {payload}")

    return token

def mood_to_features(mood):
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        response_format={"type": "json_object"},
        temperature=0.5,
        messages=[
            {
                "role": "system",
                "content": (
                    "Return only a valid JSON object with these fields:\n"
                    "- energy, valence, danceability (0-1): energy level, happiness, danceability\n"
                    "- acousticness (0-1): acoustic vs electronic (0=electronic, 1=acoustic)\n"
                    "- instrumentalness (0-1): vocal content (0=lots of vocals, 1=no vocals/instrumental)\n"
                    "- speechiness (0-1): spoken words (0=music, 0.33-0.66=rap, >0.66=podcast/speech)\n"
                    "- loudness (-60 to 0): volume in dB (typical: -60=very quiet, -5=loud)\n"
                    "- mode (0 or 1): minor=0, major=1 (sad=minor, happy=major)\n"
                    "- tempo (60-180): beats per minute\n"
                    "- primary_genre: single most fitting genre string (e.g. 'pop', 'hip-hop', 'rock', 'turkish pop', 'jazz')\n"
                    "- genres: array of 2-3 music genre strings (electronic, rock, pop, jazz, hip-hop, indie, classical, etc.)\n"
                    "- language: language of preferred lyrics (e.g. 'Turkish', 'English', 'Spanish')\n"
                    "- lyrics_theme: short theme/topic for lyrics (e.g. 'heartbreak', 'summer vibes', 'motivation')\n"
                    "- lyrics_keywords: array of 2-3 keywords related to lyrics theme\n"
                    "- keywords: array of 3-5 mood/style descriptive words for search\n"
                    "- similar_artists: array of 2-4 real artist names whose style best fits this mood (e.g. ['Doja Cat', 'SZA'] for R&B, ['Sezen Aksu', 'Tarkan'] for Turkish pop)\n"
                    "- artist_style: a brief artist style description"
                ),
            },
            {"role": "user", "content": f'Ruh hali: "{mood}"'},
        ],
    )

    return response.choices[0].message.content

def parse_features(raw_json):
    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError:
        start = raw_json.find("{")
        end = raw_json.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise
        data = json.loads(raw_json[start : end + 1])

    required = {"energy", "valence", "danceability", "tempo"}
    if not required.issubset(data):
        raise ValueError("Missing required fields in LLM response.")

    features = {
        "energy": float(data["energy"]),
        "valence": float(data["valence"]),
        "danceability": float(data["danceability"]),
        "acousticness": float(data.get("acousticness", 0.5)),
        "instrumentalness": float(data.get("instrumentalness", 0.0)),
        "speechiness": float(data.get("speechiness", 0.0)),
        "loudness": float(data.get("loudness", -10.0)),
        "mode": int(data.get("mode", 1)),
        "tempo": float(data["tempo"]),
        "primary_genre": data.get("primary_genre", ""),
        "genres": data.get("genres", [""]),
        "language": data.get("language", "English"),
        "lyrics_theme": data.get("lyrics_theme", ""),
        "lyrics_keywords": data.get("lyrics_keywords", []),
        "keywords": data.get("keywords", []),
        "similar_artists": data.get("similar_artists", []),
        "artist_style": data.get("artist_style", ""),
    }

    # Clamp values to valid ranges
    features["energy"] = max(0.0, min(1.0, features["energy"]))
    features["valence"] = max(0.0, min(1.0, features["valence"]))
    features["danceability"] = max(0.0, min(1.0, features["danceability"]))
    features["acousticness"] = max(0.0, min(1.0, features["acousticness"]))
    features["instrumentalness"] = max(0.0, min(1.0, features["instrumentalness"]))
    features["speechiness"] = max(0.0, min(1.0, features["speechiness"]))
    features["loudness"] = max(-60.0, min(0.0, features["loudness"]))
    features["mode"] = 1 if features["mode"] > 0 else 0
    features["tempo"] = max(60.0, min(180.0, features["tempo"]))

    return features

def get_recommendations_via_search(token, features, limit=10):
    """Search for tracks matching mood features with emphasis on genre and language"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # Calculate candidate pool size
    candidate_pool_size = max(50, limit * 5)
    
    # Build search queries with PRIORITY on genre and language
    queries = []
    
    primary_genre = features.get("primary_genre", "")
    language = features.get("language", "")
    genres = features.get("genres", [])
    
    # Determine mood descriptors based on audio features
    mood_descriptors = []
    
    # Energy + Valence combined
    if features["energy"] > 0.6 and features["valence"] > 0.6:
        mood_descriptors.append("upbeat")
        mood_descriptors.append("energetic")
    elif features["energy"] > 0.6 and features["valence"] < 0.4:
        mood_descriptors.append("powerful")
        mood_descriptors.append("intense")
    elif features["energy"] < 0.4 and features["valence"] > 0.6:
        mood_descriptors.append("chill")
        mood_descriptors.append("peaceful")
    elif features["energy"] < 0.4 and features["valence"] < 0.4:
        mood_descriptors.append("emotional")
        mood_descriptors.append("sad")
    
    # Acousticness
    if features.get("acousticness", 0.5) > 0.7:
        mood_descriptors.append("acoustic")
    elif features.get("acousticness", 0.5) < 0.3:
        mood_descriptors.append("electronic")
    
    # Mode
    if features.get("mode", 1) == 0:
        mood_descriptors.append("melancholic")
    
    similar_artists = features.get("similar_artists", [])
    lyrics_theme = features.get("lyrics_theme", "")
    lyrics_keywords = features.get("lyrics_keywords", [])
    is_turkish = language.lower() in ["turkish", "türkçe", "turkce"]

    # PRIORITY 1: Language-specific queries (highest weight — language is most important filter)
    if primary_genre and is_turkish:
        queries.append(f"{primary_genre} türkçe")
        queries.append(f"türkçe {primary_genre}")
        queries.append(f"{primary_genre} turkish")
    elif primary_genre and language:
        queries.append(f"{primary_genre} {language}")
        queries.append(f"{language} {primary_genre}")

    # PRIORITY 2: Artist-based queries (very high weight — artist style defines the sound)
    for artist in similar_artists[:3]:
        if artist:
            queries.append(artist)
    if similar_artists and primary_genre:
        queries.append(f"{similar_artists[0]} {primary_genre}")

    # PRIORITY 3: Primary genre + mood descriptors
    if primary_genre and mood_descriptors:
        queries.append(f"{primary_genre} {mood_descriptors[0]}")
        if len(mood_descriptors) > 1:
            queries.append(f"{primary_genre} {mood_descriptors[1]}")

    # PRIORITY 4: Just primary genre
    if primary_genre:
        queries.append(primary_genre)

    # PRIORITY 5: Primary genre + lyrics theme
    if primary_genre and lyrics_theme:
        queries.append(f"{primary_genre} {lyrics_theme}")
    if lyrics_keywords and primary_genre:
        queries.append(f"{primary_genre} {' '.join(lyrics_keywords[:2])}")

    # PRIORITY 6: Lyrics theme alone
    if lyrics_theme:
        queries.append(lyrics_theme)

    # PRIORITY 7: Secondary genres with mood
    if genres and len(genres) > 1:
        for genre in genres[1:2]:
            if mood_descriptors:
                queries.append(f"{genre} {mood_descriptors[0]}")
            else:
                queries.append(genre)

    # PRIORITY 8: Keywords
    if features.get("keywords"):
        queries.append(" ".join(features["keywords"][:2]))

    # PRIORITY 9: General mood (lowest priority)
    if mood_descriptors:
        queries.append(" ".join(mood_descriptors[:2]))

    if not queries:
        queries = ["pop music"]
    
    # Query weights: language/artist queries (idx 0-4) get most results
    all_tracks = []
    seen_ids = set()

    # language queries: idx 0-1, artist queries: idx 2-5, genre/mood: rest
    lang_query_count = 2 if (primary_genre and language) else 0
    artist_query_count = min(len(similar_artists) + (1 if similar_artists and primary_genre else 0), 4)
    high_priority_end = lang_query_count + artist_query_count

    for idx, query in enumerate(queries[:12]):
        if idx < lang_query_count:
            search_limit = 20
            offset = random.randint(0, 2)
        elif idx < high_priority_end:
            search_limit = 20
            offset = random.randint(0, 3)
        elif idx < high_priority_end + 3:
            search_limit = 12
            offset = random.randint(0, 5)
        else:
            search_limit = 8
            offset = random.randint(0, 8)
        
        params = {
            "q": query,
            "type": "track",
            "limit": search_limit,
            "offset": offset
        }
        
        try:
            r = requests.get("https://api.spotify.com/v1/search", headers=headers, params=params, timeout=10)
            if r.ok:
                tracks = r.json().get("tracks", {}).get("items", [])
                for track in tracks:
                    track_id = track.get("id")
                    if track_id and track_id not in seen_ids:
                        seen_ids.add(track_id)
                        all_tracks.append(track)
                        if len(all_tracks) >= candidate_pool_size:
                            break
        except Exception as e:
            print(f"Search error for '{query}': {str(e)}")
            continue
        
        if len(all_tracks) >= candidate_pool_size:
            break
    
    # Last resort fallback
    if not all_tracks:
        genre_query = primary_genre or (genres[0] if genres else "rap")
        try:
            r = requests.get("https://api.spotify.com/v1/search", 
                            headers=headers, 
                            params={"q": genre_query, "type": "track", "limit": min(limit * 2, 20)},
                            timeout=10)
            if r.ok:
                all_tracks = r.json().get("tracks", {}).get("items", [])
        except:
            pass
    
    # Shuffle for variety and return requested amount
    if all_tracks:
        random.shuffle(all_tracks)
        return all_tracks[:limit]
    
    return []

def fetch_spotify_tracks_by_ids(token, track_ids):
    """Batch-fetch full Spotify track metadata for the given IDs.

    Spotify /v1/tracks is still available; we use it to enrich ReccoBeats
    recommendation results (which only return basic metadata) with album art,
    previews, and popularity for display.
    """
    if not track_ids:
        return []

    headers = {"Authorization": f"Bearer {token}"}
    enriched = []
    for i in range(0, len(track_ids), 50):
        batch = [tid for tid in track_ids[i:i + 50] if tid]
        if not batch:
            continue
        try:
            r = requests.get(
                "https://api.spotify.com/v1/tracks",
                headers=headers,
                params={"ids": ",".join(batch)},
                timeout=10,
            )
            if not r.ok:
                print(f"Spotify tracks lookup error {r.status_code}: {r.text[:200]}")
                continue
            for t in r.json().get("tracks", []):
                if t:
                    enriched.append(t)
        except Exception as e:
            print(f"Spotify tracks lookup exception: {e}")
    return enriched


def get_reccobeats_recommendations(token, seed_spotify_ids, target_features=None, limit=20):
    """Get recommendations from ReccoBeats and enrich with full Spotify track info.

    Returns a list of Spotify track dicts (same shape as Spotify search results)
    so the rest of app.py can treat them uniformly.
    """
    if not seed_spotify_ids:
        return []

    pool_size = max(int(limit) * 2, int(limit) + 10)
    recco_tracks = reccobeats.get_recommendations(
        seed_spotify_ids,
        size=min(pool_size, 100),
        target_features=target_features,
    )
    if not recco_tracks:
        return []

    spotify_ids = []
    seen = set()
    for rt in recco_tracks:
        sid = reccobeats.spotify_id_from_href(rt.get("href"))
        if sid and sid not in seen:
            seen.add(sid)
            spotify_ids.append(sid)

    if not spotify_ids:
        return []

    enriched = fetch_spotify_tracks_by_ids(token, spotify_ids)

    # Preserve ReccoBeats' ordering (which already reflects feature similarity)
    order = {sid: idx for idx, sid in enumerate(spotify_ids)}
    enriched.sort(key=lambda t: order.get(t.get("id"), 1_000_000))
    return enriched


def get_audio_features(token, track_ids):
    """Get audio features for multiple tracks via ReccoBeats.

    Spotify's /v1/audio-features is deprecated for new apps, so we resolve the
    given Spotify IDs against ReccoBeats and return a dict keyed by Spotify ID
    in the same shape downstream code already expects.
    """
    if not track_ids:
        return {}
    return reccobeats.get_audio_features_by_spotify_ids(track_ids)

@st.cache_data(ttl=20, show_spinner=False)
def search_tracks_for_autocomplete(token, query, limit=8):
    """Search Spotify tracks for typeahead-like suggestions."""
    if not query or len(query.strip()) < 2:
        return []

    headers = {"Authorization": f"Bearer {token}"}
    params = {
        "q": query.strip(),
        "type": "track",
        "limit": max(1, min(limit, 10)),
    }

    try:
        r = requests.get("https://api.spotify.com/v1/search", headers=headers, params=params, timeout=8)
        if not r.ok:
            return []
        return r.json().get("tracks", {}).get("items", [])
    except Exception:
        return []

def audio_features_to_mood_features(track_info, audio_features):
    """Analyze a track's audio features using LLM and generate mood-based recommendations features"""
    artist_names = ', '.join([a['name'] for a in track_info.get('artists', [])])
    track_name = track_info.get('name', '')
    
    # Build detailed feature description
    feature_text = f"""
Şarkı: "{track_name}" - {artist_names}

Audio Özellikleri:
- Energy (Enerji): {audio_features.get('energy', 0.5):.0%} (0=sakin, 1=enerjik)
- Valence (Mutluluk): {audio_features.get('valence', 0.5):.0%} (0=hüzünlü, 1=mutlu)
- Danceability (Dans Edilebilirlik): {audio_features.get('danceability', 0.5):.0%}
- Acousticness (Akustiklik): {audio_features.get('acousticness', 0.5):.0%} (0=elektronik, 1=akustik)
- Instrumentalness (Enstrümantal): {audio_features.get('instrumentalness', 0):.0%}
- Speechiness (Konuşma): {audio_features.get('speechiness', 0):.0%}
- Loudness (Ses Seviyesi): {audio_features.get('loudness', -10):.1f} dB
- Tempo: {audio_features.get('tempo', 120):.0f} BPM
- Mode: {'Majör (Neşeli)' if audio_features.get('mode', 1) == 1 else 'Minör (Melankolik)'}

Şarkının adı ve sanatçısına bakarak ŞARKI SÖZLERİNİN muhtemel temasını ve konusunu tahmin et.
Bu şarkının ruh halini, müzikal karakterini, TÜRÜNÜ, DİLİNİ ve ŞARKI SÖZLERİ TEMASINI analiz et.
Benzer özelliklere sahip şarkılar bulmak için ideal parametreleri belirle.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            temperature=0.5,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Sen bir müzik analisti ve öneri uzmanısın. Şarkının adı, sanatçısı ve audio özelliklerine bakarak "
                        "şarkının tüm karakteristiklerini (tür, dil, şarkı sözleri teması) analiz ediyorsun.\n\n"
                        "ÖNEMLİ KURALLAR:\n"
                        "1. Şarkının TÜRÜ (genre) ve DİLİ (language) çok önemli - mutlaka doğru belirle\n"
                        "2. Şarkı adı ve sanatçıya bakarak ŞARKI SÖZLERİ TEMASINI tahmin et (örn: aşk, ayrılık, parti, motivasyon, hüzün, nostalji, vs.)\n"
                        "3. Lyrics theme'i arama için kullanılacak, orta seviye öncelikte olmalı\n\n"
                        "Döndür: JSON object with these fields:\n"
                        "- energy, valence, danceability (0-1): enerji, mutluluk, dans edilebilirlik\n"
                        "- acousticness (0-1): akustik vs elektronik (0=elektronik, 1=akustik)\n"
                        "- instrumentalness (0-1): vokal içeriği (0=çok vokal, 1=enstrümantal)\n"
                        "- speechiness (0-1): konuşma içeriği (0=müzik, 0.33-0.66=rap, >0.66=podcast)\n"
                        "- loudness (-60 to 0): ses seviyesi dB cinsinden\n"
                        "- mode (0 or 1): minör=0, majör=1\n"
                        "- tempo (60-180): dakikadaki vuruş sayısı\n"
                        "- primary_genre: şarkının ANA türü (rap, pop, rock, jazz, hip-hop, indie, classical, electronic, folk, country, r&b, vs.)\n"
                        "- genres: 2-3 müzik türü array - primary_genre mutlaka ilk sırada olmalı\n"
                        "- language: şarkının dili (Turkish, English, Spanish, French, Korean, Japanese, vs.)\n"
                        "- lyrics_theme: şarkı sözlerinin ana teması (love, heartbreak, party, motivation, sadness, nostalgia, social, protest, fun, romance, vs.)\n"
                        "- lyrics_keywords: şarkı sözleri için 2-3 kelime array (arama için)\n"
                        "- keywords: 3-5 genel arama kelimesi (mood/stil tanımlayıcı)\n"
                        "- artist_style: kısa sanatçı stili açıklaması\n"
                        "- explanation: Bu şarkının ruh halini, türünü, dilini, şarkı sözü temasını ve neden bu özellikleri seçtiğini açıkla (2-3 cümle)"
                    ),
                },
                {"role": "user", "content": feature_text},
            ],
        )
        
        features_json = response.choices[0].message.content
        features = parse_features(features_json)
        
        # Add explanation if available
        try:
            data = json.loads(features_json)
            features['explanation'] = data.get('explanation', '')
        except:
            features['explanation'] = ''
        
        return features
        
    except Exception as e:
        print(f"LLM audio analysis error: {e}")
        # Fallback: use similar features with slight variation
        return {
            'energy': max(0, min(1, audio_features.get('energy', 0.5) + random.uniform(-0.1, 0.1))),
            'valence': max(0, min(1, audio_features.get('valence', 0.5) + random.uniform(-0.1, 0.1))),
            'danceability': max(0, min(1, audio_features.get('danceability', 0.5) + random.uniform(-0.1, 0.1))),
            'acousticness': audio_features.get('acousticness', 0.5),
            'instrumentalness': audio_features.get('instrumentalness', 0),
            'speechiness': audio_features.get('speechiness', 0.05),
            'loudness': audio_features.get('loudness', -10),
            'mode': audio_features.get('mode', 1),
            'tempo': audio_features.get('tempo', 120),
            'primary_genre': 'rap',
            'genres': ['rap'],
            'language': 'English',
            'lyrics_theme': '',
            'lyrics_keywords': [],
            'keywords': [],
            'explanation': 'Audio features analizi kullanılıyor.'
        }

def get_similar_tracks_by_seed(token, track_id, audio_features=None, artist_ids=None, limit=10):
    """Get similar tracks using search-based approach (recommendations API is restricted)"""
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get the original track details
    try:
        r = requests.get(
            f"https://api.spotify.com/v1/tracks/{track_id}",
            headers=headers,
            timeout=10
        )
        if not r.ok:
            print(f"Failed to get track details: {r.status_code}")
            return []
        
        track = r.json()
        artist_names = [a['name'] for a in track.get('artists', [])]
        track_name = track.get('name', '')
        
    except Exception as e:
        print(f"Error getting track details: {str(e)}")
        return []
    
    # Build search queries based on artist and audio features
    queries = []
    all_tracks = []
    seen_ids = set([track_id])  # Exclude the seed track
    
    # Query 1: Search by artist name
    if artist_names:
        for artist in artist_names[:2]:
            queries.append(f"artist:{artist}")
    
    # Query 2: Search by genre/mood based on audio features
    if audio_features:
        energy = audio_features.get('energy', 0.5)
        valence = audio_features.get('valence', 0.5)
        acousticness = audio_features.get('acousticness', 0.5)
        
        # Determine mood keywords
        if energy > 0.6 and valence > 0.6:
            queries.append("upbeat energetic")
        elif energy > 0.6 and valence < 0.4:
            queries.append("intense powerful")
        elif energy < 0.4 and valence > 0.6:
            queries.append("calm peaceful")
        elif energy < 0.4 and valence < 0.4:
            queries.append("sad melancholic")
        
        # Add acoustic/electronic
        if acousticness > 0.7:
            queries.append("acoustic")
        elif acousticness < 0.3:
            queries.append("electronic")
    
    # Search with each query
    for query in queries[:4]:  # Limit to 4 queries
        try:
            params = {
                "q": query,
                "type": "track",
                "limit": min(20, limit * 2),
                "offset": 0
            }
            
            r = requests.get(
                "https://api.spotify.com/v1/search",
                headers=headers,
                params=params,
                timeout=10
            )
            
            if r.ok:
                tracks = r.json().get("tracks", {}).get("items", [])
                for t in tracks:
                    tid = t.get('id')
                    if tid and tid not in seen_ids:
                        seen_ids.add(tid)
                        all_tracks.append(t)
                        if len(all_tracks) >= limit * 3:
                            break
        except Exception as e:
            print(f"Search error: {str(e)}")
            continue
        
        if len(all_tracks) >= limit * 3:
            break
    
    # Shuffle and return
    if all_tracks:
        random.shuffle(all_tracks)
        return all_tracks[:limit]
    
    return []

def generate_similarity_explanation(source_track, source_features, similar_tracks_count):
    """Generate an LLM explanation about why similar tracks were chosen"""
    artist_names = ', '.join([a['name'] for a in source_track.get('artists', [])])
    
    prompt = f"""
Kaynak Şarkı: "{source_track['name']}" - {artist_names}

Audio Features:
- Energy (Enerji): {source_features.get('energy', 0):.0%} (0=sakin, 1=enerjik)
- Valence (Mutluluk): {source_features.get('valence', 0):.0%} (0=hüzünlü, 1=mutlu)
- Danceability (Dans Edilebilirlik): {source_features.get('danceability', 0):.0%}
- Acousticness (Akustiklik): {source_features.get('acousticness', 0):.0%} (0=elektronik, 1=akustik)
- Tempo: {source_features.get('tempo', 0):.0f} BPM
- Mode: {'Majör (Neşeli)' if source_features.get('mode', 1) == 1 else 'Minör (Melankolik)'}

Bu şarkının ruh halini ve müzikal özelliklerini 2-3 cümle ile açıkla. 
Bulunan {similar_tracks_count} benzer şarkının neden bu özelliklere göre seçildiğini belirt.
"""
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.5,
            messages=[
                {"role": "system", "content": "Sen bir müzik uzmanısın. Audio features'lara bakarak şarkıların ruh halini ve benzerliklerini açıklıyorsun."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"LLM explanation error: {e}")
        return f'Bu şarkı, {source_features.get("energy", 0):.0%} enerji ve {source_features.get("valence", 0):.0%} mutluluk seviyesiyle karakterize ediliyor. Benzer audio özelliklere sahip {similar_tracks_count} şarkı bulundu.'

def get_recommendations(token, features, limit=10):
    """Get track recommendations.

    Spotify's /v1/recommendations is deprecated for new apps, so we combine:
      1. Spotify search (good for language + genre keyword matches)
      2. ReccoBeats /v1/track/recommendation seeded by the top search hits
         with audio-feature filters derived from the LLM target features
    """
    seed_pool = get_recommendations_via_search(token, features, limit=max(limit, 20))

    seed_ids = [t.get("id") for t in seed_pool[:3] if t.get("id")]
    recco_tracks = get_reccobeats_recommendations(
        token=token,
        seed_spotify_ids=seed_ids,
        target_features=features,
        limit=max(limit * 3, 30),
    ) if seed_ids else []

    # Dedupe, preferring ReccoBeats results (they're feature-matched)
    combined = []
    seen_ids = set()
    for src in (recco_tracks, seed_pool):
        for t in src:
            tid = t.get("id")
            if tid and tid not in seen_ids:
                seen_ids.add(tid)
                combined.append(t)

    if len(combined) > limit:
        # Keep the ReccoBeats-derived prefix intact; shuffle the search tail for variety
        head = combined[:len(recco_tracks)]
        tail = combined[len(recco_tracks):]
        random.shuffle(tail)
        combined = head + tail

    return combined[:max(limit, len(combined))]

def evaluate_recommendations(mood_text, features, tracks, audio_features_map):
    """LLM evaluates if recommendations match user's mood and provides explanation"""
    
    # Prepare track summary for LLM
    track_summaries = []
    for i, track in enumerate(tracks[:5], 1):  # Analyze first 5 tracks
        track_id = track.get('id')
        artist_names = ', '.join([a['name'] for a in track.get('artists', [])])
        
        summary = {
            'name': track['name'],
            'artist': artist_names,
            'popularity': track.get('popularity', 0)
        }
        
        # Add audio features if available
        if track_id and track_id in audio_features_map:
            af = audio_features_map[track_id]
            summary['features'] = {
                'energy': round(af.get('energy', 0), 2),
                'valence': round(af.get('valence', 0), 2),
                'danceability': round(af.get('danceability', 0), 2),
                'tempo': round(af.get('tempo', 0), 0),
                'acousticness': round(af.get('acousticness', 0), 2),
                'mode': 'major' if af.get('mode', 1) == 1 else 'minor'
            }
        
        track_summaries.append(summary)
    
    # Create evaluation prompt
    prompt = f"""Kullanıcının ruh hali: "{mood_text}"

Hedef müzik özellikleri:
- Enerji: {features['energy']:.0%}
- Mutluluk (Valence): {features['valence']:.0%}
- Dans: {features['danceability']:.0%}
- Tempo: {features['tempo']:.0f} BPM
- Akustik: {features['acousticness']:.0%}
- Ton: {'Majör (mutlu)' if features['mode'] == 1 else 'Minör (üzgün)'}

Önerilen şarkılar:
{json.dumps(track_summaries, indent=2, ensure_ascii=False)}

Puanlama rubriği (MUTLAKA bunu kullan):
- 9-10: Şarkıların %80+'ı hem duygusal hem audio özellikleri açısından ruh haliyle mükemmel uyumlu
- 7-8: Şarkıların %60+'ı iyi uyumlu, birkaç zayıf parça var
- 5-6: Yarısı uyumlu, yarısı uyumsuz
- 1-4: Çoğu şarkı ruh haliyle uyumsuz

Görevin:
1. Yukarıdaki rubriğe göre dürüstçe bir puan ver. Şarkılar gerçekten uyumluysa 9-10 vermekten çekinme.
2. Neden bu şarkıları önerdik? (2-3 cümle, samimi ve kişisel bir dille)
3. Hangi şarkılar en uygun, hangiler zayıf? (şarkı isimlerini belirt)

JSON formatında cevap ver:
{{
  "score": <1-10 arası puan>,
  "explanation": "<açıklama metni>",
    "best_matches": ["<şarkı adı 1>", "<şarkı adı 2>"],
    "weak_matches": ["<uyumu düşük şarkı adı 1>", "<uyumu düşük şarkı adı 2>"],
    "improvement_suggestions": "<uyumu artırmak için kısa öneri>"
}}"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            response_format={"type": "json_object"},
            temperature=0.5,
            messages=[
                {
                    "role": "system",
                    "content": "Sen bir müzik uzmanısın. Kullanıcıya samimi, arkadaşça ve kişisel bir dille konuş. Türkçe cevap ver."
                },
                {"role": "user", "content": prompt}
            ]
        )
        
        evaluation = json.loads(response.choices[0].message.content)
        if "weak_matches" not in evaluation:
            evaluation["weak_matches"] = []
        if "improvement_suggestions" not in evaluation:
            evaluation["improvement_suggestions"] = ""
        return evaluation
    
    except Exception as e:
        # Fallback if LLM fails
        return {
            "score": 7,
            "explanation": f"Bu şarkılar senin '{mood_text}' ruh haline göre seçildi. Her birinin enerji, tempo ve atmosfer özellikleri isteğinle uyumlu!",
            "best_matches": [tracks[0]['name'], tracks[1]['name']] if len(tracks) >= 2 else [],
            "weak_matches": [],
            "improvement_suggestions": ""
        }

def compute_track_fit_score(target_features, track_audio_features):
    """Compute 0-10 fit score of a track against target mood features."""
    if not track_audio_features:
        return 0.0

    weights = {
        "energy": 0.25,       # müziğin tempo/yoğunluk hissi — en belirleyici
        "valence": 0.22,      # duygusal ton (mutlu/üzgün) — ruh hali için kritik
        "danceability": 0.10, # ritim kalıbı
        "tempo": 0.13,        # BPM — enerjiyle örtüşür ama bağımsız etki
        "acousticness": 0.12, # akustik vs elektronik ses rengi
        "instrumentalness": 0.08, # vokal varlığı
        "speechiness": 0.05,  # konuşma/rap yoğunluğu
        "mode": 0.05,         # majör/minör
    }

    # ReccoBeats can return None for individual feature fields (e.g. when a
    # track wasn't fully analyzed). Treat None the same as a missing key.
    def tf(key, default):
        v = track_audio_features.get(key)
        return default if v is None else v

    def gf(key, default):
        v = target_features.get(key)
        return default if v is None else v

    tempo_target = float(gf("tempo", 120.0))
    tempo_value = float(tf("tempo", tempo_target))
    tempo_diff = min(1.0, abs(tempo_value - tempo_target) / 120.0)

    energy_t = float(gf("energy", 0.5))
    valence_t = float(gf("valence", 0.5))
    dance_t = float(gf("danceability", 0.5))
    acoustic_t = float(gf("acousticness", 0.5))
    instr_t = float(gf("instrumentalness", 0.0))
    speech_t = float(gf("speechiness", 0.0))
    mode_t = int(gf("mode", 1))

    weighted_diff = (
        abs(float(tf("energy", energy_t)) - energy_t) * weights["energy"]
        + abs(float(tf("valence", valence_t)) - valence_t) * weights["valence"]
        + abs(float(tf("danceability", dance_t)) - dance_t) * weights["danceability"]
        + tempo_diff * weights["tempo"]
        + abs(float(tf("acousticness", acoustic_t)) - acoustic_t) * weights["acousticness"]
        + abs(float(tf("instrumentalness", instr_t)) - instr_t) * weights["instrumentalness"]
        + abs(float(tf("speechiness", speech_t)) - speech_t) * weights["speechiness"]
        + (0 if int(tf("mode", mode_t)) == mode_t else 1) * weights["mode"]
    )

    fit_score = max(0.0, 1.0 - weighted_diff) * 10.0
    return round(fit_score, 2)

def rank_tracks_by_fit(features, tracks, audio_features_map):
    ranked = []
    for idx, track in enumerate(tracks):
        track_id = track.get("id")
        af = audio_features_map.get(track_id) if track_id else None
        fit_score = compute_track_fit_score(features, af)
        ranked.append(
            {
                "index": idx,
                "track": track,
                "track_id": track_id,
                "fit_score": fit_score,
            }
        )
    ranked.sort(key=lambda x: x["fit_score"])
    return ranked

def dedupe_tracks_by_id(tracks):
    unique_tracks = []
    seen_ids = set()
    for track in tracks:
        track_id = track.get("id")
        if not track_id or track_id in seen_ids:
            continue
        seen_ids.add(track_id)
        unique_tracks.append(track)
    return unique_tracks

def select_top_similar_tracks(token, target_features, candidate_tracks, seed_track_id, limit):
    unique_tracks = dedupe_tracks_by_id(candidate_tracks)
    filtered_tracks = [t for t in unique_tracks if t.get("id") and t.get("id") != seed_track_id]

    if not filtered_tracks:
        return [], {}, 0.0

    candidate_ids = [t["id"] for t in filtered_tracks]
    candidate_audio_features = get_audio_features(token, candidate_ids)

    similar_artists_lower = {a.lower() for a in target_features.get("similar_artists", [])}
    target_lang = target_features.get("language", "").lower()
    is_turkish_target = target_lang in ["turkish", "türkçe", "turkce"]

    scored = []
    for track in filtered_tracks:
        track_id = track.get("id")
        fit_score = compute_track_fit_score(target_features, candidate_audio_features.get(track_id))

        # Artist bonus: track sanatçısı önerilen sanatçılardan biriyle eşleşiyorsa
        track_artist_names = {a.get("name", "").lower() for a in track.get("artists", [])}
        artist_bonus = 1.5 if track_artist_names & similar_artists_lower else 0.0

        # Language bonus: Türkçe hedefleniyorsa TR pazarında olan şarkılara bonus
        language_bonus = 0.0
        if is_turkish_target:
            available_markets = track.get("available_markets", [])
            if "TR" in available_markets:
                language_bonus = 0.8

        popularity_score = (track.get("popularity", 0) / 100.0) * 0.3
        total_score = fit_score + artist_bonus + language_bonus + popularity_score
        scored.append((total_score, fit_score, track))

    scored.sort(key=lambda x: x[0], reverse=True)
    selected = [item[2] for item in scored[:limit]]

    selected_audio_features = {}
    fit_values = []
    for _, fit_score, track in scored[:limit]:
        track_id = track.get("id")
        if track_id in candidate_audio_features:
            selected_audio_features[track_id] = candidate_audio_features[track_id]
        fit_values.append(fit_score)

    avg_fit = round(sum(fit_values) / len(fit_values), 2) if fit_values else 0.0
    return selected, selected_audio_features, avg_fit

def optimize_recommendations_iteratively(token, mood_text, features, tracks, audio_features_map, target_score=8.0, max_rounds=2):
    """Re-run think/evaluate loop and replace low-fit songs to improve alignment score."""
    if not tracks:
        return tracks, audio_features_map, {
            "score": 0,
            "explanation": "Öneri bulunamadığı için optimizasyon yapılamadı.",
            "best_matches": [],
            "weak_matches": [],
            "improvement_suggestions": ""
        }, {
            "initial_score": 0,
            "final_score": 0,
            "rounds_completed": 0,
            "total_replacements": 0,
            "rounds": []
        }

    current_tracks = list(tracks)
    current_audio_features_map = dict(audio_features_map or {})

    optimization_rounds = []
    total_replacements = 0

    evaluation = evaluate_recommendations(mood_text, features, current_tracks, current_audio_features_map)
    initial_score = float(evaluation.get("score", 0))

    for round_idx in range(max_rounds):
        score = float(evaluation.get("score", 0))
        if score >= target_score:
            break

        ranked = rank_tracks_by_fit(features, current_tracks, current_audio_features_map)
        if not ranked:
            break

        weak_names = {name.strip().lower() for name in evaluation.get("weak_matches", []) if isinstance(name, str)}
        indices_to_replace = []

        if weak_names:
            for item in ranked:
                track_name = item["track"].get("name", "").strip().lower()
                if track_name in weak_names:
                    indices_to_replace.append(item["index"])

        replace_count = max(2, min(4, len(current_tracks) // 2))
        if len(indices_to_replace) < replace_count:
            for item in ranked:
                if item["index"] not in indices_to_replace:
                    indices_to_replace.append(item["index"])
                if len(indices_to_replace) >= replace_count:
                    break

        if not indices_to_replace:
            break

        existing_ids = {t.get("id") for t in current_tracks if t.get("id")}
        candidate_limit = max(40, replace_count * 12)
        candidate_tracks = get_recommendations_via_search(token, features, limit=candidate_limit)
        candidate_tracks = [c for c in candidate_tracks if c.get("id") and c.get("id") not in existing_ids]

        if not candidate_tracks:
            optimization_rounds.append(
                {
                    "round": round_idx + 1,
                    "before_score": score,
                    "after_score": score,
                    "replacements": 0,
                    "note": "Yeni aday parça bulunamadı"
                }
            )
            break

        candidate_ids = [c["id"] for c in candidate_tracks if c.get("id")]
        candidate_audio_features = get_audio_features(token, candidate_ids)

        scored_candidates = []
        for candidate in candidate_tracks:
            candidate_id = candidate.get("id")
            candidate_fit = compute_track_fit_score(features, candidate_audio_features.get(candidate_id))
            scored_candidates.append((candidate_fit, candidate))

        scored_candidates.sort(key=lambda x: x[0], reverse=True)

        replaced_this_round = 0
        used_candidate_ids = set()
        ranked_by_index = {item["index"]: item for item in ranked}

        for replace_index in indices_to_replace:
            current_fit = ranked_by_index.get(replace_index, {}).get("fit_score", 0.0)
            selected_candidate = None
            selected_candidate_fit = 0.0

            for candidate_fit, candidate in scored_candidates:
                candidate_id = candidate.get("id")
                if not candidate_id or candidate_id in used_candidate_ids:
                    continue
                if candidate_fit > current_fit:
                    selected_candidate = candidate
                    selected_candidate_fit = candidate_fit
                    break

            if not selected_candidate:
                continue

            current_tracks[replace_index] = selected_candidate
            used_candidate_ids.add(selected_candidate.get("id"))

            candidate_id = selected_candidate.get("id")
            if candidate_id and candidate_id in candidate_audio_features:
                current_audio_features_map[candidate_id] = candidate_audio_features[candidate_id]

            replaced_this_round += 1
            total_replacements += 1

        if replaced_this_round == 0:
            optimization_rounds.append(
                {
                    "round": round_idx + 1,
                    "before_score": score,
                    "after_score": score,
                    "replacements": 0,
                    "note": "Daha uygun bir parça bulunamadı"
                }
            )
            break

        evaluation = evaluate_recommendations(mood_text, features, current_tracks, current_audio_features_map)
        after_score = float(evaluation.get("score", 0))

        optimization_rounds.append(
            {
                "round": round_idx + 1,
                "before_score": score,
                "after_score": after_score,
                "replacements": replaced_this_round,
                "note": evaluation.get("improvement_suggestions", "")
            }
        )

    optimization_meta = {
        "initial_score": initial_score,
        "final_score": float(evaluation.get("score", 0)),
        "rounds_completed": len(optimization_rounds),
        "total_replacements": total_replacements,
        "rounds": optimization_rounds,
    }

    evaluation["optimization"] = optimization_meta
    return current_tracks, current_audio_features_map, evaluation, optimization_meta

# Initialize active tab in session state
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = 0

# Custom tab selector using radio buttons
tab_options = ["Şarkı Öner", "Şarkıdan Bul", "Geçmiş"]
selected_tab = st.radio("", tab_options, index=st.session_state.active_tab, horizontal=True, label_visibility="collapsed", key="tab_selector")

# Update active tab based on selection
st.session_state.active_tab = tab_options.index(selected_tab)

# Spotify-style pill tab styling
st.markdown("""
<style>
    div[data-testid="stRadio"] {
        background: transparent;
        padding: 0;
        margin-bottom: 1.5rem;
    }
    div[data-testid="stRadio"] > div {
        gap: 0.5rem;
        background: transparent;
    }
    div[data-testid="stRadio"] > div > label {
        display: none !important;
    }
    div[data-testid="stRadio"] label[data-baseweb="radio"] {
        background: var(--bg-tinted) !important;
        padding: 0.55rem 1.25rem !important;
        border-radius: 500px !important;
        font-weight: 600 !important;
        cursor: pointer !important;
        transition: background 0.15s ease, color 0.15s ease, transform 0.15s ease !important;
        border: none !important;
        color: #ffffff !important;
        display: inline-block !important;
        margin-right: 0.5rem !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stRadio"] label[data-baseweb="radio"] *,
    div[data-testid="stRadio"] label[data-baseweb="radio"] p,
    div[data-testid="stRadio"] label[data-baseweb="radio"] span,
    div[data-testid="stRadio"] label[data-baseweb="radio"] div {
        color: #ffffff !important;
        font-weight: 600 !important;
    }
    div[data-testid="stRadio"] label[data-baseweb="radio"]:hover {
        background: #333 !important;
        transform: scale(1.03) !important;
        box-shadow: none !important;
    }
    div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
        background: #ffffff !important;
        color: #000000 !important;
        border: none !important;
        box-shadow: none !important;
    }
    div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) *,
    div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p,
    div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) span,
    div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) div {
        color: #000000 !important;
        font-weight: 700 !important;
    }
    div[data-testid="stRadio"] input[type="radio"] {
        opacity: 0 !important;
        position: absolute !important;
        pointer-events: none !important;
        width: 0 !important;
        height: 0 !important;
    }
    div[data-testid="stRadio"] div[data-baseweb="radio"] > div:first-child {
        display: none !important;
    }
</style>
""", unsafe_allow_html=True)

# Render selected tab content
if st.session_state.active_tab == 0:  # Şarkı Öner tab
    st.markdown('<p class="section-subtitle">Ne hissediyorsun?</p>', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title" style="margin-top:0;">Ruh halini anlat</h2>', unsafe_allow_html=True)

    mood_text = st.text_area(
        "",
        placeholder="Örn: Bugün hava çok güzel, enerji doluyum ve dans edebileceğim neşeli şarkılar istiyorum…",
        height=140,
        label_visibility="collapsed"
    )

    if st.button("Şarkı Öner", use_container_width=False, key="recommend_button", type="primary"):
        if not mood_text:
            st.warning("⚠️ Lütfen bir ruh hali yazın.")
        else:
            if not OPENAI_API_KEY:
                st.error("❌ OPENAI_API_KEY env degiskeni tanimli degil.")
                st.stop()
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                st.error("❌ Spotify API icin SPOTIFY_CLIENT_ID ve SPOTIFY_CLIENT_SECRET tanimli degil.")
                st.stop()

        # Progress steps
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Step 1: LLM Analysis
        status_text.text("🤖 AI ruh halini analiz ediyor...")
        progress_bar.progress(25)
        raw_json = mood_to_features(mood_text)

        try:
            features = parse_features(raw_json)
        except Exception:
            st.error("❌ LLM'den beklenen JSON gelmedi.")
            st.write(raw_json)
            st.stop()
        
        progress_bar.progress(50)
        status_text.text("🔍 Spotify'dan şarkılar aranıyor...")

        # Step 2: Get Token
        try:
            token = get_spotify_token()
        except Exception as exc:
            st.error(f"❌ Spotify token hatası: {str(exc)}")
            st.stop()
        
        progress_bar.progress(75)
        
        # Step 3: Get Recommendations
        try:
            tracks = get_recommendations(token, features, limit=num_songs)
            
            # Get audio features for all tracks
            track_ids = [t['id'] for t in tracks if t.get('id')]
            audio_features_map = get_audio_features(token, track_ids)
            
            progress_bar.progress(85)
            status_text.text("🤔 AI önerileri değerlendiriyor...")
            
            # Step 4: LLM evaluates and iteratively optimizes recommendations
            status_text.text("🤔 AI önerileri değerlendiriyor...")
            progress_bar.progress(88)

            tracks, audio_features_map, evaluation, optimization_meta = optimize_recommendations_iteratively(
                token=token,
                mood_text=mood_text,
                features=features,
                tracks=tracks,
                audio_features_map=audio_features_map,
                target_score=8.5,
                max_rounds=4,
            )

            progress_bar.progress(96)
            status_text.text("🧠 AI ikinci düşünme döngüsünü tamamladı...")
            
            progress_bar.progress(100)
            status_text.text(f"✅ {len(tracks)} şarkı bulundu ve değerlendirildi!")
        except Exception as exc:
            st.error(f"❌ Şarkı arama hatası: {str(exc)}")
            import traceback
            st.code(traceback.format_exc())
            st.stop()
        
        st.balloons()
        
        # Save to database and update session state
        import datetime
        
        # Save to database
        record_id = db.add_search(
            mood=mood_text,
            features=features,
            tracks=tracks,
            audio_features_map=audio_features_map,
            evaluation=evaluation
        )
        
        # Add to session state history
        new_entry = {
            'id': record_id,
            'timestamp': datetime.datetime.now(),
            'mood': mood_text,
            'features': features,
            'tracks': tracks,
            'audio_features_map': audio_features_map,
            'evaluation': evaluation,
            'type': 'mood'
        }
        st.session_state.history.insert(0, new_entry)
        st.session_state.combined_history.insert(0, new_entry)
        
        st.markdown("---")

        score = evaluation.get('score', 0)
        explanation = evaluation.get('explanation', '')
        best_matches = evaluation.get('best_matches', [])
        optimization_meta = evaluation.get('optimization', {})

        if score >= 8:
            score_color = "#1DB954"
        elif score >= 6:
            score_color = "#f6b73c"
        else:
            score_color = "#e22134"

        best_html = ""
        if best_matches:
            items = "".join([f'<div class="ai-best-match">{m}</div>' for m in best_matches])
            best_html = f'<div class="ai-card-divider"></div>{items}'

        st.markdown(f"""
        <div class="ai-card">
            <div class="ai-card-header">
                <div class="ai-card-title">
                    <span style="color: var(--accent);">●</span> AI Değerlendirmesi
                </div>
                <div class="ai-card-score">
                    <span class="ai-card-score-value" style="color: {score_color};">{score}</span>
                    <span class="ai-card-score-max">/10</span>
                </div>
            </div>
            <div class="ai-card-body">{explanation}</div>
            {best_html}
        </div>
        """, unsafe_allow_html=True)

        if optimization_meta and optimization_meta.get('rounds_completed', 0) > 0:
            initial_score = optimization_meta.get('initial_score', score)
            final_score = optimization_meta.get('final_score', score)
            replaced = optimization_meta.get('total_replacements', 0)
            st.info(
                f"🧠 AI iyileştirme döngüsü çalıştı: {optimization_meta.get('rounds_completed', 0)} tur, "
                f"{replaced} şarkı değişti, uygunluk puanı {initial_score:.1f} → {final_score:.1f}"
            )
        
        st.markdown('<p class="section-subtitle" style="margin-top:2rem;">Ruh Hali Analizi</p>', unsafe_allow_html=True)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Enerji", f"{features['energy']:.0%}")
        with col2:
            st.metric("Mutluluk", f"{features['valence']:.0%}")
        with col3:
            st.metric("Dans", f"{features['danceability']:.0%}")
        with col4:
            st.metric("Tempo", f"{features['tempo']:.0f} BPM")

        col5, col6, col7, col8 = st.columns(4)
        with col5:
            st.metric("Akustik", f"{features['acousticness']:.0%}")
        with col6:
            st.metric("Enstrümantal", f"{features['instrumentalness']:.0%}")
        with col7:
            st.metric("Konuşma", f"{features['speechiness']:.0%}")
        with col8:
            mode_text = "Majör" if features['mode'] == 1 else "Minör"
            st.metric("Ton", mode_text)

        # Genres & keywords as Spotify-style chips
        if features.get('genres') or features.get('keywords'):
            badge_html = '<div style="margin: 1.25rem 0;">'
            if features.get('genres'):
                badge_html += '<p class="section-subtitle" style="margin-bottom:0.4rem;">Türler</p>'
                for genre in features['genres']:
                    badge_html += f'<span class="chip chip-accent">{genre}</span>'
            if features.get('keywords'):
                badge_html += '<p class="section-subtitle" style="margin: 0.8rem 0 0.4rem 0;">Anahtar Kelimeler</p>'
                for kw in features['keywords']:
                    badge_html += f'<span class="chip">{kw}</span>'
            badge_html += '</div>'
            st.markdown(badge_html, unsafe_allow_html=True)

        st.markdown(f'<h2 class="section-title">Önerilen Şarkılar <span style="color: var(--text-muted); font-weight:500; font-size:1rem;">· {len(tracks)} parça</span></h2>', unsafe_allow_html=True)

        if not tracks:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-state-icon">♪</div>
                <p class="empty-state-title">Şarkı bulunamadı</p>
                <p class="empty-state-body">Farklı bir ruh hali dene.</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            for i, t in enumerate(tracks, 1):
                album_images = t.get('album', {}).get('images', [])
                album_img = album_images[0].get('url', '') if album_images else ''
                artist_names = ', '.join([a['name'] for a in t.get('artists', [])])
                album_name = t.get('album', {}).get('name', 'Unknown Album')
                duration_ms = t.get('duration_ms', 0)
                duration_min = duration_ms // 60000
                duration_sec = (duration_ms % 60000) // 1000
                popularity = t.get('popularity', 0)
                spotify_url = t.get('external_urls', {}).get('spotify', '')
                track_id = t.get('id')

                row_l, row_r = st.columns([5, 1.3])
                with row_l:
                    art_html = f'<img class="song-art" src="{album_img}" alt="">' if album_img else '<div class="song-art"></div>'
                    st.markdown(f"""
                    <div class="song-card">
                        <div class="song-rank">{i}</div>
                        {art_html}
                        <div class="song-meta">
                            <p class="song-title">{t['name']}</p>
                            <p class="song-artist">{artist_names} · {album_name}</p>
                        </div>
                        <div class="song-extras">
                            <span>{duration_min}:{duration_sec:02d}</span>
                            <span>♥ {popularity}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_r:
                    if spotify_url:
                        st.link_button("Dinle", spotify_url, use_container_width=True)

                if track_id and track_id in audio_features_map:
                    af = audio_features_map[track_id]
                    with st.expander("Audio Features — hedefle karşılaştırma"):
                        def _af_bar(label, val, target, fmt="%"):
                            v = float(val or 0)
                            t_ = float(target or 0)
                            if fmt == "%":
                                fill = max(0, min(100, v * 100))
                                target_pct = max(0, min(100, t_ * 100))
                                disp_v = f"{v:.0%}"
                                delta = (v - t_) * 100
                                delta_str = f"{'+' if delta >= 0 else ''}{delta:.0f}%"
                            else:
                                # tempo scale: 60..180
                                fill = max(0, min(100, (v - 60) / 1.2))
                                target_pct = max(0, min(100, (t_ - 60) / 1.2))
                                disp_v = f"{v:.0f} BPM"
                                delta = v - t_
                                delta_str = f"{'+' if delta >= 0 else ''}{delta:.0f}"
                            return f"""
                            <div class="af-row">
                                <div class="af-row-head">
                                    <span class="af-row-label">{label}</span>
                                    <span><span class="af-row-value">{disp_v}</span> <span style="color: var(--text-muted); font-size:0.78rem;">({delta_str})</span></span>
                                </div>
                                <div class="af-bar">
                                    <div class="af-bar-fill" style="width: {fill}%;"></div>
                                    <div class="af-bar-target" style="left: {target_pct}%;"></div>
                                </div>
                            </div>
                            """

                        bars = ""
                        bars += _af_bar("Enerji", af.get('energy'), features.get('energy'))
                        bars += _af_bar("Mutluluk", af.get('valence'), features.get('valence'))
                        bars += _af_bar("Dans", af.get('danceability'), features.get('danceability'))
                        bars += _af_bar("Akustik", af.get('acousticness'), features.get('acousticness'))
                        bars += _af_bar("Enstrümantal", af.get('instrumentalness'), features.get('instrumentalness'))
                        bars += _af_bar("Konuşma", af.get('speechiness'), features.get('speechiness'))
                        bars += _af_bar("Tempo", af.get('tempo'), features.get('tempo'), fmt="bpm")

                        mode_v = "Majör" if af.get('mode', 1) == 1 else "Minör"
                        mode_t = "Majör" if features.get('mode', 1) == 1 else "Minör"
                        mode_match = "eşleşiyor" if mode_v == mode_t else "farklı"
                        mode_color = "var(--accent)" if mode_v == mode_t else "var(--text-muted)"
                        bars += f"""
                        <div class="af-row">
                            <div class="af-row-head">
                                <span class="af-row-label">Ton</span>
                                <span><span class="af-row-value">{mode_v}</span> <span style="color: {mode_color}; font-size:0.78rem;">({mode_match})</span></span>
                            </div>
                        </div>
                        """

                        st.markdown(f'<div class="af-grid">{bars}</div>', unsafe_allow_html=True)

elif st.session_state.active_tab == 1:  # Şarkıdan Bul tab
    st.markdown('<p class="section-subtitle">Sevdiğin şarkıya benzer şarkılar</p>', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title" style="margin-top:0;">Bir şarkıyı seç, benzerlerini bul</h2>', unsafe_allow_html=True)
    st.markdown('<p style="color: var(--text-secondary); margin-bottom: 1.5rem;">AI şarkının duygusal özelliklerini analiz edip ReccoBeats üzerinden benzer parçalar önerir.</p>', unsafe_allow_html=True)

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown('<p class="section-subtitle" style="margin-bottom:0.4rem;">Şarkı Ara</p>', unsafe_allow_html=True)
        search_query = ""
        selected_track_from_suggestion = None

        if HAS_SEARCHBOX:
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                st.info("Spotify önerileri için API ayarları gerekli.")
            else:
                try:
                    from streamlit_searchbox import st_searchbox

                    if "autocomplete_track_map" not in st.session_state:
                        st.session_state.autocomplete_track_map = {}

                    live_token = get_spotify_token()

                    def spotify_live_search(searchterm: str):
                        tracks = search_tracks_for_autocomplete(live_token, searchterm, limit=8)
                        option_to_track = {}
                        options = []
                        for track in tracks:
                            artist_names = ', '.join([a.get('name', '') for a in track.get('artists', [])])
                            album_name = track.get('album', {}).get('name', '')
                            label = f"{track.get('name', 'Bilinmeyen Şarkı')} — {artist_names} · {album_name}"
                            option_to_track[label] = track
                            options.append(label)

                        st.session_state.autocomplete_track_map = option_to_track
                        return options

                    selected_option = st_searchbox(
                        spotify_live_search,
                        placeholder="Yazmaya başla (Enter gerekmez): Örn. bohemian, just dance...",
                        label="",
                        key="song_search_live"
                    )

                    if selected_option:
                        selected_track_from_suggestion = st.session_state.autocomplete_track_map.get(selected_option)
                        search_query = selected_option

                except Exception:
                    st.caption("Canlı öneri geçici olarak yüklenemedi. Aşağıdan manuel arama yapabilirsin.")

        if not HAS_SEARCHBOX:
            search_query = st.text_input(
                "",
                placeholder="Örn: Bohemian Rhapsody Queen veya Just Dance Lady Gaga",
                label_visibility="collapsed",
                key="song_search"
            )
    
    with col2:
        st.markdown('<p class="section-subtitle" style="margin-bottom:0.4rem;">Öneri Sayısı</p>', unsafe_allow_html=True)
        similar_song_count = st.slider("", min_value=5, max_value=15, value=8, step=1, label_visibility="collapsed", key="similar_count")

    if selected_track_from_suggestion:
        st.markdown('<p class="section-subtitle" style="margin-top:1rem;">Önizleme</p>', unsafe_allow_html=True)
        preview_url = selected_track_from_suggestion.get('preview_url')
        if preview_url:
            st.audio(preview_url, format="audio/mp3")
        else:
            st.caption("Bu şarkı için Spotify önizlemesi yok.")

        selected_spotify_url = selected_track_from_suggestion.get('external_urls', {}).get('spotify')
        if selected_spotify_url:
            st.link_button("🎵 Spotify'da Aç", selected_spotify_url, use_container_width=False)
    
    if st.button("Benzer Şarkıları Bul", use_container_width=False, key="find_similar_button", type="primary"):
        if not search_query and not selected_track_from_suggestion:
            st.warning("⚠️ Lütfen bir şarkı adı veya sanatçı yazın.")
        else:
            if not SPOTIFY_CLIENT_ID or not SPOTIFY_CLIENT_SECRET:
                st.error("❌ Spotify API icin SPOTIFY_CLIENT_ID ve SPOTIFY_CLIENT_SECRET tanimli degil.")
                st.stop()
            
            # Progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            has_real_features = False
            source_features = {}
            
            # Step 1: Search for the song
            status_text.text("🔍 Şarkı aranıyor...")
            progress_bar.progress(25)
            
            try:
                token = get_spotify_token()

                if selected_track_from_suggestion and selected_track_from_suggestion.get('id'):
                    selected_track = selected_track_from_suggestion
                else:
                    # Fallback search for manual query
                    headers = {"Authorization": f"Bearer {token}"}
                    params = {
                        "q": search_query,
                        "type": "track",
                        "limit": 5
                    }

                    r = requests.get("https://api.spotify.com/v1/search", headers=headers, params=params, timeout=10)

                    if not r.ok:
                        st.error(f"❌ Spotify arama hatası: {r.status_code}")
                        st.stop()

                    search_results = r.json().get("tracks", {}).get("items", [])

                    if not search_results:
                        st.warning("⚠️ Şarkı bulunamadı. Farklı bir şarkı adı deneyin.")
                        st.stop()

                    # Fallback behavior: first result
                    selected_track = search_results[0]
                
                # Show what we found
                progress_bar.progress(50)
                status_text.text(f"✅ Şarkı bulundu: {selected_track['name']}")
                
                # Show the found track info
                st.markdown("**🎵 Bulunan Şarkı:**")
                col_img, col_info = st.columns([1, 5])
                with col_img:
                    album_images = selected_track.get('album', {}).get('images', [])
                    if album_images:
                        st.image(album_images[-1].get('url', ''), width=80)
                with col_info:
                    artist_names = ', '.join([a['name'] for a in selected_track.get('artists', [])])
                    st.markdown(f"**{selected_track['name']}**")
                    st.caption(f"🎤 {artist_names}")
                
                import time
                time.sleep(0.5)  # Small delay for user to see
                
                progress_bar.progress(60)
                status_text.text("🎵 Şarkı özellikleri alınıyor...")
                
                # Get audio features for the selected track
                track_id = selected_track.get('id')
                
                if not track_id:
                    st.error("❌ Şarkı ID'si bulunamadı.")
                    st.stop()
                
                track_ids = [track_id]
                audio_features_map = get_audio_features(token, track_ids)
                
                has_real_features = track_id in audio_features_map and audio_features_map[track_id] is not None
                
                if not has_real_features:
                    # Use default/estimated features based on general characteristics
                    source_features = {
                        'energy': 0.5,
                        'valence': 0.5,
                        'danceability': 0.5,
                        'acousticness': 0.3,
                        'instrumentalness': 0.0,
                        'speechiness': 0.05,
                        'loudness': -10.0,
                        'mode': 1,
                        'tempo': 120,
                    }
                else:
                    source_features = audio_features_map[track_id]
                
                progress_bar.progress(70)
                status_text.text("🤖 AI ile şarkı özellikleri analiz ediliyor...")
                
                # Use LLM to analyze audio features and generate mood-based recommendations features
                mood_features = audio_features_to_mood_features(selected_track, source_features)
                
                # Display the AI analysis
                if mood_features.get('explanation'):
                    st.info(f"🎵 **AI Analizi:** {mood_features['explanation']}")
                
                # Show genre, language, and lyrics theme
                info_cols = st.columns(3)
                with info_cols[0]:
                    primary_genre = mood_features.get('primary_genre', 'pop')
                    st.markdown(f"**🎸 Tür:** {primary_genre.title()}")
                with info_cols[1]:
                    language = mood_features.get('language', 'English')
                    st.markdown(f"**🌍 Dil:** {language}")
                with info_cols[2]:
                    lyrics_theme = mood_features.get('lyrics_theme', '')
                    if lyrics_theme:
                        st.markdown(f"**📝 Şarkı Sözü Teması:** {lyrics_theme.title()}")
                    else:
                        st.markdown(f"**📝 Şarkı Sözü:** -")
                
                # Show the features as percentages (like in mood search)
                st.markdown("**📊 Hedeflenen Müzikal Özellikler:**")
                feat_cols = st.columns(4)
                with feat_cols[0]:
                    st.metric("Enerji", f"{mood_features.get('energy', 0.5):.0%}")
                with feat_cols[1]:
                    st.metric("Mutluluk", f"{mood_features.get('valence', 0.5):.0%}")
                with feat_cols[2]:
                    st.metric("Dans", f"{mood_features.get('danceability', 0.5):.0%}")
                with feat_cols[3]:
                    st.metric("Tempo", f"{mood_features.get('tempo', 120):.0f} BPM")
                
                progress_bar.progress(80)
                status_text.text("🔍 Bu özelliklere uygun şarkılar aranıyor...")

                pool_limit = max(similar_song_count * 6, 40)

                # PRIMARY source: ReccoBeats recommendation seeded by the selected track
                # with feature filters derived from the LLM analysis. This replaces
                # Spotify's deprecated /v1/recommendations endpoint.
                recco_tracks = get_reccobeats_recommendations(
                    token=token,
                    seed_spotify_ids=[track_id],
                    target_features=mood_features,
                    limit=pool_limit,
                )

                # SUPPLEMENT with Spotify search results so language/genre keyword
                # matches (e.g. Turkish-only filtering) still contribute candidates.
                search_tracks = get_recommendations_via_search(token, mood_features, limit=pool_limit)

                candidate_tracks = recco_tracks + search_tracks

                if len(candidate_tracks) < similar_song_count * 3:
                    extra_limit = max(similar_song_count * 4, 30)
                    extra_tracks = get_recommendations_via_search(token, mood_features, limit=extra_limit)
                    candidate_tracks.extend(extra_tracks)

                similar_tracks, similar_audio_features, avg_fit_score = select_top_similar_tracks(
                    token=token,
                    target_features=mood_features,
                    candidate_tracks=candidate_tracks,
                    seed_track_id=track_id,
                    limit=similar_song_count,
                )

                if not similar_tracks:
                    progress_bar.empty()
                    status_text.empty()
                    st.error("❌ Hiç benzer şarkı bulunamadı. Lütfen başka bir şarkı deneyin.")
                    st.info("💡 İpucu: Daha popüler şarkılar deneyin veya farklı bir şarkı seçin.")
                    st.stop()

                st.caption(f"🎯 Uygunluk iyileştirmesi aktif: {len(candidate_tracks)} aday içinden en iyi {len(similar_tracks)} seçildi (ortalama fit: {avg_fit_score}/10)")
                
                progress_bar.progress(90)
                status_text.text("✨ Sonuçlar hazırlanıyor...")
                
                # Get artist names for description and database
                artist_names = ', '.join([a['name'] for a in selected_track.get('artists', [])])
                
                # Use the LLM's explanation as mood description
                mood_description = mood_features.get('explanation', f'"{selected_track["name"]}" - {artist_names} şarkısına benzer {len(similar_tracks)} şarkı bulundu.')
                
                progress_bar.progress(100)
                status_text.text(f"✅ {len(similar_tracks)} benzer şarkı bulundu!")
                
                st.balloons()
                
                # Save to database
                import datetime
                
                record_id = db.add_song_discovery(
                    source_track=selected_track['name'],
                    source_artist=artist_names,
                    source_track_id=track_id,
                    source_features=source_features if has_real_features else None,
                    similar_tracks=similar_tracks,
                    mood_description=mood_description
                )
                
                # Update session state
                new_entry = {
                    'id': record_id,
                    'timestamp': datetime.datetime.now(),
                    'source_track': selected_track['name'],
                    'source_artist': artist_names,
                    'source_track_id': track_id,
                    'source_features': source_features if has_real_features else None,
                    'similar_tracks': similar_tracks,
                    'mood_description': mood_description,
                    'type': 'song'
                }
                st.session_state.song_discovery_history.insert(0, new_entry)
                st.session_state.combined_history.insert(0, new_entry)
                
                st.markdown("---")

                album_images = selected_track.get('album', {}).get('images', [])
                hero_img = album_images[0].get('url', '') if album_images else ''
                hero_album = selected_track.get('album', {}).get('name', '')
                hero_url = selected_track.get('external_urls', {}).get('spotify', '')

                hero_img_html = f'<img src="{hero_img}" alt="">' if hero_img else '<div style="width:140px;height:140px;background:var(--bg-tinted);border-radius:6px;"></div>'
                st.markdown(f"""
                <div class="source-hero">
                    {hero_img_html}
                    <div style="flex:1; min-width:0;">
                        <p class="source-hero-eyebrow">Kaynak Şarkı</p>
                        <h2 class="source-hero-title">{selected_track['name']}</h2>
                        <p class="source-hero-artist">{artist_names}{' · ' + hero_album if hero_album else ''}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                if hero_url:
                    st.link_button("Spotify'da Dinle", hero_url, use_container_width=False)

                st.markdown(f"""
                <div class="ai-card">
                    <div class="ai-card-header">
                        <div class="ai-card-title"><span style="color: var(--accent);">●</span> AI Analizi</div>
                    </div>
                    <div class="ai-card-body">{mood_description}</div>
                </div>
                """, unsafe_allow_html=True)

                if has_real_features:
                    st.markdown('<p class="section-subtitle" style="margin-top:1.5rem;">Şarkı Özellikleri</p>', unsafe_allow_html=True)
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Enerji", f"{source_features.get('energy', 0):.0%}")
                    with col2:
                        st.metric("Mutluluk", f"{source_features.get('valence', 0):.0%}")
                    with col3:
                        st.metric("Dans", f"{source_features.get('danceability', 0):.0%}")
                    with col4:
                        st.metric("Tempo", f"{source_features.get('tempo', 0):.0f}")
                else:
                    st.info("Bu şarkı için tahmini özellikler kullanıldı — benzer tarz ve duyguya sahip parçalar listelendi.")

                st.markdown(f'<h2 class="section-title">Benzer Şarkılar <span style="color: var(--text-muted); font-weight:500; font-size:1rem;">· {len(similar_tracks)} parça</span></h2>', unsafe_allow_html=True)

                for i, t in enumerate(similar_tracks, 1):
                    album_images = t.get('album', {}).get('images', [])
                    album_img = album_images[0].get('url', '') if album_images else ''
                    artist_names_track = ', '.join([a['name'] for a in t.get('artists', [])])
                    album_name_track = t.get('album', {}).get('name', '')
                    duration_ms = t.get('duration_ms', 0)
                    duration_min = duration_ms // 60000
                    duration_sec = (duration_ms % 60000) // 1000
                    popularity = t.get('popularity', 0)
                    track_url = t.get('external_urls', {}).get('spotify', '')
                    track_id = t.get('id')

                    row_l, row_r = st.columns([5, 1.3])
                    with row_l:
                        art_html = f'<img class="song-art" src="{album_img}" alt="">' if album_img else '<div class="song-art"></div>'
                        st.markdown(f"""
                        <div class="song-card">
                            <div class="song-rank">{i}</div>
                            {art_html}
                            <div class="song-meta">
                                <p class="song-title">{t['name']}</p>
                                <p class="song-artist">{artist_names_track}{' · ' + album_name_track if album_name_track else ''}</p>
                            </div>
                            <div class="song-extras">
                                <span>{duration_min}:{duration_sec:02d}</span>
                                <span>♥ {popularity}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    with row_r:
                        if track_url:
                            st.link_button("Dinle", track_url, use_container_width=True)

                    if has_real_features and track_id and track_id in similar_audio_features:
                        af = similar_audio_features[track_id]
                        with st.expander("Audio Features karşılaştırması"):
                            def _af_bar2(label, val, target, fmt="%"):
                                v = float(val or 0)
                                t_ = float(target or 0)
                                if fmt == "%":
                                    fill = max(0, min(100, v * 100))
                                    target_pct = max(0, min(100, t_ * 100))
                                    disp_v = f"{v:.0%}"
                                    delta = (v - t_) * 100
                                    delta_str = f"{'+' if delta >= 0 else ''}{delta:.0f}%"
                                else:
                                    fill = max(0, min(100, (v - 60) / 1.2))
                                    target_pct = max(0, min(100, (t_ - 60) / 1.2))
                                    disp_v = f"{v:.0f} BPM"
                                    delta = v - t_
                                    delta_str = f"{'+' if delta >= 0 else ''}{delta:.0f}"
                                return f"""
                                <div class="af-row">
                                    <div class="af-row-head">
                                        <span class="af-row-label">{label}</span>
                                        <span><span class="af-row-value">{disp_v}</span> <span style="color: var(--text-muted); font-size:0.78rem;">({delta_str})</span></span>
                                    </div>
                                    <div class="af-bar">
                                        <div class="af-bar-fill" style="width: {fill}%;"></div>
                                        <div class="af-bar-target" style="left: {target_pct}%;"></div>
                                    </div>
                                </div>
                                """

                            bars = ""
                            bars += _af_bar2("Enerji", af.get('energy'), source_features.get('energy'))
                            bars += _af_bar2("Mutluluk", af.get('valence'), source_features.get('valence'))
                            bars += _af_bar2("Dans", af.get('danceability'), source_features.get('danceability'))
                            bars += _af_bar2("Tempo", af.get('tempo'), source_features.get('tempo'), fmt="bpm")
                            st.markdown(f'<div class="af-grid">{bars}</div>', unsafe_allow_html=True)
                
            except Exception as exc:
                st.error(f"❌ Hata: {str(exc)}")
                import traceback
                st.code(traceback.format_exc())

elif st.session_state.active_tab == 2:  # Geçmiş tab
    st.markdown('<p class="section-subtitle">Aramaların</p>', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title" style="margin-top:0;">Geçmiş</h2>', unsafe_allow_html=True)

    if not st.session_state.combined_history:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-state-icon">♪</div>
            <p class="empty-state-title">Henüz arama yapmadın</p>
            <p class="empty-state-body">Ruh haline göre veya sevdiğin şarkılara benzer müzikler keşfet.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        total_combined = len(st.session_state.combined_history)
        total_mood = len([e for e in st.session_state.combined_history if e.get('type') == 'mood'])
        total_song = len([e for e in st.session_state.combined_history if e.get('type') == 'song'])

        mood_searches_with_scores = [e for e in st.session_state.combined_history
                                     if e.get('type') == 'mood' and e.get('evaluation')]
        avg_score = sum([e.get('evaluation', {}).get('score', 0) for e in mood_searches_with_scores]) / max(len(mood_searches_with_scores), 1)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="stat-tile">
                <div class="stat-tile-icon">◉</div>
                <p class="stat-tile-label">Ruh Hali Araması</p>
                <p class="stat-tile-value">{total_mood}</p>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="stat-tile">
                <div class="stat-tile-icon">♫</div>
                <p class="stat-tile-label">Şarkıdan Keşif</p>
                <p class="stat-tile-value">{total_song}</p>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            total_tracks = sum([len(e.get('tracks', e.get('similar_tracks', []))) for e in st.session_state.combined_history])
            st.markdown(f"""
            <div class="stat-tile">
                <div class="stat-tile-icon">♪</div>
                <p class="stat-tile-label">Önerilen Şarkı</p>
                <p class="stat-tile-value">{total_tracks}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("")

        col_left, col_right = st.columns([3, 1])
        with col_left:
            st.markdown(f'<p style="color: var(--text-secondary); margin-top: 0.8rem;">Toplam <strong style="color: var(--text-primary);">{total_combined}</strong> kayıt — {total_mood} ruh hali, {total_song} şarkı keşfi</p>', unsafe_allow_html=True)
        with col_right:
            if st.button("Tümünü Sil", use_container_width=True, key="clear_history_button", type="secondary"):
                # Clear both databases
                deleted_mood = db.clear_all_history()
                deleted_song = db.clear_song_discovery_history()
                # Clear session state
                st.session_state.history = []
                st.session_state.song_discovery_history = []
                st.session_state.combined_history = []
                st.success(f"✅ {deleted_mood + deleted_song} kayıt silindi!")
                st.rerun()
        
        st.markdown("---")
        
        for idx, entry in enumerate(st.session_state.combined_history, 1):
            entry_type = entry.get('type', 'mood')
            timestamp_str = entry['timestamp'].strftime('%d %B %Y, %H:%M')

            if entry_type == 'mood':
                score = entry.get('evaluation', {}).get('score', 0)
                score_indicator = "●" if score >= 8 else "◐" if score >= 6 else "○"

                with st.expander(
                    f"{score_indicator}  Ruh Hali #{idx}  ·  {timestamp_str}",
                    expanded=(idx == 1)
                ):
                    mood_text = entry.get('mood', 'Ruh hali bilgisi yok')

                    st.markdown(f"""
                    <div style="background: var(--bg-tinted); padding: 1rem 1.25rem; border-radius: 8px; margin-bottom: 1rem; border-left: 3px solid var(--accent);">
                        <p class="section-subtitle" style="margin-bottom:0.3rem;">Ruh Hali</p>
                        <p style="color: var(--text-primary); margin: 0; font-size: 0.98rem; line-height: 1.6; font-style: italic;">"{mood_text}"</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if entry.get('evaluation'):
                        eval_data = entry['evaluation']
                        score = eval_data.get('score', 0)
                        explanation = eval_data.get('explanation', '')
                        if score >= 8:
                            score_color = "#1DB954"
                        elif score >= 6:
                            score_color = "#f6b73c"
                        else:
                            score_color = "#e22134"

                        st.markdown(f"""
                        <div class="ai-card">
                            <div class="ai-card-header">
                                <div class="ai-card-title"><span style="color: var(--accent);">●</span> AI Değerlendirmesi</div>
                                <div class="ai-card-score">
                                    <span class="ai-card-score-value" style="color: {score_color};">{score}</span>
                                    <span class="ai-card-score-max">/10</span>
                                </div>
                            </div>
                            <div class="ai-card-body">{explanation}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    features = entry['features']
                    st.markdown('<p class="section-subtitle" style="margin-top:1rem;">Müzik Özellikleri</p>', unsafe_allow_html=True)
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Enerji", f"{features['energy']:.0%}")
                    with col2:
                        st.metric("Mutluluk", f"{features['valence']:.0%}")
                    with col3:
                        st.metric("Dans", f"{features['danceability']:.0%}")
                    with col4:
                        st.metric("Tempo", f"{features['tempo']:.0f}")

                    if features.get('genres'):
                        badge_html = '<div style="margin: 1rem 0 0.5rem 0;"><p class="section-subtitle" style="margin-bottom:0.4rem;">Türler</p>'
                        for genre in features['genres']:
                            badge_html += f'<span class="chip chip-accent">{genre}</span>'
                        badge_html += '</div>'
                        st.markdown(badge_html, unsafe_allow_html=True)

                    st.markdown(f'<p class="section-subtitle" style="margin-top:1rem;">Önerilen Şarkılar · {len(entry["tracks"])} parça</p>', unsafe_allow_html=True)

                    for i, t in enumerate(entry['tracks'], 1):
                        artist_names_track = ', '.join([a['name'] for a in t.get('artists', [])])
                        track_url = t.get('external_urls', {}).get('spotify', '')
                        album_images_t = t.get('album', {}).get('images', [])
                        thumb = album_images_t[-1].get('url', '') if album_images_t else ''
                        thumb_html = f'<img src="{thumb}" style="width:32px;height:32px;border-radius:4px;margin-right:0.75rem;">' if thumb else ''
                        link_html = f'<a href="{track_url}" target="_blank" style="color: var(--accent); text-decoration:none; font-weight:600;">Aç →</a>' if track_url else ''
                        st.markdown(f"""
                        <div style="display:flex; align-items:center; padding: 0.5rem 0; border-bottom: 1px solid var(--border);">
                            <span style="color: var(--text-muted); width: 24px; font-size: 0.85rem; font-feature-settings: 'tnum';">{i}</span>
                            {thumb_html}
                            <div style="flex:1; min-width:0;">
                                <p style="margin:0; color: var(--text-primary); font-size:0.92rem; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{t['name']}</p>
                                <p style="margin:0; color: var(--text-secondary); font-size:0.8rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{artist_names_track}</p>
                            </div>
                            {link_html}
                        </div>
                        """, unsafe_allow_html=True)
            
            else:  # song type
                with st.expander(
                    f"♫  Şarkı Keşfi #{idx}  ·  {timestamp_str}",
                    expanded=(idx == 1)
                ):
                    source_track = entry.get('source_track', 'Unknown')
                    source_artist = entry.get('source_artist', 'Unknown')

                    st.markdown(f"""
                    <div style="background: var(--bg-tinted); padding: 1rem 1.25rem; border-radius: 8px; margin-bottom: 1rem; border-left: 3px solid var(--accent);">
                        <p class="section-subtitle" style="margin-bottom:0.3rem;">Kaynak Şarkı</p>
                        <p style="color: var(--text-primary); margin: 0; font-size: 1.05rem; font-weight: 600;">{source_track}</p>
                        <p style="color: var(--text-secondary); margin: 0.2rem 0 0 0; font-size: 0.88rem;">{source_artist}</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if entry.get('mood_description'):
                        st.markdown(f"""
                        <div class="ai-card">
                            <div class="ai-card-header">
                                <div class="ai-card-title"><span style="color: var(--accent);">●</span> AI Analizi</div>
                            </div>
                            <div class="ai-card-body">{entry['mood_description']}</div>
                        </div>
                        """, unsafe_allow_html=True)

                    if entry.get('source_features'):
                        features = entry['source_features']
                        st.markdown('<p class="section-subtitle" style="margin-top:1rem;">Şarkı Özellikleri</p>', unsafe_allow_html=True)
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Enerji", f"{features.get('energy', 0):.0%}")
                        with col2:
                            st.metric("Mutluluk", f"{features.get('valence', 0):.0%}")
                        with col3:
                            st.metric("Dans", f"{features.get('danceability', 0):.0%}")
                        with col4:
                            st.metric("Tempo", f"{features.get('tempo', 0):.0f}")

                    similar_tracks = entry.get('similar_tracks', [])
                    if similar_tracks:
                        st.markdown(f'<p class="section-subtitle" style="margin-top:1rem;">Benzer Şarkılar · {len(similar_tracks)} parça</p>', unsafe_allow_html=True)
                        for i, t in enumerate(similar_tracks, 1):
                            artist_names_track = ', '.join([a['name'] for a in t.get('artists', [])])
                            track_url = t.get('external_urls', {}).get('spotify', '')
                            album_images_t = t.get('album', {}).get('images', [])
                            thumb = album_images_t[-1].get('url', '') if album_images_t else ''
                            thumb_html = f'<img src="{thumb}" style="width:32px;height:32px;border-radius:4px;margin-right:0.75rem;">' if thumb else ''
                            link_html = f'<a href="{track_url}" target="_blank" style="color: var(--accent); text-decoration:none; font-weight:600;">Aç →</a>' if track_url else ''
                            st.markdown(f"""
                            <div style="display:flex; align-items:center; padding: 0.5rem 0; border-bottom: 1px solid var(--border);">
                                <span style="color: var(--text-muted); width: 24px; font-size: 0.85rem; font-feature-settings: 'tnum';">{i}</span>
                                {thumb_html}
                                <div style="flex:1; min-width:0;">
                                    <p style="margin:0; color: var(--text-primary); font-size:0.92rem; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{t['name']}</p>
                                    <p style="margin:0; color: var(--text-secondary); font-size:0.8rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">{artist_names_track}</p>
                                </div>
                                {link_html}
                            </div>
                            """, unsafe_allow_html=True)