"""
app.py — EduBaseline Streamlit Dashboard
Multi-view app using st.session_state.page & role routing,
styled to match video-references/site-main-page.mov and 01_ux_and_design_guide.md.
"""

import base64
from pathlib import Path
import streamlit as st
import pandas as pd
import engine

# ── Brand Palette (from video-references/site-main-page.mov) ──────────────────
C_NAVY     = "#0E234E"   # Deep Navy (primary ink, dark sections, nav cards)
C_SKY      = "#78B9F7"   # Sky Blue (gradient top, "by the numbers" bg)
C_PEACH    = "#FBE4D2"   # Soft Peach (gradient bottom, pill track, arch)
C_WHITE    = "#FFFFFF"   # Crisp White (active pills, cards, primary white CTAs)
C_CORAL    = "#ED6A5A"   # High priority
C_HONEY    = "#F4B860"   # Moderate priority
C_TEAL     = "#87BBA2"   # Normal / Recovered
C_BORDER   = "#DCE5F0"   # Soft cool border

TIER_STYLE = {
    "High":              (C_CORAL,   "#FFFFFF"),
    "Moderate":          (C_HONEY,   "#1D2433"),
    "Soft":              (C_PEACH,   C_NAVY),
    "Recovered":         (C_TEAL,    "#FFFFFF"),
    "Learning baseline": ("#E5ECF4", C_NAVY),
    "Normal":            (C_TEAL,    "#FFFFFF"),
}

WEEKS = [f"{i:02d}-week" for i in range(1, 11)]

# UI-only synthetic display names (kept out of student_data.csv and engine.py)
_FAKE_NAME_LIST = [
    "Maya Lin", "Jordan Rivera", "Ethan Brooks", "Sofia Patel",
    "Noah Kim", "Ava Morales", "Liam Chen", "Zoe Washington",
    "Lucas Bennett", "Chloe Alvarez", "Mason Foster", "Amara Okafor",
    "Eliot Park", "Nora Gallagher", "Caleb Price", "Hannah Nguyen",
    "Owen Delgado", "Layla Hassan", "Isaac Turner", "Ruby Sato",
    "Julian Reed", "Sienna Kowalski", "Theo Wallace", "Mia Castellanos",
    "Gabriel Cho", "Elena Popov", "Samir Kulkarni", "Clara Dawson",
    "Mateo Vargas", "Iris Takahashi", "Henry Caldwell", "Leah Goldstein",
    "Darius Cole", "Freya Lindqvist", "Adrian Ortiz", "Tessa Sullivan",
    "Nolan Grant", "Priya Nair", "Wyatt Jenkins", "Camila Reyes",
]
STUDENT_FAKE_NAMES = {
    f"STU{i:03d}2030": name for i, name in enumerate(_FAKE_NAME_LIST, start=1)
}


def student_display_name(sid: str) -> str:
    return STUDENT_FAKE_NAMES.get(sid, sid or "—")

LOW_BUTTONS   = engine.LOW_BUTTONS
MID_BUTTONS   = engine.MID_BUTTONS
HIGH_BUTTONS  = engine.HIGH_BUTTONS
BUTTON_POINTS = engine.BUTTON_POINTS

BASE_DIR = Path(__file__).parent
LOGO_MAIN_PATH = BASE_DIR / "assets" / "LOGO_SVGs" / " EduBaselineLogoArtboard 1.svg"
LOGO_MARK_PATH = BASE_DIR / "assets" / "LOGO_SVGs" / " EduBaselineLogoArtboard 2.svg"

st.set_page_config(page_title="EduBaseline", page_icon="📊", layout="wide")


@st.cache_data
def _svg_data_uri(path_str: str, white_invert: bool = False) -> str:
    p = Path(path_str)
    if not p.exists():
        return ""
    raw = p.read_text(encoding="utf-8")
    if white_invert:
        raw = raw.replace("<svg ", '<svg fill="#FFFFFF" ')
    b64 = base64.b64encode(raw.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{b64}"


LOGO_MAIN_URI       = _svg_data_uri(str(LOGO_MAIN_PATH), white_invert=False)
LOGO_MAIN_WHITE_URI = _svg_data_uri(str(LOGO_MAIN_PATH), white_invert=True)
LOGO_MARK_URI       = _svg_data_uri(str(LOGO_MARK_PATH), white_invert=False)
PORTRAIT_PATH = BASE_DIR / "assets" / "picture-of-reese.jpeg"
PORTRAIT_URI = (
    f"data:image/jpeg;base64,{base64.b64encode(PORTRAIT_PATH.read_bytes()).decode('ascii')}"
    if PORTRAIT_PATH.exists() else ""
)

# ── Global Brand CSS & Keyframe Animations ────────────────────────────────────
st.markdown(f"""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700;800&family=Playfair+Display:wght@700;800&family=Space+Mono:ital,wght@0,400;0,700;1,400&display=swap');

  html,
  body,
  .stApp,
  [data-testid="stAppViewContainer"],
  [data-testid="stMain"],
  .main {{ scroll-behavior: smooth !important; }}

  .stApp {{
    background: linear-gradient(180deg, #EAF3FC 0%, #F7FAFD 45%, #FDF5EE 100%);
    color: {C_NAVY};
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  .block-container {{
    max-width: 1320px;
    padding-top: 1rem;
    padding-bottom: 3rem;
  }}
  header[data-testid="stHeader"] {{ background: transparent; }}

  /* Keyframes matching video-references/site-main-page.mov */
  @keyframes fadeInUp {{
    from {{ opacity: 0; transform: translateY(18px); }}
    to   {{ opacity: 1; transform: translateY(0); }}
  }}
  @keyframes fadeInRight {{
    from {{ opacity: 0; transform: translateX(22px); }}
    to   {{ opacity: 1; transform: translateX(0); }}
  }}
  @keyframes gentleBounce {{
    0%, 100% {{ transform: translateY(0); }}
    50%      {{ transform: translateY(7px); }}
  }}

  .anim-up {{ animation: fadeInUp 0.65s ease-out both; }}
  .anim-r1 {{ animation: fadeInRight 0.55s ease-out 0.15s both; }}
  .anim-r2 {{ animation: fadeInRight 0.55s ease-out 0.35s both; }}
  .anim-r3 {{ animation: fadeInRight 0.55s ease-out 0.55s both; }}
  .anim-bounce {{ animation: gentleBounce 2.2s ease-in-out infinite; }}

  /* Floating Pill Nav Bar */
  .edu-nav-pill-logo {{
    background: {C_WHITE};
    border-radius: 999px;
    padding: 0.45rem 1.1rem;
    box-shadow: 0 4px 14px rgba(14, 35, 78, 0.10);
    display: inline-flex;
    align-items: center;
    justify-content: center;
  }}
  .edu-nav-track {{
    background: {C_PEACH};
    border-radius: 999px;
    padding: 0.35rem 0.45rem;
    box-shadow: 0 4px 14px rgba(14, 35, 78, 0.08);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.25rem;
  }}
  .edu-nav-item, .edu-nav-active {{
    color: {C_NAVY} !important;
    border-radius: 999px;
    padding: 0.38rem 1.35rem;
    font-size: 0.92rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: background-color 0.28s cubic-bezier(0.22, 1, 0.36, 1),
                box-shadow 0.28s cubic-bezier(0.22, 1, 0.36, 1),
                transform 0.22s ease;
  }}
  .edu-nav-active {{
    background: {C_WHITE};
    box-shadow: 0 3px 10px rgba(14, 35, 78, 0.12);
  }}
  .edu-nav-item:hover, .edu-nav-item:focus {{
    background: {C_WHITE};
    box-shadow: 0 3px 10px rgba(14, 35, 78, 0.14);
    transform: translateY(-1px);
  }}
  .edu-nav-track:hover .edu-nav-active:not(:hover) {{
    background: transparent;
    box-shadow: none;
  }}
  .st-key-role_drawer {{
    position: fixed !important;
    top: max(5.5rem, 3vh);
    right: clamp(1rem, 3vw, 3rem);
    z-index: 1000;
    width: min(390px, calc(100vw - 2rem));
    max-height: calc(100dvh - max(5.5rem, 3vh) - 1rem);
    overflow-y: auto;
    box-sizing: border-box;
    background: #F4F7FF;
    border: 2px solid {C_NAVY};
    border-radius: 28px;
    padding: 1rem;
    box-shadow: 0 16px 40px rgba(14,35,78,.14);
  }}
  .st-key-role_drawer [data-testid="stExpander"] {{
    background: #FFFFFF;
    border: 1px solid #D7E0F0;
    border-radius: 18px;
    margin: .45rem 0;
  }}
  .st-key-role_drawer [data-testid="stExpander"] summary {{
    color: {C_NAVY} !important;
    background: #FFFFFF !important;
    font-weight: 750 !important;
  }}
  .role-drawer-heading {{
    width: 100%;
    box-sizing: border-box;
    margin: 0 0 .8rem;
    padding: .45rem 1rem;
    border-radius: 22px;
    background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%) !important;
    color: {C_NAVY} !important;
    box-shadow: 0 10px 24px rgba(14,35,78,.12);
  }}

  /* Video-reference Main Page Sections */
  .hero-gradient-box {{
    background: linear-gradient(180deg, #7AB8F5 0%, #C6DDF2 58%, {C_PEACH} 100%);
    border-radius: 26px;
    padding: 4.2rem 2.5rem 3.2rem 2.5rem;
    text-align: center;
    box-shadow: 0 8px 28px rgba(14, 35, 78, 0.08);
    margin-bottom: 1.5rem;
    animation: fadeInUp 0.6s ease-out both;
  }}
  .hero-mono-q {{
    font-family: 'Space Mono', monospace;
    color: {C_NAVY};
    font-size: 1.65rem;
    line-height: 1.55;
    max-width: 720px;
    margin: 0 auto 2.2rem auto;
  }}
  .hero-arrow-btn {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 62px; height: 62px;
    border-radius: 50%;
    background: rgba(14, 35, 78, 0.14);
    color: {C_NAVY} !important;
    font-size: 1.5rem;
    text-decoration: none !important;
    border-bottom: none !important;
    transition: transform 0.2s ease, background 0.2s ease;
  }}
  .hero-arrow-btn:hover,
  .hero-arrow-btn:focus,
  .hero-arrow-btn:visited,
  .hero-arrow-btn:active {{
    text-decoration: none !important;
    border-bottom: none !important;
    color: {C_NAVY} !important;
  }}
  .hero-arrow-btn:hover {{
    background: rgba(14, 35, 78, 0.24);
    transform: scale(1.06);
  }}

  .navy-welcome-box {{
    background: {C_NAVY};
    color: {C_WHITE};
    border-radius: 26px;
    padding: 3rem 2.8rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px rgba(14, 35, 78, 0.18);
    animation: fadeInUp 0.65s ease-out both;
  }}
  .welcome-spaced {{
    font-family: 'Space Mono', monospace;
    letter-spacing: 0.35em;
    font-size: 1.15rem;
    color: {C_WHITE};
    margin-bottom: 0.8rem;
  }}
  .mono-bullet {{
    font-family: 'Space Mono', monospace;
    font-size: 1.05rem;
    line-height: 1.65;
    color: {C_WHITE};
    margin-bottom: 0.85rem;
  }}

  .sky-numbers-box {{
    background: {C_SKY};
    border-radius: 26px;
    padding: 2.6rem 2rem 0 2rem;
    text-align: center;
    overflow: hidden;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 26px rgba(14, 35, 78, 0.08);
    animation: fadeInUp 0.65s ease-out both;
  }}
  .peach-arch {{
    background: {C_PEACH};
    border-radius: 999px 999px 0 0;
    max-width: 640px;
    margin: 1.5rem auto 0 auto;
    padding: 2.8rem 2rem 2.2rem 2rem;
    color: {C_NAVY};
  }}
  .arch-big-num {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 3.4rem;
    font-weight: 800;
    color: {C_NAVY};
    line-height: 1.05;
  }}
  .arch-sub {{
    font-family: 'Space Mono', monospace;
    font-size: 0.98rem;
    color: {C_NAVY};
    margin-top: 0.35rem;
  }}

  .story-gradient-box {{
    background: linear-gradient(180deg, #86C1F6 0%, #CBE0F3 52%, {C_PEACH} 100%);
    border-radius: 26px;
    padding: 2.8rem 2.6rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 26px rgba(14, 35, 78, 0.08);
    animation: fadeInUp 0.65s ease-out both;
  }}
  .closing-gradient-box {{
    background: linear-gradient(180deg, {C_PEACH} 0%, #CBE0F3 48%, #7AB8F5 100%);
    border-radius: 26px;
    padding: 2.6rem 2.6rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 26px rgba(14, 35, 78, 0.08);
  }}
  .closing-navy-card {{
    background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%);
    color: {C_WHITE};
    border-radius: 24px;
    padding: 1.4rem 1.2rem;
    text-align: center;
    box-shadow: 0 8px 22px rgba(14, 35, 78, 0.22);
  }}
  .closing-active-pill {{
    background: {C_WHITE};
    color: {C_NAVY};
    border-radius: 999px;
    padding: 0.5rem 1.2rem;
    font-weight: 700;
    margin-bottom: 0.7rem;
    display: block;
  }}

  /* App Cards (Admin & Teacher views) */
  .edu-card {{
    background: {C_WHITE};
    border: 1.5px solid {C_BORDER};
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
    box-shadow: 0 4px 14px rgba(14, 35, 78, 0.05);
    animation: fadeInUp 0.4s ease-out both;
  }}
  .edu-card-warm {{
    background: {C_PEACH};
    border: 1.5px solid #F0C9AE;
    border-radius: 18px;
    padding: 1.3rem 1.5rem;
    margin-bottom: 1rem;
  }}
  .edu-hero-banner {{
    background: {C_NAVY};
    color: {C_WHITE};
    border-radius: 22px;
    padding: 1.8rem 2rem;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.5rem;
    box-shadow: 0 8px 24px rgba(14, 35, 78, 0.16);
    animation: fadeInUp 0.45s ease-out both;
  }}
  .edu-stat-ring {{
    width: 84px; height: 84px;
    border-radius: 50%;
    border: 5px solid {C_CORAL};
    background: rgba(255,255,255,0.08);
    display: flex; align-items: center; justify-content: center;
    font-size: 1.6rem; font-weight: 800; color: #FFFFFF;
    flex-shrink: 0;
  }}

  /* Badges & Pills */
  .demo-badge {{
    background: {C_PEACH};
    color: {C_NAVY};
    border: 1.5px solid {C_NAVY};
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    display: inline-block;
  }}
  .tier-pill {{
    display: inline-block;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
    line-height: 1.4;
  }}
  .sf-pill {{
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 700;
    background: #EDF2F8;
    color: {C_NAVY};
    border: 1px solid {C_NAVY};
    margin-left: 4px;
  }}

  /* Buttons */
  .stButton > button {{
    border-radius: 999px;
    background: {C_NAVY};
    color: {C_WHITE};
    border: 1.5px solid {C_NAVY};
    font-weight: 600;
    padding: 0.48rem 1.3rem;
    box-shadow: 0 3px 10px rgba(14, 35, 78, 0.10);
    transition: transform 0.15s ease, background 0.15s ease, box-shadow 0.15s ease;
  }}
  .stButton > button:hover {{
    background: {C_SKY};
    border-color: {C_SKY};
    color: {C_NAVY};
    transform: translateY(-1px);
    box-shadow: 0 5px 14px rgba(14, 35, 78, 0.14);
  }}

  h1, h2, h3, h4 {{ color: {C_NAVY}; letter-spacing: -0.01em; }}
  .edu-divider {{
    border: none;
    border-top: 1px solid {C_BORDER};
    margin: 0.85rem 0 1.2rem 0;
  }}
  .edu-footer {{
    border-top: 1px solid {C_BORDER};
    margin-top: 2.5rem;
    padding-top: 1rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    color: #5C6B84;
    font-size: 0.82rem;
  }}
  .edu-table-hdr {{
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #5C6B84;
    padding: 0.4rem 0;
    border-bottom: 2px solid {C_BORDER};
  }}

  /* Teacher note (!) timeline hover bubble (teacher-notes-on-timeline-ux.mov) */
  .note-timeline-strip {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 1.2rem;
    padding: 0.9rem 1rem 0.4rem 1rem;
    background: #F7FAFD;
    border: 1px solid {C_BORDER};
    border-radius: 14px;
    margin-top: 0.6rem;
  }}
  .note-marker-wrap {{
    position: relative;
    display: inline-flex;
    flex-direction: column;
    align-items: center;
  }}
  .note-bang-circle {{
    width: 34px; height: 34px;
    border-radius: 50%;
    border: 2.2px solid {C_NAVY};
    background: {C_WHITE};
    color: {C_NAVY};
    font-weight: 800;
    font-size: 1.05rem;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: transform 0.18s ease, background 0.18s ease, color 0.18s ease;
  }}
  .note-marker-wrap:hover .note-bang-circle {{
    background: {C_NAVY};
    color: {C_WHITE};
    transform: scale(1.08);
  }}
  .note-tooltip-bubble {{
    visibility: hidden;
    opacity: 0;
    position: absolute;
    bottom: 44px;
    left: 50%;
    transform: translateX(-50%) translateY(4px);
    background: #8F99A8;
    color: {C_WHITE};
    padding: 0.45rem 0.85rem;
    border-radius: 10px;
    font-size: 0.78rem;
    font-weight: 600;
    white-space: nowrap;
    max-width: 280px;
    overflow: hidden;
    text-overflow: ellipsis;
    box-shadow: 0 4px 12px rgba(14, 35, 78, 0.18);
    transition: opacity 0.18s ease, transform 0.18s ease;
    z-index: 20;
    pointer-events: none;
  }}
  .note-tooltip-bubble::after {{
    content: "";
    position: absolute;
    top: 100%;
    left: 50%;
    margin-left: -6px;
    border-width: 6px;
    border-style: solid;
    border-color: #8F99A8 transparent transparent transparent;
  }}
  .note-marker-wrap:hover .note-tooltip-bubble {{
    visibility: visible;
    opacity: 1;
    transform: translateX(-50%) translateY(0);
  }}

  /* Consistent controls and focus states across every app view */
  .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div {{
    border-radius: 14px;
    border-color: #C8D5E6;
    background: rgba(255,255,255,0.92);
    color: {C_NAVY};
    transition: border-color .2s ease, box-shadow .2s ease, background .2s ease;
  }}
  .stTextInput input:focus, .stTextArea textarea:focus {{
    border-color: {C_SKY};
    box-shadow: 0 0 0 3px rgba(120,185,247,.24);
    background: {C_WHITE};
  }}
  .stCheckbox label,
  .stCheckbox label p,
  .stCheckbox label span,
  [data-testid="stCheckbox"] label,
  [data-testid="stCheckbox"] label p,
  [data-testid="stCheckbox"] [data-testid="stMarkdownContainer"],
  [data-testid="stCheckbox"] [data-testid="stMarkdownContainer"] p,
  .stRadio label,
  .stRadio label p,
  [data-testid="stToggle"] label,
  [data-testid="stToggle"] label p,
  [data-testid="stWidgetLabel"],
  [data-testid="stWidgetLabel"] p {{ color: {C_NAVY} !important; }}
  [data-testid="stExpander"] {{
    border: 1px solid rgba(14,35,78,.12);
    border-radius: 14px;
    background: rgba(255,255,255,.72);
  }}
  [data-testid="stExpander"] summary {{ color: {C_NAVY} !important; background: transparent !important; font-weight: 700; }}
  [data-testid="stSlider"] [role="slider"] {{ background: {C_NAVY}; border-color: {C_NAVY}; }}
  .stButton > button:focus-visible, a:focus-visible {{
    outline: 3px solid {C_SKY} !important;
    outline-offset: 3px;
  }}
  .stDataFrame,
  [data-testid="stDataFrame"],
  [data-testid="stTable"],
  [data-testid="stVegaLiteChart"],
  [data-testid="stVegaLiteChart"] > div,
  .vega-embed {{
    border-radius: 14px;
    overflow: hidden;
    background: transparent !important;
    background-color: transparent !important;
  }}
  [data-testid="stSpinner"] svg {{ color: {C_NAVY}; }}
  [data-testid="stSpinner"] {{ animation: fadeInUp .24s ease-out both; }}

  /* Landing page composition from site-main-page.mov */
  .stApp:has(#top-hook) {{
    background: {C_SKY};
  }}
  .stApp:has(#top-hook) .block-container {{
    max-width: 1560px;
    padding-top: 0;
    padding-bottom: 2.4rem;
  }}
  html:has(#top-hook) {{ scroll-behavior: smooth; }}
  .stApp:has(#top-hook) .stMain {{
    scroll-snap-type: y proximity;
    scroll-behavior: smooth;
    scroll-timeline-name: --landing-scroll;
    scroll-timeline-axis: block;
  }}
  .stApp:has(#top-hook) header[data-testid="stHeader"],
  .stApp:has(#top-hook) [data-testid="stToolbar"],
  .stApp:has(#top-hook) [data-testid="stDecoration"] {{ display: none !important; }}
  .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) {{
    position: sticky;
    top: 0;
    z-index: 99;
    padding: .25rem 0;
    background: transparent !important;
    background-color: transparent !important;
  }}
  .stApp:has(#top-hook) #top-hook,
  .stApp:has(#top-hook) #welcome-section,
  .stApp:has(#top-hook) .sky-numbers-box,
  .stApp:has(#top-hook) .story-gradient-box,
  .stApp:has(#top-hook) #home-menu {{
    scroll-snap-align: start;
    scroll-margin-top: 5.5rem;
  }}
  .stApp:has(#top-hook) #welcome-section {{ scroll-margin-top: 0; }}
  @keyframes landingSceneEnter {{
    from {{ opacity: .72; filter: saturate(.82); }}
    to {{ opacity: 1; filter: saturate(1); }}
  }}
  .stApp:has(#top-hook) .navy-welcome-box,
  .stApp:has(#top-hook) .sky-numbers-box,
  .stApp:has(#top-hook) .story-gradient-box,
  .stApp:has(#top-hook) .closing-gradient-box {{
    animation-name: landingSceneEnter;
    animation-duration: 1s;
    animation-timing-function: linear;
    animation-fill-mode: both;
    animation-timeline: view();
    animation-range: entry 0% entry 48%;
  }}
  .edu-nav-pill-logo {{
    min-height: 58px;
    height: 58px;
    width: 100%;
    padding: 0 .9rem;
    overflow: hidden;
    box-sizing: border-box;
  }}
  .edu-nav-track {{ min-height: 58px; padding: .32rem .45rem; }}
  .edu-nav-item, .edu-nav-active {{ padding: .55rem clamp(.65rem, 2vw, 2rem); font-size: clamp(.85rem, 1.25vw, 1.15rem); }}
  .stApp:has(#top-hook) .edu-nav-track {{ background: {C_PEACH} !important; width: 100%; margin: 0 auto; }}
  .stApp:has(#top-hook) .stButton {{
    display: flex;
    justify-content: flex-end;
  }}
  .stApp:has(#top-hook) .stButton > button {{
    position: relative;
    overflow: hidden;
    width: fit-content !important;
    min-width: 142px;
    min-height: 54px;
    height: 54px;
    padding: 0 1.45rem 0 1.25rem;
    border: 0;
    border-radius: 999px;
    background: rgba(255, 248, 242, 0.55);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    color: {C_NAVY};
    box-shadow: none;
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    transition: transform 0.2s ease, background-color 0.25s ease;
  }}
  .stApp:has(#top-hook) .stButton > button::before {{
    content: "";
    position: absolute;
    top: 50%;
    left: 0;
    transform: translateY(-50%);
    width: 54px;
    height: 54px;
    border-radius: 999px;
    background: {C_PEACH};
    z-index: 0;
    transition: width 0.32s cubic-bezier(0.22, 1, 0.36, 1), background-color 0.25s ease;
  }}
  .stApp:has(#top-hook) .stButton > button > div,
  .stApp:has(#top-hook) .stButton > button p,
  .stApp:has(#top-hook) .stButton > button span {{
    position: relative;
    z-index: 1;
    color: {C_NAVY} !important;
  }}
  .stApp:has(#top-hook) .stButton > button:hover {{
    background: rgba(255, 248, 242, 0.55);
    color: {C_NAVY};
    transform: none;
  }}
  .stApp:has(#top-hook) .stButton > button:hover::before {{
    width: 100%;
    background: {C_PEACH};
  }}
  .stApp:has(#top-hook) .stButton > button:active {{
    transform: scale(0.96);
  }}
  .hero-gradient-box {{
    min-height: max(620px, calc(100svh - 132px));
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    background: transparent;
    border-radius: 0;
    box-shadow: none;
    padding: 5vh 2vw 3vh;
    margin: 0 -1.5rem 1rem;
  }}
  .hero-mono-q {{
    max-width: 1320px;
    font-size: clamp(2.35rem, 4.55vw, 5.25rem);
    line-height: 1.22;
    font-weight: 400;
    letter-spacing: -.055em;
    margin-bottom: clamp(2.5rem, 7vh, 5.2rem);
  }}
  .hero-arrow-btn {{
    width: clamp(72px, 9vw, 112px);
    height: clamp(72px, 9vw, 112px);
    background: rgba(120,185,247,.42);
    font-size: clamp(2rem, 3vw, 3rem);
  }}
  .hero-arrow-btn:hover {{ background: rgba(120,185,247,.68); }}
  /* Scroll scenes replace the landing-page cards with full-width color fields. */
  .stApp:has(#top-hook) .hero-gradient-box,
  .stApp:has(#top-hook) .navy-welcome-box,
  .stApp:has(#top-hook) .sky-numbers-box,
  .stApp:has(#top-hook) .story-gradient-box,
  .stApp:has(#top-hook) .closing-gradient-box {{
    width: 100vw;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
    border-radius: 0;
    box-shadow: none;
    position: relative;
    overflow: hidden;
  }}
  .stApp:has(#top-hook) .hero-gradient-box {{
    margin-top: 0;
    margin-bottom: 0;
    min-height: 100svh;
    background: transparent;
    isolation: auto;
  }}
  .stApp:has(#top-hook) .hero-welcome-sequence {{
    height: 210svh;
    position: relative;
    view-timeline-name: --hero-welcome;
    view-timeline-axis: block;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
  }}
  .stApp:has(#top-hook) .hero-welcome-stage {{
    position: sticky;
    top: 0;
    height: 100svh;
    overflow: hidden;
    background: {C_NAVY};
  }}
  .stApp:has(#top-hook) .hero-welcome-stage .hero-gradient-box {{
    position: absolute;
    inset: 0;
    min-height: 100%;
    height: 100%;
    width: 100%;
    margin: 0;
    padding: 5vh 2vw 3vh;
    z-index: 1;
  }}
  .stApp:has(#top-hook) .hero-circle {{
    position: absolute;
    z-index: 0;
    width: 92vmin;
    aspect-ratio: 1;
    left: 50%; top: 50%; border-radius: 50%;
    background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 54%, #FBE4D2 100%);
    transform: translate(-50%, -50%);
    animation: heroCircleTravel linear both;
    animation-timeline: --landing-scroll;
    animation-range: 0% 23%;
  }}
  @keyframes heroCircleTravel {{
    from {{ transform: translate(-50%, -50%) scale(1); opacity: 1; }}
    to {{ transform: translate(-50%, -50%) scale(.02); opacity: 0; }}
  }}
  .stApp:has(#top-hook) .hero-gradient-box > * {{ position: relative; z-index: 1; animation: heroQuestionFade linear both; animation-timeline: --landing-scroll; animation-range: 0% 7%; }}
  @keyframes heroQuestionFade {{ to {{ opacity: 0; transform: translateY(-6vh); }} }}
  .stApp:has(#top-hook) .hero-mono-q {{ color: {C_NAVY}; width: 92vmin; max-width: 92vmin; font-size: clamp(1.3rem, 2.1vw, 3.9rem); line-height: 1.22; }}
  .stApp:has(#top-hook) .hero-arrow-btn {{ color: {C_NAVY}; background: rgba(120,185,247,.4); }}
  .stApp:has(#top-hook) .welcome-scroll-marker {{ position: absolute; top: 150svh; left: 0; width: 1px; height: 1px; scroll-snap-align: start; scroll-margin-top: 0; }}
  .stApp:has(#top-hook) .hero-welcome-stage .welcome-overlay {{
    position: absolute;
    z-index: 2;
    inset: 0;
    width: 100%;
    min-height: 100%;
    margin: 0;
    opacity: 0;
    background: transparent !important;
    animation: welcomeSceneReveal linear both;
    animation-timeline: --landing-scroll;
    animation-range: 5% 22%;
  }}
  @keyframes welcomeSceneReveal {{ from {{ opacity: 0; transform: translateY(7vh); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .stApp:has(#top-hook) .navy-welcome-box {{
    min-height: 100svh;
    display: flex;
    align-items: center;
    margin-top: 0;
    margin-bottom: 0;
    padding: clamp(4rem, 11vh, 9rem) clamp(1.25rem, 8vw, 8rem);
    background: {C_NAVY};
    color: {C_NAVY};
  }}
  .stApp:has(#top-hook) .navy-welcome-box > div {{ width: min(100%, 2300px); margin-inline: auto; }}
  .stApp:has(#top-hook) .welcome-spaced,
  .stApp:has(#top-hook) .mono-bullet {{ color: {C_PEACH}; }}
  .stApp:has(#top-hook) .welcome-spaced {{ font-size: clamp(1.3rem, 2.8vw, 2.8rem); }}
  .stApp:has(#top-hook) .mono-bullet {{ font-size: clamp(1.1rem, 2.35vw, 2.3rem); line-height: 1.5; margin-bottom: 1.5rem; }}
  .stApp:has(#top-hook) .welcome-demo-btn {{ display: inline-flex; margin-top: 1.2rem; padding: .75rem 1.8rem; border-radius: 999px; background: {C_WHITE}; color: {C_NAVY} !important; font-size: clamp(1.1rem, 1.7vw, 1.65rem); text-decoration: none !important; box-shadow: 0 8px 20px rgba(0,0,0,.14); transition: transform .25s ease, box-shadow .25s ease; }}
  .stApp:has(#top-hook) .welcome-demo-btn:hover {{ transform: translateY(-3px); box-shadow: 0 12px 28px rgba(0,0,0,.2); }}
  .stApp:has(#top-hook) .mono-bullet {{
    opacity: .2;
    transform: translateX(5vw);
    animation: welcomePointReveal linear both;
    animation-timeline: view();
    animation-range: entry 0% entry 75%;
  }}
  @keyframes welcomePointReveal {{ to {{ opacity: 1; transform: translateX(0); }} }}
  .stApp:has(#top-hook) .welcome-demo-btn {{
    opacity: .2;
    transform: translateY(2rem);
    animation: demoButtonReveal linear both;
    animation-timeline: view();
    animation-range: entry 0% entry 80%;
  }}
  @keyframes demoButtonReveal {{ to {{ opacity: 1; transform: translateY(0); }} }}
  .stApp:has(#top-hook) .sky-numbers-box {{
    min-height: 176svh;
    position: relative;
    margin-top: 0;
    margin-bottom: 0;
    padding: 0 clamp(1rem, 5vw, 5rem);
    background: {C_SKY};
  }}
  .stApp:has(#top-hook) .stats-heading {{ position: sticky; top: 5.5rem; z-index: 2; padding-top: clamp(4rem, 9vh, 7rem); text-align: center; }}
  .stApp:has(#top-hook) .metric-slide {{ min-height: 82svh; display: flex; align-items: center; justify-content: center; view-timeline-name: --metric-slide; view-timeline-axis: block; animation: metricReveal linear both; animation-timeline: --metric-slide; animation-range: entry 5% entry 60%; }}
  @keyframes metricReveal {{ from {{ opacity: .25; transform: translateY(9vh) scale(.88); }} to {{ opacity: 1; transform: translateY(0) scale(1); }} }}
  .stApp:has(#top-hook) .peach-arch {{
    width: min(76vw, 1040px);
    max-width: none;
    min-height: 46svh;
    margin: 0 auto;
    border-radius: 50% 50% 0 0 / 52% 52% 0 0;
    padding: clamp(5rem, 13vh, 10rem) 2rem 2.5rem;
  }}
  .stApp:has(#top-hook) .arch-big-num {{ font-size: clamp(11rem, 23vw, 34rem); line-height: .82; }}
  .stApp:has(#top-hook) .arch-sub {{ font-size: clamp(1.3rem, 2vw, 2rem); }}
  .stApp:has(#top-hook) .story-gradient-box {{
    min-height: 100svh;
    display: flex;
    align-items: center;
    margin-top: 0;
    margin-bottom: 0;
    padding: clamp(4rem, 10vh, 8rem) clamp(1.25rem, 8vw, 8rem);
    background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%);
  }}
  .stApp:has(#top-hook) .story-gradient-box > div {{ width: min(100%, 2300px); margin-inline: auto; }}
  .stApp:has(#top-hook) .story-mark {{ animation: markReveal linear both; animation-timeline: view(); animation-range: entry 0% entry 80%; }}
  .stApp:has(#top-hook) .story-copy {{ animation: storyCopyReveal linear both; animation-timeline: view(); animation-range: entry 0% entry 80%; }}
  @keyframes markReveal {{ from {{ opacity: .2; transform: translateX(-7vw) rotate(-8deg); }} to {{ opacity: 1; transform: translateX(0) rotate(0); }} }}
  @keyframes storyCopyReveal {{ from {{ opacity: .2; transform: translateY(6vh); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .stApp:has(#top-hook) .story-portrait {{
    width: clamp(350px, 27vw, 800px);
    aspect-ratio: 1;
    object-fit: cover;
    filter: grayscale(1);
    clip-path: polygon(50% 0%,59% 7%,68% 2%,74% 12%,85% 10%,88% 21%,98% 27%,94% 38%,100% 48%,93% 57%,99% 67%,89% 74%,91% 85%,79% 88%,73% 99%,62% 94%,51% 100%,42% 93%,31% 98%,25% 87%,14% 89%,12% 77%,2% 71%,8% 60%,0% 50%,7% 41%,2% 30%,13% 24%,11% 13%,23% 12%,29% 2%,40% 7%);
    animation: portraitReveal linear both;
    animation-timeline: view();
    animation-range: entry 0% entry 80%;
  }}
  @keyframes portraitReveal {{ from {{ opacity: .2; transform: translateX(7vw) scale(.88); }} to {{ opacity: 1; transform: translateX(0) scale(1); }} }}
  .stApp:has(#top-hook) .story-cta {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 1.25rem;
    padding: .7rem 1.5rem;
    border-radius: 999px;
    background: {C_WHITE};
    color: #111 !important;
    box-shadow: 0 6px 18px rgba(14,35,78,.18);
    text-decoration: none !important;
    font: 600 1rem 'DM Sans', sans-serif;
    transition: transform .2s ease, box-shadow .2s ease;
  }}
  .stApp:has(#top-hook) .story-cta:hover {{ transform: translateY(-2px); box-shadow: 0 10px 24px rgba(14,35,78,.22); }}
  .stApp:has(#top-hook) .closing-gradient-box {{
    min-height: 100svh;
    display: flex;
    align-items: center;
    margin-top: 0;
    margin-bottom: 0;
    padding: clamp(4rem, 10vh, 8rem) clamp(1.25rem, 8vw, 8rem);
    background: linear-gradient(180deg, #FBE4D2 0%, #C6DDF2 54%, #78B9F7 100%);
  }}
  .stApp:has(#top-hook) .closing-gradient-box > div {{ width: min(100%, 2300px); margin-inline: auto; }}
  .stApp:has(#top-hook) .closing-navy-card {{
    min-width: min(42vw, 680px) !important;
    padding: clamp(2rem, 5vw, 5rem) 3rem;
    background: {C_NAVY};
    border-radius: 40px;
    box-shadow: 0 12px 30px rgba(14,35,78,.2);
    text-align: center;
    color: {C_WHITE};
  }}
  .stApp:has(#top-hook) .closing-active-pill {{
    display: inline-block;
    background: {C_WHITE};
    box-shadow: 0 5px 16px rgba(14,35,78,.2);
    color: {C_NAVY} !important;
    text-decoration: none !important;
  }}
  .stApp:has(#top-hook) .closing-menu-link {{
    display: block;
    padding: .62rem .4rem;
    color: {C_WHITE} !important;
    font-size: clamp(1.25rem, 2.2vw, 2rem);
    text-decoration: none !important;
    transition: transform .2s ease, color .2s ease;
  }}
  .stApp:has(#top-hook) .closing-menu-link:hover {{ color: #31588B !important; transform: translateX(5px); }}
  .stApp:has(#top-hook) .closing-navy-card {{ color: {C_WHITE}; }}
  .stApp:has(#top-hook) [data-testid="stExpander"] {{
    background: transparent;
    border: 0;
    border-top: 1px solid rgba(14,35,78,.22);
    border-radius: 0;
  }}

  /* Every main-page slide occupies one shared sticky viewport. */
  .stApp:has(#top-hook) .stMain {{ scroll-snap-type: none; }}
  .stApp:has(#top-hook) .landing-scroll-track {{
    position: relative;
    height: 650svh;
    width: 100vw;
    margin-left: calc(50% - 50vw);
    margin-right: calc(50% - 50vw);
  }}
  .stApp:has(#top-hook) .landing-sticky-stage {{
    position: sticky;
    top: 0;
    width: 100vw;
    height: 100svh;
    overflow: hidden;
    background: {C_NAVY};
    isolation: isolate;
  }}
  .stApp:has(#top-hook) .landing-scene {{
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    margin: 0;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    visibility: hidden;
    animation-duration: 1s;
    animation-timing-function: linear;
    animation-fill-mode: both;
    animation-timeline: --landing-scroll;
    animation-range: 0% 100%;
  }}
  @keyframes heroSlideOnScroll {{
    0%, 8% {{ opacity: 1; visibility: visible; }}
    13% {{ opacity: 0; visibility: visible; }}
    15%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes welcomeSlideOnScroll {{
    0%, 8% {{ opacity: 0; visibility: hidden; }}
    12% {{ opacity: 1; visibility: visible; }}
    29% {{ opacity: 1; visibility: visible; }}
    33%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes numbersSlideOnScroll {{
    0%, 29% {{ opacity: 0; visibility: hidden; }}
    33%, 61% {{ opacity: 1; visibility: visible; }}
    65%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes schoolsMetricOnScroll {{
    0%, 32% {{ opacity: 0; visibility: hidden; }}
    35%, 46% {{ opacity: 1; visibility: visible; }}
    50%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes studentsMetricOnScroll {{
    0%, 46% {{ opacity: 0; visibility: hidden; }}
    50%, 61% {{ opacity: 1; visibility: visible; }}
    65%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes storySlideOnScroll {{
    0%, 61% {{ opacity: 0; visibility: hidden; }}
    65% {{ opacity: 1; visibility: visible; }}
    78% {{ opacity: 1; visibility: visible; }}
    82%, 100% {{ opacity: 0; visibility: hidden; }}
  }}
  @keyframes closingSlideOnScroll {{
    0%, 78% {{ opacity: 0; visibility: hidden; }}
    82% {{ opacity: 1; visibility: visible; }}
    100% {{ opacity: 1; visibility: visible; }}
  }}
  .stApp:has(#top-hook) .scene-hero {{ z-index: 5; background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%); animation-name: heroSlideOnScroll; flex-direction: column; text-align: center; }}
  .stApp:has(#top-hook) .scene-hero > * {{ animation: none !important; }}
  .stApp:has(#top-hook) .scene-welcome {{ z-index: 4; background: {C_NAVY}; animation-name: welcomeSlideOnScroll; padding: clamp(4rem, 10vh, 8rem) clamp(1.25rem, 7vw, 7rem); }}
  .stApp:has(#top-hook) .scene-numbers {{ z-index: 8; min-height: 0 !important; height: 100svh; background: {C_SKY}; animation-name: numbersSlideOnScroll; flex-direction: column; text-align: center; padding: 2rem; }}
  .stApp:has(#top-hook) .scene-story {{ z-index: 8; background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%); animation-name: storySlideOnScroll; padding: clamp(3rem, 8vh, 7rem) clamp(1.25rem, 7vw, 7rem); }}
  .stApp:has(#top-hook) .scene-closing {{ z-index: 8; background: linear-gradient(180deg, #FBE4D2 0%, #C6DDF2 54%, #78B9F7 100%); animation-name: closingSlideOnScroll; padding: clamp(3rem, 8vh, 7rem) clamp(1.25rem, 7vw, 7rem); }}
  .stApp:has(#top-hook) .hero-transition-circle {{
    position: absolute;
    z-index: 6;
    width: 160vmax;
    aspect-ratio: 1;
    left: 50%; top: 50%;
    border-radius: 50%;
    pointer-events: none;
    background: linear-gradient(180deg, #78B9F7 0%, #C6DDF2 48%, #FBE4D2 100%);
    transform: translate(-50%, -50%) scale(1);
    opacity: 0;
    animation: circleBetweenSlides 1s linear both;
    animation-timeline: --landing-scroll;
    animation-range: 0% 100%;
  }}
  @keyframes circleBetweenSlides {{
    0%, 7% {{ opacity: 0; transform: translate(-50%, -50%) scale(1); }}
    9% {{ opacity: 1; transform: translate(-50%, -50%) scale(1); }}
    18% {{ opacity: 1; transform: translate(-50%, -50%) scale(.02); }}
    20%, 100% {{ opacity: 0; transform: translate(-50%, -50%) scale(.02); }}
  }}
  .stApp:has(#top-hook) .scene-hero .hero-mono-q {{ color: {C_NAVY}; width: min(92vw, 1400px); max-width: 92vw; font-size: clamp(1.3rem, 2.1vw, 3.9rem); line-height: 1.22; position: relative; z-index: 2; }}
  .stApp:has(#top-hook) .scene-hero .hero-mono-q {{ color: {C_NAVY}; animation: heroQuestionColor 1s linear both; animation-timeline: --landing-scroll; animation-range: 0% 100%; }}
  @keyframes heroQuestionColor {{ 0%, 8% {{ color: {C_NAVY}; opacity: 1; }} 12% {{ color: {C_NAVY}; opacity: 0; }} 100% {{ color: {C_NAVY}; opacity: 0; }} }}
  .stApp:has(#top-hook) .scene-hero .hero-arrow-btn {{ position: relative; z-index: 2; color: {C_NAVY}; background: rgba(120,185,247,.4); }}
  .stApp:has(#top-hook) .scene-welcome > div {{ width: min(100%, 2300px); margin-inline: auto; }}
  .stApp:has(#top-hook) .scene-welcome .navy-welcome-box {{ min-height: 0; padding: 0; background: transparent; }}
  .stApp:has(#top-hook) .scene-welcome > div > div:nth-child(2) > .mono-bullet {{
    animation-duration: 1s;
    animation-timing-function: linear;
    animation-fill-mode: both;
    animation-timeline: --landing-scroll;
    animation-range: 0% 100%;
  }}
  .stApp:has(#top-hook) .scene-welcome > div > div:nth-child(2) > .mono-bullet:nth-child(1) {{ animation-name: welcomeBulletOne; }}
  .stApp:has(#top-hook) .scene-welcome > div > div:nth-child(2) > .mono-bullet:nth-child(2) {{ animation-name: welcomeBulletTwo; }}
  .stApp:has(#top-hook) .scene-welcome > div > div:nth-child(2) > .mono-bullet:nth-child(3) {{ animation-name: welcomeBulletThree; }}
  @keyframes welcomeBulletOne {{ 0%, 11% {{ opacity: 0; transform: translateY(.7rem); }} 14% {{ opacity: 1; transform: translateY(0); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes welcomeBulletTwo {{ 0%, 14% {{ opacity: 0; transform: translateY(.7rem); }} 17% {{ opacity: 1; transform: translateY(0); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes welcomeBulletThree {{ 0%, 17% {{ opacity: 0; transform: translateY(.7rem); }} 20% {{ opacity: 1; transform: translateY(0); }} 100% {{ opacity: 1; transform: translateY(0); }} }}
  .stApp:has(#top-hook) .scene-numbers .stats-heading {{ position: absolute; top: 13vh; left: 0; right: 0; z-index: 1; }}
  .stApp:has(#top-hook) .scene-numbers .stats-disclaimer {{ margin-top: .45rem; font-family: 'Space Mono', monospace; font-size: clamp(.8rem, 1vw, 1rem); line-height: 1.4; color: {C_NAVY}; opacity: .9; }}
  .stApp:has(#top-hook) .scene-numbers .peach-arch {{ width: min(76vw, 1040px); height: 58svh; min-height: 0; position: absolute; left: 50%; bottom: 0; transform: translateX(-50%); margin: 0; padding: 0; display: flex; align-items: center; justify-content: center; }}
  .stApp:has(#top-hook) .scene-numbers .number-metric {{ position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding-top: 6vh; animation-duration: 1s; animation-timing-function: linear; animation-fill-mode: both; animation-timeline: --landing-scroll; animation-range: 0% 100%; }}
  .stApp:has(#top-hook) .scene-numbers .metric-schools {{ animation-name: schoolsMetricOnScroll; }}
  .stApp:has(#top-hook) .scene-numbers .metric-students {{ animation-name: studentsMetricOnScroll; }}
  .stApp:has(#top-hook) .scene-story > div,
  .stApp:has(#top-hook) .scene-closing > div {{ width: min(100%, 2300px); margin-inline: auto; }}
  @media (min-width: 781px) {{
    .st-key-role_drawer .st-key-role_drawer_close {{ display: none !important; }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) {{ top: 0; width: 100vw; margin-left: calc(50% - 50vw); box-sizing: border-box; padding: .4rem max(3vw, calc((100vw - 1560px) / 2)); }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] {{ transform: translateX(10vw); }}
    .stApp:has(#top-hook) .scene-welcome > div {{ align-items: flex-start !important; }}
    .stApp:has(#top-hook) .scene-welcome .welcome-spaced {{ color: {C_WHITE} !important; }}
    .stApp:has(#top-hook) .scene-welcome > div {{ width: min(100%, 1100px); justify-content: center !important; gap: clamp(3rem, 4.5vw, 5rem) !important; }}
    .stApp:has(#top-hook) .scene-numbers .stats-heading {{ top: 13vh; }}
    .stApp:has(#top-hook) .scene-numbers .peach-arch {{ height: 58svh; width: min(72vw, 1040px); }}
    .stApp:has(#top-hook) .scene-numbers .arch-big-num {{ font-size: clamp(7rem, 20vh, 15rem); line-height: .9; }}
    .stApp:has(#top-hook) .scene-story {{ padding: 5vh clamp(1rem, 4vw, 4rem); }}
    .stApp:has(#top-hook) .scene-story > div {{ display: flex; flex-wrap: nowrap !important; align-items: center; gap: clamp(1rem, 2vw, 2rem) !important; }}
    .stApp:has(#top-hook) .scene-story .story-mark img {{ height: min(45vh, 440px) !important; max-width: 22vw; }}
    .stApp:has(#top-hook) .scene-story .story-copy {{ min-width: 0 !important; }}
    .stApp:has(#top-hook) .scene-story .story-copy > div:first-child {{ font-size: clamp(2rem, 3.5vw, 4rem) !important; margin-bottom: .7rem !important; }}
    .stApp:has(#top-hook) .scene-story .story-copy > div:nth-child(2) {{ font-size: clamp(1rem, 1.35vw, 1.5rem) !important; line-height: 1.45 !important; max-width: 42vw !important; }}
    .stApp:has(#top-hook) .scene-story .story-portrait {{ width: min(22vw, 340px); aspect-ratio: 4 / 5; height: auto; object-fit: cover; object-position: 50% 18%; border-radius: 18px; flex: 0 0 auto; }}
  }}
  .stApp:has(#top-hook) .landing-marker {{ position: absolute; left: 0; width: 1px; height: 1px; scroll-margin-top: 0; }}
  .stApp:has(#top-hook) #top-hook {{ top: 0; }}
  .stApp:has(#top-hook) #welcome-section {{ top: 100svh; }}
  .stApp:has(#top-hook) #demo-section {{ top: 245svh; }}
  .stApp:has(#top-hook) #home-menu {{ top: 525svh; }}
  @keyframes landingNavColor {{
    0%, 32% {{ background-color: {C_NAVY}; }}
    34%, 61% {{ background-color: {C_SKY}; }}
    62%, 78% {{ background-color: #D5E2EF; }}
    79%, 100% {{ background-color: #BBD8F1; }}
  }}

  @media (max-width: 780px) {{
    html, body {{ max-width: 100%; overflow-x: clip; }}
    .stApp, .stAppViewContainer, .stMain {{ max-width: 100vw; overflow-x: clip; }}
    .block-container {{ width: 100%; max-width: 100%; padding: 1rem .8rem 2rem; box-sizing: border-box; }}
    .stApp:not(:has(#top-hook)) .block-container {{ padding-bottom: calc(8rem + env(safe-area-inset-bottom)); }}
    .stApp header[data-testid="stHeader"], .stApp [data-testid="stToolbar"] {{ display: none !important; }}
    h1 {{ font-size: clamp(1.75rem, 7vw, 2.4rem); }}
    h2 {{ font-size: clamp(1.45rem, 6vw, 2rem); }}
    h3 {{ font-size: clamp(1.2rem, 5vw, 1.55rem); }}
    [data-testid="stHorizontalBlock"] [data-testid="column"] {{ min-width: 0 !important; }}
    [data-testid="stMarkdownContainer"] {{ min-width: 0; overflow-wrap: anywhere; }}
    .edu-nav-pill-logo {{ width: auto; min-height: 48px; height: 48px; padding: .2rem .55rem; }}
    .edu-nav-pill-logo img {{ width: auto !important; max-width: min(64vw, 220px) !important; height: auto !important; max-height: 40px; }}
    .edu-card, .edu-card-warm, .edu-hero-banner, .edu-banner {{ max-width: 100%; min-width: 0; box-sizing: border-box; overflow-wrap: anywhere; }}
    .edu-card, .edu-card-warm {{ padding: 1rem; border-radius: 16px; }}
    .edu-hero-banner {{ flex-direction: column; align-items: stretch; gap: 1rem; padding: 1.2rem; }}
    .edu-stat-ring {{ width: 68px; height: 68px; font-size: 1.35rem; border-width: 4px; }}
    .edu-footer {{ align-items: flex-start; flex-direction: column; gap: .5rem; }}
    .edu-table-hdr {{ font-size: .68rem; overflow-wrap: anywhere; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has([data-testid="stSlider"]) {{
      display: flex !important;
      flex-direction: column !important;
      gap: .2rem !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has([data-testid="stSlider"]) > [data-testid="column"] {{
      width: 100% !important;
      min-width: 0 !important;
      flex: 0 0 auto !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has([data-testid="stSlider"]) > [data-testid="column"]:first-child [data-testid="stMarkdownContainer"] > div {{
      padding-top: 0 !important;
      font-size: 1rem !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has([data-testid="stSlider"]) [data-testid="stSlider"] {{ width: 100%; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has(.edu-table-hdr) {{
      display: flex !important;
      flex-direction: column !important;
      gap: .75rem !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(2)):not(:has(> [data-testid="column"]:nth-child(3))):has(.edu-table-hdr) > [data-testid="column"] {{
      width: 100% !important;
      min-width: 0 !important;
      flex: 0 0 auto !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) {{
      display: grid !important;
      grid-template-columns: minmax(0, 1fr) 48px !important;
      grid-template-areas: "brand menu" "nav nav" "badge badge" !important;
      align-items: center !important;
      column-gap: .6rem !important;
      row-gap: .65rem !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) > [data-testid="column"] {{
      width: 100% !important;
      min-width: 0 !important;
      flex: none !important;
    }}
    .stApp:not(:has(#top-hook)) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:has(.st-key-toggle_menu_btn) {{ position: sticky; top: env(safe-area-inset-top); z-index: 90; padding: .35rem 0 .55rem; background: rgba(247,250,253,.96); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border-bottom: 1px solid rgba(14,35,78,.08); }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) > [data-testid="column"]:nth-child(1) {{ grid-area: brand; display: flex !important; align-items: center !important; justify-content: center !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) > [data-testid="column"]:nth-child(2) {{ grid-area: nav; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) > [data-testid="column"]:nth-child(3) {{ grid-area: badge; text-align: center; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) > [data-testid="column"]:nth-child(4) {{ grid-area: menu; display: flex !important; align-items: center !important; justify-content: center !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .edu-nav-pill-logo {{ width: min(168px, 100%) !important; min-height: 46px !important; height: 46px !important; margin-inline: auto; padding: .2rem .5rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .edu-nav-pill-logo img {{ width: auto !important; max-width: min(148px, 100%) !important; max-height: 38px !important; height: auto !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .st-key-toggle_menu_btn {{ width: 48px !important; min-width: 48px !important; justify-content: center !important; }}
    .stApp:not(:has(#top-hook)) .st-key-toggle_menu_btn button > div > p {{ text-indent: -100vw !important; white-space: nowrap !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .edu-nav-track {{ width: 100%; flex-wrap: wrap; justify-content: center; gap: .2rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .edu-nav-item,
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) .edu-nav-active {{ min-height: 44px; display: flex; align-items: center; justify-content: center; padding: .45rem .7rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn) [data-testid="column"]:nth-child(3) {{ text-align: center; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn):has(#search-bar-marker) {{ grid-template-areas: "brand menu" "search search" "badge badge" !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.st-key-toggle_menu_btn):has(#search-bar-marker) > [data-testid="column"]:nth-child(2) {{ grid-area: search; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) {{
      display: grid !important;
      grid-template-columns: minmax(0, 1fr) !important;
      grid-template-areas: "brand" "nav" "badge" !important;
      justify-items: center !important;
      row-gap: 1.2rem !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"] {{
      width: 100% !important;
      min-width: 0 !important;
      flex: initial !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"]:nth-child(1) {{ grid-area: brand; align-items: center; text-align: center; padding-bottom: .6rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"]:nth-child(2) {{ grid-area: nav; padding-bottom: .6rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"]:nth-child(3) {{ grid-area: badge; text-align: center; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"]:nth-child(4) {{ display: none !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) .edu-nav-pill-logo {{ width: min(210px, 100%); height: 48px; min-height: 48px; padding: .2rem .6rem; margin-inline: auto; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) .edu-nav-pill-logo img {{ width: auto !important; max-width: 180px !important; height: auto !important; max-height: 40px; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) .edu-nav-track {{ width: 100%; height: 48px; min-height: 48px; flex-direction: row; flex-wrap: nowrap; gap: .1rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) .edu-nav-item,
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) .edu-nav-active {{ min-height: 44px; flex: 1 1 0; display: flex; align-items: center; justify-content: center; padding: .3rem .25rem; font-size: clamp(.82rem, 3.2vw, 1rem); white-space: nowrap; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(.edu-nav-pill-logo):has(.edu-nav-track):not(:has(.st-key-toggle_menu_btn)) > [data-testid="column"]:nth-child(1) .stButton > button {{ width: fit-content !important; min-height: 40px; margin-top: .2rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.edu-table-hdr) {{ display: none !important; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) {{
      display: grid !important;
      grid-template-columns: minmax(0, 1fr) auto !important;
      grid-template-areas: "student action" "reason reason" "note note" !important;
      gap: .45rem .7rem !important;
      margin: 0 0 .65rem !important;
      padding: .75rem !important;
      border: 1px solid {C_BORDER} !important;
      border-radius: 14px !important;
      background: #FFFFFF !important;
      box-shadow: 0 3px 10px rgba(14,35,78,.05) !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"] {{
      width: auto !important;
      min-width: 0 !important;
      flex: none !important;
      display: flex !important;
      flex-direction: column !important;
      justify-content: center !important;
    }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"]:nth-child(1) {{ grid-area: student; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"]:nth-child(2) {{ grid-area: reason; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"]:nth-child(3) {{ grid-area: note; flex-direction: row !important; justify-content: flex-start !important; gap: .35rem; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"]:nth-child(4) {{ grid-area: action; align-items: flex-end; }}
    .stApp:not(:has(#top-hook)) [data-testid="stHorizontalBlock"]:has(> [data-testid="column"]:nth-child(4)):has(.tier-pill) > [data-testid="column"]:nth-child(3)::before {{ content: "Teacher note"; color: #5C6B84; font-size: .78rem; font-weight: 600; }}
    .st-key-role_drawer {{ top: calc(env(safe-area-inset-top) + .5rem); right: .5rem; left: .5rem; width: auto; max-height: calc(100dvh - env(safe-area-inset-top) - env(safe-area-inset-bottom) - 1rem); overflow-y: auto; overscroll-behavior: contain; z-index: 10000; padding: .75rem; border-radius: 22px; }}
    .st-key-role_drawer .role-drawer-heading {{ position: sticky; top: -.75rem; z-index: 2; margin: -.75rem -.75rem .75rem; padding: .8rem 3.5rem .8rem .9rem; border-radius: 20px 20px 12px 12px; box-shadow: 0 3px 12px rgba(14,35,78,.08); }}
    .st-key-role_drawer .st-key-role_drawer_close {{ position: absolute !important; top: 1rem; right: 1rem; z-index: 4; width: 42px; height: 42px; }}
    .st-key-role_drawer .st-key-role_drawer_close button {{ width: 42px !important; min-width: 42px !important; height: 42px !important; min-height: 42px !important; padding: 0 !important; border-radius: 50% !important; background: #FFFFFF !important; color: {C_NAVY} !important; font-size: 1.6rem !important; line-height: 1 !important; box-shadow: 0 2px 8px rgba(14,35,78,.1) !important; }}
    .st-key-role_drawer .st-key-role_drawer_close button p {{ margin: 0 !important; }}
    .st-key-flags_filter_card {{ width: 100%; box-sizing: border-box; padding: .85rem; margin-bottom: 1rem; border: 1px solid {C_BORDER}; border-radius: 16px; background: #FFFFFF; }}
    .st-key-flags_filter_card .flags-filter-heading {{ margin: 0 0 .75rem !important; padding: 0 !important; border: 0 !important; border-radius: 0 !important; box-shadow: none !important; background: transparent !important; }}
    .st-key-flags_filter_card h4 {{ margin: 0 !important; }}
    [data-testid="stDataFrame"], [data-testid="stTable"], [data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"], .stPlotlyChart {{ max-width: 100%; }}
    [data-testid="stDataFrame"], [data-testid="stTable"] {{ overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    .stButton > button, [data-testid="stDownloadButton"] button {{ min-height: 44px; height: auto; padding: .65rem 1rem; line-height: 1.2; white-space: normal; }}
    .stTextInput input, .stTextArea textarea, .stSelectbox [data-baseweb="select"] > div, .stNumberInput input {{ min-height: 44px; font-size: 16px !important; }}
    [data-testid="stExpander"] summary {{ min-height: 44px; display: flex; align-items: center; }}
    [data-testid="stCheckbox"] label[data-baseweb="checkbox"] {{ min-height: 44px; }}
    .note-timeline-strip {{ gap: .75rem; flex-wrap: nowrap; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
    .note-tooltip-bubble {{ white-space: normal; width: min(72vw, 280px); }}
    .stApp:not(:has(#top-hook)) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:has(.edu-nav-pill-logo):has(.edu-nav-track) {{ position: sticky; top: env(safe-area-inset-top); z-index: 80; margin: 0 -.8rem; padding: .35rem .8rem .55rem; background: rgba(247,250,253,.96); backdrop-filter: blur(12px); -webkit-backdrop-filter: blur(12px); border-bottom: 1px solid rgba(14,35,78,.08); }}
    [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) {{ padding: 1.25rem 1rem 1rem !important; border-radius: 18px !important; }}
    [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) h1 {{ font-size: clamp(1.45rem, 6vw, 1.8rem) !important; line-height: 1.18 !important; margin: .25rem 0 .85rem !important; text-align: center; }}

    /* Keep the landing-page slide sequence and scroll animation; fit each slide to a phone viewport. */
    .stApp:has(#top-hook) .block-container {{ padding-left: .65rem; padding-right: .65rem; }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) {{
      position: sticky !important;
      top: env(safe-area-inset-top) !important;
      z-index: 99 !important;
      background: transparent !important;
      border-bottom: 0 !important;
    }}
    .stApp:has(#top-hook) .landing-scroll-track {{ width: calc(100% + 1.3rem); margin-left: -.65rem; margin-right: -.65rem; overflow-x: clip; }}
    .stApp:has(#top-hook) .landing-sticky-stage {{ width: 100%; max-width: 100%; margin-left: 0; left: auto; overflow: clip; }}
    .stApp:has(#top-hook) .landing-scene,
    .stApp:has(#top-hook) .hero-gradient-box,
    .stApp:has(#top-hook) .navy-welcome-box,
    .stApp:has(#top-hook) .sky-numbers-box,
    .stApp:has(#top-hook) .story-gradient-box,
    .stApp:has(#top-hook) .closing-gradient-box {{ width: 100%; max-width: 100%; margin-left: 0; margin-right: 0; }}
    .stApp:has(#top-hook) .landing-sticky-stage {{ top: 7rem; height: calc(100svh - 7rem); }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] {{
      display: grid !important;
      grid-template-columns: minmax(96px, .95fr) minmax(0, 2.2fr) !important;
      grid-template-areas: "brand nav" "login ." !important;
      align-items: center !important;
      column-gap: .6rem !important;
      row-gap: .5rem !important;
    }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] [data-testid="column"] {{
      width: auto !important;
      min-width: 0 !important;
      flex: initial !important;
    }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] [data-testid="column"]:nth-child(1) {{ grid-area: brand; }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] [data-testid="column"]:nth-child(2) {{ grid-area: nav; }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] [data-testid="column"]:nth-child(3) {{ grid-area: login; }}
    .stApp:has(#top-hook) .edu-nav-pill-logo {{ width: min(108px, 100%); height: 40px; min-height: 40px; padding: .1rem .3rem; margin-inline: auto; }}
    .stApp:has(#top-hook) .edu-nav-pill-logo img {{ width: auto !important; max-width: 100% !important; height: auto !important; max-height: 30px; }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] .stButton > button {{
      width: min(108px, 100%) !important;
      min-width: 0 !important;
      min-height: 42px;
      height: 42px;
      padding: .25rem .3rem !important;
      font-size: .76rem;
      background: {C_PEACH} !important;
      color: {C_NAVY} !important;
      backdrop-filter: none !important;
      -webkit-backdrop-filter: none !important;
      box-shadow: 0 2px 8px rgba(14,35,78,.1) !important;
      white-space: nowrap;
    }}
    .stApp:has(#top-hook) .block-container > div[data-testid="stVerticalBlock"] > div[data-testid="stLayoutWrapper"]:nth-child(2) > div[data-testid="stHorizontalBlock"] .stButton > button::before {{ display: none !important; }}
    .stApp:has(#top-hook) .edu-nav-track {{ min-height: 48px; height: 48px; width: 100%; padding: .2rem; gap: .1rem; flex-direction: row; justify-content: space-around; }}
    .stApp:has(#top-hook) .edu-nav-item,
    .stApp:has(#top-hook) .edu-nav-active {{ min-height: 44px; flex: 1 1 0; display: flex; align-items: center; justify-content: center; padding: .25rem .1rem; font-size: clamp(.66rem, 2.8vw, .8rem); text-align: center; white-space: nowrap; }}
    .stApp:has(#top-hook) .hero-gradient-box {{ min-height: 74svh; margin: 0; padding: 4vh .8rem; }}
    .stApp:has(#top-hook) .hero-mono-q {{ width: 100%; max-width: 16ch; font-size: clamp(1.5rem, 7vw, 2.35rem); line-height: 1.28; overflow-wrap: anywhere; }}
    .stApp:has(#top-hook) .hero-arrow-btn {{ width: 56px; height: 56px; font-size: 1.6rem; }}
    .stApp:has(#top-hook) .scene-welcome {{ padding: 4.5rem 1rem 1rem !important; }}
    .stApp:has(#top-hook) .scene-welcome > div {{ width: 100%; max-height: 100%; display: flex !important; flex-direction: column !important; flex-wrap: nowrap !important; justify-content: center !important; align-items: center !important; gap: .7rem !important; text-align: center; transform: translateY(-7svh); }}
    .stApp:has(#top-hook) .scene-welcome > div > div {{ width: 100%; min-width: 0 !important; flex: 0 0 auto !important; text-align: center; }}
    .stApp:has(#top-hook) .scene-welcome > div > div:first-child img {{ width: auto !important; max-width: min(56vw, 210px) !important; max-height: 15svh; height: auto !important; }}
    .stApp:has(#top-hook) .scene-welcome .welcome-spaced {{ font-size: clamp(1rem, 4.4vw, 1.45rem) !important; letter-spacing: .2em; margin-bottom: .25rem; }}
    .stApp:has(#top-hook) .scene-welcome .mono-bullet {{ width: min(100%, 34ch); margin-left: auto; margin-right: auto; font-size: clamp(.82rem, 3.5vw, 1rem) !important; line-height: 1.35 !important; margin-bottom: .48rem !important; overflow-wrap: anywhere; text-align: center; }}
    .stApp:has(#top-hook) .scene-welcome .welcome-demo-btn {{ display: inline-flex; min-height: 44px; align-items: center; justify-content: center; align-self: center; margin-top: .15rem; padding: .55rem 1rem; font-size: .95rem; }}
    .stApp:has(#top-hook) .scene-numbers {{ padding: 1rem .6rem !important; }}
    .stApp:has(#top-hook) .scene-numbers .stats-heading {{ top: 15svh; left: 0; right: 0; padding: 0 .25rem; text-align: center; }}
    .stApp:has(#top-hook) .scene-numbers .stats-disclaimer {{ max-width: 92vw; margin: .35rem auto 0; font-size: clamp(.72rem, 3vw, .86rem); }}
    .stApp:has(#top-hook) .scene-numbers .peach-arch {{ width: 96vw; height: 49svh; min-height: 0; bottom: 12svh; }}
    .stApp:has(#top-hook) .scene-numbers .number-metric {{ box-sizing: border-box; padding-top: 0; }}
    .stApp:has(#top-hook) .scene-numbers .arch-big-num {{ font-size: clamp(5rem, 20vw, 8rem); line-height: .9; }}
    .stApp:has(#top-hook) .scene-numbers .arch-sub {{ font-size: clamp(.82rem, 3.4vw, 1rem); }}
    .stApp:has(#top-hook) .scene-story {{ padding: 4.5rem 1rem 1rem !important; }}
    .stApp:has(#top-hook) .scene-story > div {{ max-height: 100%; display: flex !important; flex-direction: column !important; flex-wrap: nowrap !important; justify-content: center !important; gap: .55rem !important; text-align: center; }}
    .stApp:has(#top-hook) .scene-story .story-mark img {{ width: auto; height: min(13svh, 88px) !important; max-width: 28vw; }}
    .stApp:has(#top-hook) .scene-story .story-copy {{ width: 100%; min-width: 0 !important; flex: 0 0 auto !important; }}
    .stApp:has(#top-hook) .scene-story .story-copy > div:first-child {{ font-size: clamp(1.45rem, 7vw, 2rem) !important; letter-spacing: .05em !important; margin: 0 0 .35rem !important; }}
    .stApp:has(#top-hook) .scene-story .story-copy > div:nth-child(2) {{ max-width: 100% !important; font-size: clamp(.82rem, 3.5vw, 1rem) !important; line-height: 1.4 !important; letter-spacing: 0 !important; }}
    .stApp:has(#top-hook) .scene-story .story-cta {{ display: inline-flex; min-height: 44px; align-items: center; margin-top: .25rem; }}
    .stApp:has(#top-hook) .scene-story .story-portrait {{ width: min(36vw, 136px) !important; max-height: none; height: auto !important; aspect-ratio: 4 / 5; object-fit: cover; object-position: 50% 18%; border-radius: 14px; margin: 0 auto; }}
    .stApp:has(#top-hook) .scene-closing {{ padding: 4.5rem 1rem 1rem !important; }}
    .stApp:has(#top-hook) .scene-closing > div {{ display: flex !important; flex-direction: column !important; flex-wrap: nowrap !important; justify-content: center !important; align-items: stretch !important; gap: .8rem !important; }}
    .stApp:has(#top-hook) .scene-closing > div > div:first-child {{ min-width: 0 !important; text-align: center; }}
    .stApp:has(#top-hook) .scene-closing > div > div:first-child img {{ width: auto !important; max-width: min(68vw, 250px) !important; max-height: 17svh; height: auto !important; }}
    .stApp:has(#top-hook) .closing-navy-card {{ width: 100%; min-width: 0 !important; padding: 1rem; border-radius: 22px; }}
    .stApp:has(#top-hook) .closing-active-pill, .stApp:has(#top-hook) .closing-menu-link {{ min-height: 44px; display: flex; align-items: center; justify-content: center; }}
    .stApp:has(#top-hook) .navy-welcome-box,
    .stApp:has(#top-hook) .story-gradient-box,
    .stApp:has(#top-hook) .closing-gradient-box {{ padding-left: 1rem; padding-right: 1rem; }}
  }}
  /* Selection & filter checkboxes matching teacher-report-selection-buttons-ux.mov */
  [data-testid="stCheckbox"] {{
    margin-bottom: 0.35rem;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] {{
    display: inline-flex;
    align-items: center;
    gap: 0.65rem;
    cursor: pointer;
    user-select: none;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] > span:first-of-type {{
    width: 26px !important;
    height: 26px !important;
    min-width: 26px !important;
    min-height: 26px !important;
    border-radius: 7px !important;
    background-color: #ECECEF !important;
    background-image: none !important;
    border: 1.5px solid #9FA4B0 !important;
    box-shadow: 0 2px 4px rgba(14, 35, 78, 0.14) !important;
    transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease, transform 0.1s ease !important;
    margin: 0 !important;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] > span:first-of-type::before,
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] > span:first-of-type::after,
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] > span:first-of-type * {{
    content: none !important;
    display: none !important;
    opacity: 0 !important;
    visibility: hidden !important;
    background-image: none !important;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"] [data-testid="stMarkdownContainer"] p {{
    color: {C_NAVY} !important;
    font-weight: 500;
    transition: color 0.15s ease;
    margin: 0;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:hover [data-testid="stMarkdownContainer"] p {{
    color: #2F6FED !important;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:checked) > span:first-of-type {{
    background-color: #3B76F6 !important;
    background-image: none !important;
    border-color: #3B76F6 !important;
    box-shadow: 0 2px 6px rgba(59, 118, 246, 0.35) !important;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:has(input:checked):hover > span:first-of-type {{
    background-color: #A8C3FA !important;
    background-image: none !important;
    border-color: #3B76F6 !important;
    box-shadow: 0 2px 5px rgba(59, 118, 246, 0.22) !important;
  }}
  [data-testid="stCheckbox"] label[data-baseweb="checkbox"]:active > span:first-of-type {{
    transform: scale(0.95);
  }}
  /* Underline floating-label note boxes matching input-text-boxes-ux.mov */
  [data-testid="stTextArea"] {{
    position: relative;
    margin-top: 0.35rem;
    margin-bottom: 0.55rem;
  }}
  [data-testid="stTextArea"] [data-testid="stWidgetLabel"] {{
    position: relative;
    z-index: 2;
    pointer-events: none;
    transform-origin: left top;
    transform: translateY(24px) scale(1);
    color: #8E95A2 !important;
    transition: transform 0.2s ease, color 0.2s ease;
    margin-bottom: 0 !important;
  }}
  [data-testid="stTextArea"] [data-testid="stWidgetLabel"] p {{
    color: inherit !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
  }}
  [data-testid="stTextArea"]:focus-within [data-testid="stWidgetLabel"],
  [data-testid="stTextArea"]:has(textarea:not(:placeholder-shown)) [data-testid="stWidgetLabel"] {{
    transform: translateY(0px) scale(0.84);
    color: #2EA3F2 !important;
  }}
  [data-testid="stTextArea"]:focus-within [data-testid="stWidgetLabel"] p,
  [data-testid="stTextArea"]:has(textarea:not(:placeholder-shown)) [data-testid="stWidgetLabel"] p {{
    font-weight: 600 !important;
  }}
  [data-testid="stTextArea"] > div,
  [data-testid="stTextArea"] [data-baseweb="textarea"],
  [data-testid="stTextArea"] [data-baseweb="textarea"] > div,
  [data-testid="stTextArea"] [data-baseweb="base-input"] {{
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
  }}
  [data-testid="stTextArea"] [data-baseweb="textarea"] {{
    position: relative;
    border: none !important;
    border-bottom: 1.5px solid #8E95A2 !important;
    border-radius: 0 !important;
    padding: 0 !important;
  }}
  [data-testid="stTextArea"] [data-baseweb="textarea"]::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: -1.5px;
    height: 2.5px;
    background: linear-gradient(90deg, #1E5BB8 0%, #38BDF8 100%);
    transform: scaleX(0);
    transform-origin: left center;
    transition: transform 0.25s ease;
    pointer-events: none;
  }}
  [data-testid="stTextArea"]:focus-within [data-baseweb="textarea"]::after {{
    transform: scaleX(1);
  }}
  [data-testid="stTextArea"] textarea,
  [data-testid="stTextArea"] textarea:focus {{
    background: transparent !important;
    background-color: transparent !important;
    color: {C_NAVY} !important;
    caret-color: {C_NAVY} !important;
    padding: 0.45rem 0 0.25rem 0 !important;
    min-height: 44px !important;
    box-shadow: none !important;
    border: none !important;
    outline: none !important;
  }}
  /* Teacher report student name & number inputs matching input-text-boxes-ux.mov */
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stSelectbox"],
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] {{
    margin-bottom: 0.65rem;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stWidgetLabel"] {{
    color: #8E95A2 !important;
    margin-bottom: 0.1rem !important;
    transition: color 0.2s ease;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stWidgetLabel"] p {{
    color: inherit !important;
    font-size: 0.86rem !important;
    font-weight: 500 !important;
    margin: 0 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stSelectbox"]:focus-within [data-testid="stWidgetLabel"],
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"]:focus-within [data-testid="stWidgetLabel"] {{
    color: #2EA3F2 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stSelectbox"]:focus-within [data-testid="stWidgetLabel"] p,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"]:focus-within [data-testid="stWidgetLabel"] p {{
    font-weight: 600 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] > div,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] [data-baseweb="input"],
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] [data-baseweb="base-input"] {{
    position: relative !important;
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    padding-left: 0 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] > div,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] [data-baseweb="input"] {{
    border-bottom: 1.5px solid #8E95A2 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] > div::after,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] [data-baseweb="input"]::after {{
    content: "";
    position: absolute;
    left: 0;
    right: 0;
    bottom: -1.5px;
    height: 2.5px;
    background: linear-gradient(90deg, #1E5BB8 0%, #38BDF8 100%);
    transform: scaleX(0);
    transform-origin: left center;
    transition: transform 0.25s ease;
    pointer-events: none;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stSelectbox"]:focus-within [data-baseweb="select"] > div::after,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"]:focus-within [data-baseweb="input"]::after {{
    transform: scaleX(1);
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] input,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] input:focus,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] > div > div:first-child {{
    color: {C_NAVY} !important;
    -webkit-text-fill-color: {C_NAVY} !important;
    caret-color: {C_NAVY} !important;
    opacity: 1 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-baseweb="select"] input::placeholder {{
    color: #8E95A2 !important;
    -webkit-text-fill-color: #8E95A2 !important;
    opacity: 1 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] input,
  [data-testid="stVerticalBlock"]:has(> .element-container #teacher-report-student-inputs) [data-testid="stTextInput"] input:disabled {{
    background: transparent !important;
    background-color: transparent !important;
    color: {C_NAVY} !important;
    -webkit-text-fill-color: {C_NAVY} !important;
    padding: 0.35rem 0 0.2rem 0 !important;
    border: none !important;
    box-shadow: none !important;
    opacity: 1 !important;
  }}
  /* Clean white login card matching log-in-function.mov */
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) {{
    background: #FFFFFF;
    border-radius: 18px;
    padding: 2.2rem 2rem 1.8rem 2rem;
    box-shadow: 0 12px 34px rgba(14, 35, 78, 0.12);
    border: 1px solid rgba(14, 35, 78, 0.06);
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] [data-baseweb="input"],
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] [data-baseweb="base-input"] {{
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border-radius: 10px !important;
    border: 1.5px solid #D8DEE9 !important;
    box-shadow: none !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] input {{
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: {C_NAVY} !important;
    caret-color: #ED6A5A !important;
    padding: 0.72rem 0.95rem !important;
    font-size: 0.98rem !important;
    border: none !important;
    box-shadow: none !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] input::placeholder {{
    color: #9AA3B2 !important;
    opacity: 1 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] button {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #5C6B84 !important;
    cursor: pointer !important;
    pointer-events: auto !important;
    min-height: auto !important;
    padding: 0 0.65rem !important;
    z-index: 5 !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] button:hover {{
    color: {C_NAVY} !important;
    background: transparent !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] button svg {{
    fill: currentColor !important;
    color: inherit !important;
    width: 18px !important;
    height: 18px !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {{
    border-color: #3D40E6 !important;
    box-shadow: 0 0 0 2px rgba(61, 64, 230, 0.15) !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stButton"]:first-of-type > button {{
    background: #3D40E6 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    min-height: 48px !important;
    font-weight: 700 !important;
    letter-spacing: 0.04em !important;
    box-shadow: 0 4px 12px rgba(61, 64, 230, 0.28) !important;
    transition: background 0.18s ease, transform 0.15s ease !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stButton"]:first-of-type > button:hover {{
    background: #2F32C8 !important;
    transform: translateY(-1px);
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stButton"]:last-of-type > button {{
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #3D40E6 !important;
    text-decoration: underline !important;
    font-weight: 600 !important;
    min-height: auto !important;
    padding: 0.25rem 0.5rem !important;
  }}
  [data-testid="stVerticalBlock"]:has(> .element-container #login-card-marker) [data-testid="stButton"]:last-of-type > button:hover {{
    color: #ED6A5A !important;
    background: transparent !important;
    transform: none !important;
  }}
  /* Top-left logo pill button: invisible Streamlit button overlaid on .edu-nav-pill-logo */
  [data-testid="stElementContainer"]:has(#logo-home-btn-marker) + [data-testid="stElementContainer"],
  .element-container:has(#logo-home-btn-marker) + .element-container {{
    margin-top: -74px !important;
    height: 58px !important;
    position: relative !important;
    z-index: 10 !important;
    opacity: 0 !important;
  }}
  [data-testid="stElementContainer"]:has(#logo-home-btn-marker) + [data-testid="stElementContainer"] button,
  .element-container:has(#logo-home-btn-marker) + .element-container button {{
    height: 58px !important;
    min-height: 58px !important;
    width: 100% !important;
    border-radius: 999px !important;
    cursor: pointer !important;
  }}
  /* Search bars across all pages matching search-bar-ux.mov */
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="input"],
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="input"] {{
    position: relative !important;
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border: none !important;
    border-radius: 999px !important;
    box-shadow: 0 2px 10px rgba(14, 35, 78, 0.08) !important;
    padding: 0 !important;
    overflow: hidden !important;
    transition: border-radius 0.25s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="input"]::before,
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="input"]::before {{
    content: "" !important;
    position: absolute !important;
    left: 16px !important;
    top: 50% !important;
    transform: translateY(-50%) !important;
    width: 18px !important;
    height: 18px !important;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%239CA3AF' stroke-width='2.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='11' cy='11' r='8'/%3E%3Cpath d='m21 21-4.3-4.3'/%3E%3C/svg%3E") !important;
    background-repeat: no-repeat !important;
    background-size: contain !important;
    pointer-events: none !important;
    z-index: 2 !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="input"]::after,
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="input"]::after {{
    content: "" !important;
    position: absolute !important;
    left: 0 !important;
    right: 0 !important;
    bottom: 0 !important;
    height: 2.5px !important;
    background: #2622E6 !important;
    transform: scaleX(0) !important;
    transform-origin: center !important;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1) !important;
    pointer-events: none !important;
    z-index: 3 !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="input"]:focus-within,
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="input"]:focus-within {{
    border-radius: 0px !important;
    box-shadow: 0 4px 14px rgba(14, 35, 78, 0.1) !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="input"]:focus-within::after,
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="input"]:focus-within::after {{
    transform: scaleX(1) !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] [data-baseweb="base-input"],
  .element-container:has(#search-bar-marker) + .element-container [data-baseweb="base-input"] {{
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    padding: 0 !important;
    width: 100% !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] input,
  .element-container:has(#search-bar-marker) + .element-container input {{
    width: 100% !important;
    min-height: 46px !important;
    height: 46px !important;
    padding: 0 1.2rem 0 2.75rem !important;
    border: none !important;
    border-radius: 0 !important;
    background: transparent !important;
    background-color: transparent !important;
    box-shadow: none !important;
    color: {C_NAVY} !important;
    font-size: 0.96rem !important;
    cursor: text !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] input:focus,
  .element-container:has(#search-bar-marker) + .element-container input:focus {{
    border: none !important;
    box-shadow: none !important;
    background: transparent !important;
    outline: none !important;
  }}
  [data-testid="stElementContainer"]:has(#search-bar-marker) + [data-testid="stElementContainer"] input::placeholder,
  .element-container:has(#search-bar-marker) + .element-container input::placeholder {{
    color: #9CA3AF !important;
    opacity: 1 !important;
  }}
  .st-key-toggle_menu_btn {{ display: flex !important; justify-content: flex-end !important; width: 100%; }}
  .st-key-toggle_menu_btn button {{
    width: 48px !important;
    min-width: 48px !important;
    height: 48px !important;
    min-height: 48px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: #FFFFFF !important;
    color: {C_NAVY} !important;
    border: 1px solid {C_BORDER} !important;
    box-shadow: 0 2px 10px rgba(14,35,78,.08) !important;
    position: relative !important;
    overflow: visible !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    font-size: 0 !important;
    line-height: 1 !important;
    cursor: pointer !important;
  }}
  .st-key-toggle_menu_btn button > div {{ width: 24px !important; height: 24px !important; }}
  .st-key-toggle_menu_btn button > div > p {{
    position: absolute !important;
    left: 50% !important;
    top: 50% !important;
    width: 24px !important;
    height: 3px !important;
    margin: 0 !important;
    padding: 0 !important;
    border-radius: 3px !important;
    background: {C_NAVY} !important;
    color: transparent !important;
    font-size: 0 !important;
    transform: translate(-50%, -50%) scaleX(1) !important;
    transition: opacity .16s ease, transform .24s cubic-bezier(.22,1,.36,1), background-color .16s ease !important;
  }}
  .st-key-toggle_menu_btn button::before,
  .st-key-toggle_menu_btn button::after {{
    content: "" !important;
    position: absolute !important;
    left: 50% !important;
    width: 24px !important;
    height: 3px !important;
    border-radius: 3px !important;
    background: {C_NAVY} !important;
    transform: translateX(-50%) !important;
    transition: top .24s cubic-bezier(.22,1,.36,1), bottom .24s cubic-bezier(.22,1,.36,1), transform .24s cubic-bezier(.22,1,.36,1), background-color .16s ease !important;
  }}
  .st-key-toggle_menu_btn button::before {{ top: 14px !important; }}
  .st-key-toggle_menu_btn button::after {{ bottom: 14px !important; }}
  .stApp:has(#menu-toggle-open-marker) .st-key-toggle_menu_btn button::before {{ top: 22px !important; transform: translateX(-50%) rotate(45deg) !important; }}
  .stApp:has(#menu-toggle-open-marker) .st-key-toggle_menu_btn button::after {{ bottom: 22px !important; transform: translateX(-50%) rotate(-45deg) !important; }}
  .stApp:has(#menu-toggle-open-marker) .st-key-toggle_menu_btn button > div > p {{ opacity: 0 !important; transform: translate(-50%, -50%) scaleX(.2) !important; }}
  .st-key-toggle_menu_btn button:hover {{ background: #FFFFFF !important; border-color: {C_SKY} !important; transform: scale(1.04); }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: .01ms !important; animation-iteration-count: 1 !important; scroll-behavior: auto !important; transition-duration: .01ms !important; }}
  }}
</style>
""", unsafe_allow_html=True)


# ── Session state ─────────────────────────────────────────────────────────────
def _init():
    defaults = dict(
        page="main",
        role=None,
        current_week="10-week",
        viewed_student=None,
        viewed_note=None,
        admin_notes={},
        extra_reports=[],
        dismissed={},
        snoozed={},
        menu_open=False,
        show_student_img=False,
        flag_filter_tier=["High", "Moderate", "Soft"],
        flag_filter_note=False,
    )
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
    qp_page = st.query_params.get("page")
    if qp_page in {"main", "faqs", "admin_login", "teacher_login"}:
        st.session_state.page = qp_page
        st.query_params.clear()


_init()


@st.cache_data
def load_df():
    return engine.load_data()


df = load_df()


def go(page, **kwargs):
    st.session_state.page = page
    for k, v in kwargs.items():
        st.session_state[k] = v
    st.rerun()


def tier_pill(tier: str) -> str:
    label = tier or "Normal"
    bg, fg = TIER_STYLE.get(label, (C_TEAL, "#FFFFFF"))
    return f'<span class="tier-pill" style="background:{bg};color:{fg};">{label}</span>'


def get_flagged(week=None):
    wk = week or st.session_state.current_week
    return engine.evaluate_cohort(df, wk, extra_reports=st.session_state.extra_reports)


def _render_logo_home_pill():
    if LOGO_MAIN_URI:
        st.markdown(
            f'<div class="edu-nav-pill-logo"><img src="{LOGO_MAIN_URI}" alt="EduBaseline" style="height:62px;width:auto;max-width:324px;object-fit:contain;"></div>'
            '<div id="logo-home-btn-marker"></div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f'<div class="edu-nav-pill-logo" style="font-weight:800;color:{C_NAVY};">EduBaseline</div>'
            '<div id="logo-home-btn-marker"></div>',
            unsafe_allow_html=True,
        )
    if st.button("Back to main page", key=f"logo_home_btn_{st.session_state.page}", use_container_width=True, help="Back to main page"):
        st.session_state.menu_open = False
        go("main")


def top_bar(show_search=False, show_menu_btn=False):
    is_landing = st.session_state.page == "main"
    if is_landing:
        c1, c2, c3 = st.columns([1.25, 5.35, 2.4], gap="large")
        with c1:
            _render_logo_home_pill()
        with c2:
            st.markdown("""
            <div class="edu-nav-track">
              <a class="edu-nav-active" href="#top-hook">About</a>
              <a class="edu-nav-item" href="?page=faqs" target="_self">FAQs</a>
              <a class="edu-nav-item" href="#demo-section">Demo</a>
            </div>
            """, unsafe_allow_html=True)
        with c3:
            if st.button("Log in →", key="top_login_jump"):
                go("admin_login")
        return

    c1, c2, c3, c4 = st.columns([1.8, 4.6, 1.4, 1.3])
    with c1:
        _render_logo_home_pill()
    with c2:
        if show_search:
            st.markdown('<div id="search-bar-marker"></div>', unsafe_allow_html=True)
            q = st.text_input(
                "Search",
                placeholder="Search by name or student # (e.g. STU0012030)",
                label_visibility="collapsed",
                key=f"search_{st.session_state.page}",
            )
            if q and q.strip():
                q_clean = q.strip()
                q_upper = q_clean.upper()
                q_lower = q_clean.lower()
                matched_sid = None
                if q_upper in df["student_id"].values:
                    matched_sid = q_upper
                else:
                    for cand_sid, cand_name in STUDENT_FAKE_NAMES.items():
                        if q_lower in cand_name.lower() and cand_sid in df["student_id"].values:
                            matched_sid = cand_sid
                            break
                if matched_sid:
                    go("student_profile", viewed_student=matched_sid)
                else:
                    st.caption(f"No student matching '{q_clean}'")
        else:
            about_cls = "edu-nav-item" if st.session_state.page == "faqs" else "edu-nav-active"
            faqs_cls = "edu-nav-active" if st.session_state.page == "faqs" else "edu-nav-item"
            st.markdown(f"""
            <div class="edu-nav-track">
              <a class="{about_cls}" href="?page=main#top-hook" target="_self">About</a>
              <a class="{faqs_cls}" href="?page=faqs" target="_self">FAQs</a>
              <a class="edu-nav-item" href="?page=main#demo-section" target="_self">Demo</a>
            </div>
            """, unsafe_allow_html=True)
    with c3:
        st.markdown('<div style="padding-top:6px;text-align:center;"><span class="demo-badge">Synthetic demo data</span></div>', unsafe_allow_html=True)
    with c4:
        if show_menu_btn and st.session_state.role in {"admin", "teacher"}:
            if st.session_state.menu_open:
                st.markdown('<span id="menu-toggle-open-marker" style="display:none"></span>', unsafe_allow_html=True)
            if st.button("Menu", key="toggle_menu_btn", use_container_width=False, help="Toggle menu"):
                st.session_state.menu_open = not st.session_state.menu_open
                st.rerun()
        elif st.session_state.role:
            if st.button("Log Out", key="logout_btn", use_container_width=True):
                st.session_state.role = None
                st.session_state.menu_open = False
                go("main")
        elif st.session_state.page == "main":
            if st.button("Log in", key="top_login_jump", use_container_width=True):
                go("admin_login")

    st.markdown('<hr class="edu-divider">', unsafe_allow_html=True)


def week_scrubber(key_suffix: str):
    w_idx = WEEKS.index(st.session_state.current_week)
    c1, c2 = st.columns([1.4, 5])
    with c1:
        st.markdown(f"<div style='padding-top:8px;font-weight:700;color:{C_NAVY}'>Active Week:</div>", unsafe_allow_html=True)
    with c2:
        chosen = st.select_slider("Week", options=WEEKS, value=WEEKS[w_idx], label_visibility="collapsed", key=f"wk_{key_suffix}")
        if chosen != st.session_state.current_week:
            st.session_state.current_week = chosen
            st.rerun()


def render_footer(org_text="School / org info — Synthetic Demo"):
    st.markdown(f"""
    <div id="contact-footer"></div>
    <div class="edu-footer">
      <div><strong>made by:</strong> Reese Frondorf &nbsp;·&nbsp; <strong>EduBaseline</strong></div>
      <div>{org_text}</div>
    </div>
    """, unsafe_allow_html=True)


def admin_drawer_panel():
    """Expandable role-aware navigation drawer for admins and teachers."""
    role = st.session_state.role
    with st.container(key="role_drawer", border=True):
        st.markdown(f"""
        <div class="role-drawer-heading">
          <div style="font-weight:800;font-size:1rem;margin-bottom:0.2rem;color:{C_NAVY};">Open Menu</div>
          <div style="font-size:0.78rem;opacity:0.82;color:{C_NAVY};">{('Administrator' if role == 'admin' else 'Teacher')} Navigation</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("×", key="role_drawer_close", help="Close navigation menu"):
            st.session_state.menu_open = False
            st.rerun()

        if role == "admin":
            with st.expander("01  Flags", expanded=False):
                flag_links = [
                    ("High / urgent", "High", False),
                    ("Mid", "Moderate", False),
                    ("Watch", "Soft", False),
                    ("With teacher note", ["High", "Moderate", "Soft"], True),
                ]
                for label, tier, has_note in flag_links:
                    if st.button(label, key=f"drawer_flag_{label.lower().replace(' ', '_').replace('/', '')}", use_container_width=True):
                        st.session_state.flag_filter_tier = [tier] if isinstance(tier, str) else tier
                        st.session_state.flag_filter_note = has_note
                        st.session_state.menu_open = False
                        go("admin_flags")
        else:
            with st.expander("01  Reports", expanded=False):
                if st.button("Submit an observation", key="drawer_teacher_report", use_container_width=True):
                    st.session_state.menu_open = False
                    go("teacher_report_form")
                if st.button("Teacher dashboard", key="drawer_teacher_home", use_container_width=True):
                    st.session_state.menu_open = False
                    go("teacher_dashboard")

        with st.expander("02  Resources", expanded=False):
            if st.button("Helplines", key="drawer_resource_helplines", use_container_width=True):
                st.session_state.menu_open = False
                go("helplines")
            if st.button("Studies", key="drawer_resource_studies", use_container_width=True):
                st.session_state.menu_open = False
                go("menu_placeholder", menu_destination="Research studies")

        with st.expander("03  About", expanded=False):
            for label, target in (("About / Main site", "main"), ("FAQs", "faqs"), ("The Story behind EduBaseline", "story_placeholder")):
                if st.button(label, key=f"drawer_about_{target}", use_container_width=True):
                    st.session_state.menu_open = False
                    go(target)

        with st.expander("04  Messages", expanded=False):
            if st.button("With teachers", key="drawer_messages_teachers", use_container_width=True):
                st.session_state.menu_open = False
                go("menu_placeholder", menu_destination="Teacher messages")
            if st.button("With parents · manual only", key="drawer_messages_parents", use_container_width=True):
                st.session_state.menu_open = False
                go("menu_placeholder", menu_destination="Parent messages")

        if st.button("Log Out → Main", key="drw_logout", use_container_width=True):
            st.session_state.role = None
            st.session_state.menu_open = False
            go("main")


# ── PAGE 1: Main Site Page (matching video-references/site-main-page.mov) ──────
def page_main():
    top_bar()

    logo_html = (
        f'<img src="{LOGO_MAIN_WHITE_URI}" alt="EduBaseline" style="max-width:44vw;width:100%;object-fit:contain;">'
        if LOGO_MAIN_WHITE_URI else f"<h1 style='color:{C_PEACH}'>EDU BASELINE</h1>"
    )
    mark_html = (
        f'<img src="{LOGO_MARK_URI}" alt="EDU" style="height:clamp(420px,63vh,1150px);object-fit:contain;">'
        if LOGO_MARK_URI else ""
    )
    portrait_html = (
        f'<img class="story-portrait" src="{PORTRAIT_URI}" alt="Reese, the creator of EduBaseline">'
        if PORTRAIT_URI else ""
    )
    closing_logo = (
        f'<img src="{LOGO_MAIN_URI}" alt="EduBaseline" style="max-width:44vw;width:100%;object-fit:contain;">'
        if LOGO_MAIN_URI else "<h2>EDU BASELINE</h2>"
    )
    st.markdown(f"""
    <div class="landing-scroll-track">
      <span id="top-hook" class="landing-marker" style="top:0"></span>
      <span id="welcome-section" class="landing-marker" style="top:100svh"></span>
      <span id="demo-section" class="landing-marker" style="top:245svh"></span>
      <span id="home-menu" class="landing-marker" style="top:525svh"></span>
      <div class="landing-sticky-stage">
        <div class="hero-transition-circle" aria-hidden="true"></div>
        <section class="landing-scene scene-hero hero-gradient-box">
          <div class="hero-mono-q">What if measuring students’ wellbeing was measured by their own individual baselines, not by the crowd’s?</div>
          <a href="#welcome-section" class="hero-arrow-btn anim-bounce">↓</a>
        </section>
        <section class="landing-scene scene-welcome navy-welcome-box">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:2rem;">
            <div style="flex:1;min-width:260px;text-align:center;">
              <div class="welcome-spaced">Welcome to</div>
              {logo_html}
            </div>
            <div style="flex:1.25;min-width:280px;">
              <div class="mono-bullet">&gt; Measures students against their own historical data</div>
              <div class="mono-bullet">&gt; Keeps student data private</div>
              <div class="mono-bullet">&gt; Quick teacher reports that fit easily into busy school days</div>
              <a class="welcome-demo-btn" href="#demo-section">Request a Demo</a>
            </div>
          </div>
        </section>
        <section class="landing-scene scene-numbers sky-numbers-box">
          <div class="stats-heading">
            <div style="font-family:'Space Mono',monospace;letter-spacing:0.25em;font-size:clamp(1.7rem,2.2vw,2.2rem);font-weight:700;color:{C_NAVY};">BASELINE</div>
            <div style="font-family:'Space Mono',monospace;font-size:clamp(1.15rem,1.4vw,1.4rem);font-weight:600;color:{C_NAVY};margin-top:0.25rem;">by the numbers</div>
            <div class="stats-disclaimer">Fabricated numbers for demo purposes.</div>
          </div>
          <div class="peach-arch">
            <div class="number-metric metric-schools"><div class="arch-big-num">104</div><div class="arch-sub">Schools</div></div>
            <div class="number-metric metric-students"><div class="arch-big-num">150k</div><div class="arch-sub">Students</div></div>
          </div>
        </section>
        <section class="landing-scene scene-story story-gradient-box">
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:2.5rem;">
            <div class="story-mark" style="flex:0 0 auto;">{mark_html}</div>
            <div class="story-copy" style="flex:1;min-width:260px;">
              <div style="font-family:'Space Mono',monospace;font-size:clamp(3rem,5vw,6rem);font-weight:700;letter-spacing:0.12em;color:{C_NAVY};margin-bottom:1.4rem;">Hi! I’m Reese</div>
              <div style="font-family:'Space Mono',monospace;font-size:clamp(1.3rem,1.8vw,2.2rem);font-weight:700;letter-spacing:0.06em;color:{C_NAVY};max-width:1000px;line-height:1.7;">I got the idea for EduBaseline because I saw too many students struggling silently, and I wanted to help change that.</div>
              <a class="story-cta" href="#home-menu">Read the Story →</a>
            </div>
            {portrait_html}
          </div>
        </section>
        <section class="landing-scene scene-closing closing-gradient-box">
          <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:2rem;">
            <div style="flex:1;min-width:240px;">{closing_logo}</div>
            <div class="closing-navy-card" style="min-width:220px;">
              <a class="closing-active-pill" href="#top-hook" style="color:#0E234E;text-decoration:none;">About</a>
              <a class="closing-menu-link" href="?page=faqs" target="_self">FAQs</a>
              <a class="closing-menu-link" href="#demo-section">Demo</a>
              <a class="closing-menu-link" href="#contact-footer">Contact</a>
            </div>
          </div>
        </section>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div id="home-faqs"></div>', unsafe_allow_html=True)
    with st.expander("FAQs →"):
        st.write("**How does flagging work?** Each student's Weeks 1–4 establishes their own baseline; sustained shifts fire plain-language check-in flags.")
        st.write("**What remains school's responsibility?** Every human check-in, conversation, and support decision.")
        st.write("**Demo data note:** All student data in this demo is synthetic and fictional. No real student records were used.")
        if st.button("View full FAQ page →", key="home_faqs_btn"):
            go("faqs")


# ── PAGE 2 & 3: Login Pages ───────────────────────────────────────────────────
def _login_card(role_label: str, id_label: str, target_role: str, target_page: str, switch_label: str, switch_page: str):
    top_bar()
    st.markdown("<div style='height:2.8rem'></div>", unsafe_allow_html=True)
    _, col, _ = st.columns([1.35, 1.9, 1.35])
    with col:
        st.markdown('<div id="login-card-marker"></div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div style="text-align:center;margin-bottom:1.1rem;">
          <h2 style="margin:0 0 0.3rem 0;font-size:1.55rem;font-weight:800;color:{C_NAVY};">Sign in as {role_label}</h2>
          <p style="color:#6B7280;font-size:0.84rem;margin:0;">
            Demo mode: enter any ID/password or leave blank.
          </p>
        </div>
        """, unsafe_allow_html=True)

        st.text_input(
            id_label,
            key=f"{target_role}_id_input",
            placeholder=f"Enter {id_label.lower()}",
            label_visibility="collapsed",
        )
        st.text_input(
            "Password",
            type="password",
            key=f"{target_role}_pw_input",
            placeholder="Enter password",
            label_visibility="collapsed",
        )

        st.markdown("<div style='height:0.35rem'></div>", unsafe_allow_html=True)
        if st.button("LOG IN →", use_container_width=True, key=f"{target_role}_submit_login"):
            st.session_state.role = target_role
            go(target_page)

        if st.button(switch_label, use_container_width=True, key=f"{target_role}_switch_btn"):
            go(switch_page)

    st.markdown("<div style='height:3.2rem'></div>", unsafe_allow_html=True)
    render_footer()


def page_admin_login():
    _login_card("Administrator", "Email or Admin ID", "admin", "admin_home", "Teacher? Log in here →", "teacher_login")


def page_teacher_login():
    _login_card("Teacher", "Email or Teacher ID", "teacher", "teacher_dashboard", "Administrator? Log in here →", "admin_login")


# ── PAGE 4: Administrator Home Page ───────────────────────────────────────────
def page_admin_home():
    top_bar(show_search=True, show_menu_btn=True)
    week_scrubber("admin_home")

    main_col = st.container()

    with main_col:
        flagged, _, _ = get_flagged()
        total = len(df["student_id"].unique())
        pct = round(len(flagged) / total * 100) if total else 0

        st.markdown(f"""
        <div class="edu-hero-banner">
          <div style="display:flex;align-items:center;gap:1.5rem;">
            <div class="edu-stat-ring">{pct}%</div>
            <div>
              <div style="font-size:1.25rem;font-weight:700;">Percent of students ID'd as struggling</div>
              <div style="font-size:0.9rem;opacity:0.85;margin-top:4px;">
                {len(flagged)} of {total} students flagged at {st.session_state.current_week}
              </div>
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("view flags →", key="home_view_flags"):
            st.session_state.flag_filter_tier = ["High", "Moderate", "Soft"]
            st.session_state.flag_filter_note = False
            go("admin_flags")

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown('<div class="edu-card"><h3 style="margin-top:0;">FAQs</h3>', unsafe_allow_html=True)
            with st.expander("How flagging works →"):
                st.write("Learns each student's Weeks 1–4 baseline and flags sustained deviations in grades, attendance, or teacher reports.")
            with st.expander("What remains school's responsibility? →"):
                st.write("All check-ins, outreach, and support plans remain 100% human-led.")
            with st.expander("How student data is protected →"):
                st.write("AI logic sees pseudonymous student IDs only—no names or demographics.")
            if st.button("View all FAQs →", key="admin_home_faqs_btn"):
                go("faqs")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_r:
            with st.expander("resources →", expanded=False):
                st.write("School counselor helplines & early-warning research summaries (Cortes 2025, Marshall 2024, Xia & Chen 2026).")
                if st.button("View Helplines →", key="admin_home_helplines_btn"):
                    go("helplines")
            st.markdown(f"""
            <div class="edu-card">
              <h3 style="margin-top:0;">Messages</h3>
              <div style="padding:0.5rem 0;border-bottom:1px solid {C_BORDER};font-size:0.9rem;">
                <strong>Staff Thread:</strong> Week 10 check-in coordination
              </div>
              <div style="padding:0.5rem 0;font-size:0.85rem;color:#5C6B84;">
                Staff-to-staff only. No automated student or parent contact.
              </div>
            </div>
            """, unsafe_allow_html=True)

    render_footer()


# ── PAGE 5: Administrator View of Flags ───────────────────────────────────────
def page_admin_flags():
    top_bar(show_search=True, show_menu_btn=True)
    week_scrubber("admin_flags")

    content_col = st.container()

    with content_col:
        flagged, recovered, _ = get_flagged()
        filter_col, table_col = st.columns([1.25, 3.5])

        with filter_col:
            with st.container(key="flags_filter_card"):
                st.markdown('<div class="edu-card flags-filter-heading"><h4 style="margin-top:0;">Filter Options</h4></div>', unsafe_allow_html=True)
                f_high = st.checkbox("High / Urgent", value="High" in st.session_state.flag_filter_tier, key="flt_h")
                f_mod  = st.checkbox("Moderate", value="Moderate" in st.session_state.flag_filter_tier, key="flt_m")
                f_soft = st.checkbox("Soft / Watch", value="Soft" in st.session_state.flag_filter_tier, key="flt_s")
                f_sf   = st.checkbox("Support Floor", value="Support Floor" in st.session_state.flag_filter_tier, key="flt_sf")
                only_note = st.checkbox("Has teacher note", value=st.session_state.flag_filter_note, key="flt_note")
                show_resolved = st.checkbox("Show resolved / recovered", value=False, key="flt_res")
                if st.button("← Admin Home", key="flags_back_home", use_container_width=True):
                    go("admin_home")

        selected_tiers = []
        if f_high: selected_tiers.append("High")
        if f_mod:  selected_tiers.append("Moderate")
        if f_soft: selected_tiers.append("Soft")
        if f_sf:   selected_tiers.append("Support Floor")
        st.session_state.flag_filter_tier = selected_tiers
        st.session_state.flag_filter_note = only_note

        rows = list(flagged) + (list(recovered) if show_resolved else [])

        def _matches(r):
            tier = r.get("tier") or r.get("status")
            sf = r.get("support_floor", False)
            is_done = st.session_state.dismissed.get(r["student_id"], False)
            if not show_resolved and is_done:
                return False
            tier_ok = (tier in selected_tiers) or (sf and "Support Floor" in selected_tiers) or (show_resolved and r.get("recovered"))
            note_ok = (not only_note) or (r.get("active_report_value", 0) >= 1)
            return tier_ok and note_ok

        filtered = [r for r in rows if _matches(r)]

        with table_col:
            st.markdown(f'<div class="edu-card"><h3 style="margin-top:0;">Check-In Priority Queue ({len(filtered)})</h3>', unsafe_allow_html=True)
            if not filtered:
                st.info("No students match the selected filters.")
            else:
                for r in filtered:
                    sid = r["student_id"]
                    tier = r.get("tier") or r.get("status", "Normal")
                    sf_badge = '<span class="sf-pill">Support Floor</span>' if r.get("support_floor") else ""
                    reason_txt = r["reasons"][0] if r["reasons"] else "Recovered within baseline"
                    has_note = "✓" if r.get("active_report_value", 0) >= 1 else "—"
                    c1, c2, c3, c4 = st.columns([1.6, 4.4, 1.1, 1.1])
                    with c1:
                        st.markdown(
                            f"<div style='padding-top:4px;font-weight:700;'>{student_display_name(sid)}</div>"
                            f"<div style='font-size:0.78rem;color:#5C6B84;'>{sid}</div>",
                            unsafe_allow_html=True,
                        )
                    with c2:
                        st.markdown(f"<div style='padding-top:4px;'>{tier_pill(tier)}{sf_badge}<br><span style='font-size:0.84rem;color:#475569'>{reason_txt}</span></div>", unsafe_allow_html=True)
                    with c3:
                        st.markdown(f"<div style='padding-top:8px;text-align:center;font-weight:700;'>{has_note}</div>", unsafe_allow_html=True)
                    with c4:
                        if st.button("view →", key=f"view_{sid}"):
                            go("student_profile", viewed_student=sid)
            st.markdown("</div>", unsafe_allow_html=True)

    render_footer()


# ── PAGE 6: Administrator View of Student Profile ─────────────────────────────
def page_student_profile():
    top_bar(show_search=True, show_menu_btn=True)
    week_scrubber("student_prof")

    sid = st.session_state.get("viewed_student")
    if not sid or sid not in df["student_id"].values:
        st.warning("No student selected.")
        if st.button("← Back to Flags"):
            go("admin_flags")
        return

    _, _, details = get_flagged()
    r = details.get(sid, {})
    tier = r.get("tier") or r.get("status", "Normal")
    baseline_grade = r.get("baseline_grade")
    baseline_absent = r.get("baseline_absent")

    sf_badge = '<span class="sf-pill">Support Floor</span>' if r.get("support_floor") else ""
    st.markdown(f"""
    <div class="edu-card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:1rem;">
        <div>
          <div style="font-size:0.78rem;color:#5C6B84;font-weight:700;">DEMO STUDENT PROFILE · {sid}</div>
          <h2 style="margin:0.15rem 0;">{student_display_name(sid)}</h2>
          <div>Status: {tier_pill(tier)}{sf_badge}</div>
        </div>
        <div style="text-align:right;font-size:0.9rem;color:{C_NAVY};">
          <div><strong>Weeks 1–4 Grade Baseline:</strong> {f'{baseline_grade:.1f}' if baseline_grade is not None else '—'}</div>
          <div><strong>Weeks 1–4 Absent Baseline:</strong> {f'{baseline_absent:.2f} days/wk' if baseline_absent is not None else '—'}</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("← Back to Flags", key="prof_back_flags"):
        go("admin_flags")

    if r.get("reasons"):
        st.markdown('<div class="edu-card-warm"><strong>Active Flag Reasons:</strong><ul style="margin:0.3rem 0 0 1.2rem;">' +
                    "".join(f"<li>{rs}</li>" for rs in r["reasons"]) + "</ul></div>", unsafe_allow_html=True)

    st.markdown('<div class="edu-card"><h3 style="margin-top:0;">Performance</h3>', unsafe_allow_html=True)
    w_int = int(st.session_state.current_week.split("-")[0])
    srows = df[(df["student_id"] == sid) & (df["week_int"] <= w_int)].sort_values("week_int")

    # Collect all teacher notes (CSV + live session)
    all_notes = []
    for _, nrow in srows[srows["teacher_report"] == 1].iterrows():
        all_notes.append({
            "student_id": sid,
            "week": nrow["week"],
            "week_int": int(nrow["week_int"]),
            "report_buttons": nrow["report_buttons"],
            "report_value": int(nrow["report_value"]),
            "written_notes": "",
        })
    for rep in st.session_state.extra_reports:
        if rep.get("student_id") == sid:
            rep_w = int(str(rep.get("week", "10-week")).split("-")[0])
            if rep_w <= w_int:
                all_notes.append({**rep, "week_int": rep_w})

    chart_col, toggle_col = st.columns([4.2, 1.1])
    with toggle_col:
        st.markdown("**Display:**")
        show_gpa   = st.checkbox("GPA / Grade %", value=True, key="chk_gpa")
        show_att   = st.checkbox("Attendance", value=True, key="chk_att")
        show_notes = st.checkbox("Teacher notes", value=True, key="chk_notes")

    with chart_col:
        records = []
        for _, row in srows.iterrows():
            records.append({
                "Week": row["week"],
                "WeekNum": int(row["week_int"]),
                "Grade": float(row["grade"]),
                "GradeBaseline": float(baseline_grade) if baseline_grade is not None else None,
                "DaysAbsent": int(row["days_absent"]),
                "AbsentBaseline": float(baseline_absent) if baseline_absent is not None else None,
            })

        note_points = []
        grade_by_wk = {int(row["week_int"]): float(row["grade"]) for _, row in srows.iterrows()}
        for n in all_notes:
            wk_num = n["week_int"]
            preview_txt = n.get("written_notes") or n.get("report_buttons") or "Teacher report"
            note_points.append({
                "Week": n["week"],
                "GradeY": grade_by_wk.get(wk_num, 50.0),
                "NoteLabel": "!",
                "NotePreview": f"{n['week']}: {preview_txt} ({n.get('report_value', 0)} pts)",
            })

        layers = []
        if show_att:
            layers.append({
                "mark": {"type": "line", "point": True, "strokeWidth": 2.5, "color": C_CORAL},
                "encoding": {
                    "x": {"field": "Week", "type": "ordinal", "sort": None, "axis": {"title": "Week #"}},
                    "y": {"field": "DaysAbsent", "type": "quantitative", "scale": {"domain": [0, 5]},
                          "axis": {"title": "Days Absent", "orient": "left", "titleColor": C_CORAL}},
                    "tooltip": [{"field": "Week"}, {"field": "DaysAbsent", "title": "Days Absent"}],
                },
            })
            if baseline_absent is not None:
                layers.append({
                    "mark": {"type": "line", "strokeDash": [5, 5], "strokeWidth": 1.6, "color": C_HONEY},
                    "encoding": {
                        "x": {"field": "Week", "type": "ordinal", "sort": None},
                        "y": {"field": "AbsentBaseline", "type": "quantitative", "scale": {"domain": [0, 5]}, "axis": None},
                    },
                })
        if show_gpa:
            layers.append({
                "mark": {"type": "line", "point": True, "strokeWidth": 2.8, "color": C_NAVY},
                "encoding": {
                    "x": {"field": "Week", "type": "ordinal", "sort": None, "axis": {"title": "Week #"}},
                    "y": {"field": "Grade", "type": "quantitative", "scale": {"domain": [0, 105]},
                          "axis": {"title": "Grade %", "orient": "right", "titleColor": C_NAVY}},
                    "tooltip": [{"field": "Week"}, {"field": "Grade", "title": "Grade %"}],
                },
            })
            if baseline_grade is not None:
                layers.append({
                    "mark": {"type": "line", "strokeDash": [5, 5], "strokeWidth": 1.6, "color": C_TEAL},
                    "encoding": {
                        "x": {"field": "Week", "type": "ordinal", "sort": None},
                        "y": {"field": "GradeBaseline", "type": "quantitative", "scale": {"domain": [0, 105]}, "axis": None},
                    },
                })
        if show_notes and note_points:
            layers.append({
                "data": {"values": note_points},
                "mark": {"type": "point", "size": 320, "filled": True, "fill": C_WHITE, "stroke": C_NAVY, "strokeWidth": 2.2},
                "encoding": {
                    "x": {"field": "Week", "type": "ordinal", "sort": None},
                    "y": {"field": "GradeY", "type": "quantitative", "scale": {"domain": [0, 105]}, "axis": None},
                    "tooltip": [{"field": "NotePreview", "title": "Teacher Note"}],
                },
            })
            layers.append({
                "data": {"values": note_points},
                "mark": {"type": "text", "fontWeight": "bold", "fontSize": 13, "color": C_NAVY},
                "encoding": {
                    "x": {"field": "Week", "type": "ordinal", "sort": None},
                    "y": {"field": "GradeY", "type": "quantitative", "scale": {"domain": [0, 105]}, "axis": None},
                    "text": {"field": "NoteLabel"},
                    "tooltip": [{"field": "NotePreview", "title": "Teacher Note"}],
                },
            })

        if layers:
            spec = {
                "data": {"values": records},
                "layer": layers,
                "resolve": {"scale": {"y": "independent"}},
                "height": 290,
                "background": "transparent",
                "config": {
                    "view": {"stroke": "transparent"},
                    "axis": {
                        "labelColor": C_NAVY,
                        "titleColor": C_NAVY,
                        "gridColor": "#E2E8F0",
                        "domainColor": "#CBD5E1",
                        "tickColor": "#CBD5E1",
                    },
                    "legend": {"labelColor": C_NAVY, "titleColor": C_NAVY},
                },
            }
            st.vega_lite_chart(spec, use_container_width=True, theme=None)
        else:
            st.info("Select at least one data series on the right to display the graph.")

    # Interactive timeline (!) hover strip + click-to-open full note
    if show_notes and all_notes:
        st.markdown("**Teacher Notes on Timeline** *(hover ! to preview, click below to open full note)*:")
        cols = st.columns(min(len(all_notes), 4))
        for idx, n in enumerate(all_notes):
            preview = n.get("written_notes") or n.get("report_buttons") or "Teacher note"
            if len(preview) > 42:
                preview = preview[:39] + "..."
            with cols[idx % len(cols)]:
                st.markdown(f"""
                <div class="note-marker-wrap" style="margin-bottom:0.4rem;">
                  <div class="note-tooltip-bubble">{n['week']} · {preview}</div>
                  <div class="note-bang-circle">!</div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"Open {n['week']} ({n.get('report_value', 0)} pts)", key=f"note_mkr_{sid}_{idx}"):
                    go("teacher_note_detail", viewed_note=n)
    st.markdown("</div>", unsafe_allow_html=True)

    h_col, a_col = st.columns(2)
    with h_col:
        st.markdown('<div class="edu-card"><h3 style="margin-top:0;">Flag History</h3>', unsafe_allow_html=True)
        hist = r.get("flag_history", [])
        if hist:
            rows_html = ""
            for h in hist:
                res_txt = "Y" if h.get("resolved") else "N"
                rows_html += (
                    f"<tr style='border-bottom:1px solid {C_BORDER};'>"
                    f"<td style='padding:0.55rem 0.6rem;'>{tier_pill(h.get('tier', ''))}</td>"
                    f"<td style='padding:0.55rem 0.6rem;font-weight:600;color:{C_NAVY};'>{h.get('week', '')}</td>"
                    f"<td style='padding:0.55rem 0.6rem;font-weight:700;color:{C_NAVY};'>{res_txt}</td>"
                    f"</tr>"
                )
            st.markdown(
                f"""
                <table style="width:100%;border-collapse:collapse;background:transparent;color:{C_NAVY};font-size:0.95rem;">
                  <thead>
                    <tr style="border-bottom:2px solid {C_BORDER};text-align:left;color:#5C6B84;font-size:0.82rem;text-transform:uppercase;letter-spacing:0.04em;">
                      <th style="padding:0.5rem 0.6rem;">Flag type</th>
                      <th style="padding:0.5rem 0.6rem;">Week</th>
                      <th style="padding:0.5rem 0.6rem;">Resolved?</th>
                    </tr>
                  </thead>
                  <tbody>{rows_html}</tbody>
                </table>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.caption("No prior flag history.")
        st.markdown("</div>", unsafe_allow_html=True)

    with a_col:
        st.markdown('<div class="edu-card"><h3 style="margin-top:0;">Notes & Check-In Actions</h3>', unsafe_allow_html=True)
        admin_notes = st.session_state.admin_notes.setdefault(sid, [])
        ac1, ac2, ac3 = st.columns(3)
        if ac1.button("Checked in", key=f"ci_{sid}", use_container_width=True):
            admin_notes.append({"action": "Checked in", "note": "", "week": st.session_state.current_week})
            st.success("Marked as checked in.")
        if ac2.button("Snooze", key=f"snz_{sid}", use_container_width=True):
            admin_notes.append({"action": "Snoozed", "note": "", "week": st.session_state.current_week})
            st.session_state.snoozed[sid] = True
            st.info("Snoozed.")
        if ac3.button("Dismiss", key=f"dsm_{sid}", use_container_width=True):
            admin_notes.append({"action": "Dismissed", "note": st.session_state.get(f"add_note_{sid}", ""), "week": st.session_state.current_week})
            st.session_state.dismissed[sid] = True
            st.success("Dismissed.")

        new_note = st.text_area("write notes", key=f"add_note_{sid}", placeholder=" ", height=68)
        if st.button("Save Note", key=f"save_n_{sid}"):
            if new_note.strip():
                admin_notes.append({"action": "Note", "note": new_note.strip(), "week": st.session_state.current_week})
                st.success("Note saved.")

        if admin_notes:
            for entry in admin_notes:
                st.caption(f"• [{entry['week']}] **{entry['action']}** {entry['note']}")
        st.markdown("</div>", unsafe_allow_html=True)

    render_footer()


# ── PAGE 7: Administrator Expanded View of Teacher Note ───────────────────────
def page_teacher_note_detail():
    top_bar(show_search=True, show_menu_btn=True)
    note = st.session_state.get("viewed_note") or {}
    if not note:
        st.warning("No note selected.")
        if st.button("← Back to Flags"):
            go("admin_flags")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="edu-card"><div style="font-size:0.78rem;color:#5C6B84;font-weight:700;">TEACHER INFO</div><strong>Teacher (Demo)</strong><br>ID: TCHR-DEMO</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="edu-card" style="text-align:center;"><div style="font-size:0.78rem;color:#5C6B84;font-weight:700;">DATE / WEEK</div><strong style="font-size:1.15rem;">{note.get("week", "—")}</strong></div>', unsafe_allow_html=True)
    with c3:
        rep_sid = note.get("student_id", "—")
        st.markdown(
            f'<div class="edu-card"><div style="font-size:0.78rem;color:#5C6B84;font-weight:700;">REPORTED STUDENT</div>'
            f'<strong>{student_display_name(rep_sid)}</strong>'
            f'<div style="font-size:0.82rem;color:#5C6B84;">{rep_sid}</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("view student →", key="note_back_student", use_container_width=True):
            go("student_profile", viewed_student=note.get("student_id"))

    btns_raw = note.get("report_buttons", "")
    pts = note.get("report_value", 0)
    pills_html = ""
    if btns_raw:
        for b in [x.strip() for x in btns_raw.split(";") if x.strip()]:
            bpts = BUTTON_POINTS.get(b, 0)
            bg = C_CORAL if bpts >= 5 else (C_HONEY if bpts == 2 else C_NAVY)
            fg = "#1D2433" if bpts == 2 else "#FFFFFF"
            pills_html += f'<span class="tier-pill" style="background:{bg};color:{fg};margin:3px;">{b} ({bpts} pts)</span>'

    written = note.get("written_notes", "") or "(No additional written note provided.)"
    st.markdown(f"""
    <div class="edu-card">
      <h4 style="margin-top:0;">Button issues:</h4>
      <div style="margin-bottom:0.8rem;">{pills_html or '<em>None</em>'}</div>
      <div style="font-weight:700;margin-bottom:1rem;">Total Points: {pts}</div>
      <h4>Written notes:</h4>
      <div style="background:#F7FAFD;border:1px solid {C_BORDER};border-radius:10px;padding:0.9rem;color:{C_NAVY};">
        {written}
      </div>
    </div>
    """, unsafe_allow_html=True)

    render_footer()


# ── PAGE 8: Teacher Dashboard View ────────────────────────────────────────────
def page_teacher_dashboard():
    top_bar(show_search=False, show_menu_btn=True)
    content_col = st.container()

    with content_col:
        week_scrubber("teacher_dash")
        st.markdown("""
        <div class="edu-hero-banner">
          <div>
            <h2 style="color:#FFFFFF;margin:0 0 0.25rem 0;">Hi There!</h2>
            <div style="opacity:0.88;">Submit a 30-second observable behavior report for any student who may need a check-in.</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("submit a form →", key="t_submit_cta"):
            go("teacher_report_form")

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)
        col_l, col_r = st.columns(2)
        with col_l:
            st.markdown('<div class="edu-card"><h3 style="margin-top:0;">FAQs</h3>', unsafe_allow_html=True)
            with st.expander("How flagging works →"):
                st.write("Students are measured against their own Weeks 1–4 baseline. Teacher observations add human context.")
            with st.expander("What remains school's responsibility? →"):
                st.write("All follow-up conversations and care decisions stay with school staff.")
            with st.expander("How student data is protected →"):
                st.write("Only pseudonymous IDs are used in the AI layer; reports are visible only to authorized staff.")
            if st.button("View all FAQs →", key="teacher_dash_faqs_btn"):
                go("faqs")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_r:
            st.markdown(f"""
            <div class="edu-card">
              <h3 style="margin-top:0;">Messages</h3>
              <div style="padding:0.5rem 0;border-bottom:1px solid {C_BORDER};font-size:0.9rem;">
                <strong>Counseling Team:</strong> Thank you for submitting Week 07 observations.
              </div>
              <div style="padding-top:0.5rem;font-size:0.85rem;color:#5C6B84;">
                Staff-to-staff only · {len(st.session_state.extra_reports)} live report(s) submitted this session.
              </div>
            </div>
            """, unsafe_allow_html=True)

    render_footer()


# ── PAGE 9: Teacher Report Form ───────────────────────────────────────────────
def page_teacher_report_form():
    top_bar(show_search=False)
    week_scrubber("teacher_form")

    st.markdown('<div class="edu-card"><h2 style="margin-top:0;">Submit a Quick Check-In Report</h2>', unsafe_allow_html=True)

    c_img, c_sel = st.columns([1.2, 3.2])
    with c_img:
        if st.button("Display Student image" if not st.session_state.show_student_img else "Hide Student image", key="toggle_stu_img"):
            st.session_state.show_student_img = not st.session_state.show_student_img
        if st.session_state.show_student_img:
            st.markdown(f"<div style='width:84px;height:84px;border-radius:50%;background:{C_PEACH};border:2px solid {C_NAVY};display:flex;align-items:center;justify-content:center;font-weight:700;margin-top:6px;'>ID Photo</div>", unsafe_allow_html=True)
        else:
            st.caption("Photo hidden by default for privacy.")

    all_students = sorted(df["student_id"].unique().tolist())
    with c_sel:
        st.markdown('<div id="teacher-report-student-inputs"></div>', unsafe_allow_html=True)
        sel_student = st.selectbox(
            "Student (autofills ID):",
            all_students,
            index=None,
            placeholder="Type a student name...",
            format_func=lambda s: f"{student_display_name(s)} ({s})",
            key="report_student_sel",
        )
        st.session_state["autofill_stu_id"] = sel_student or ""
        st.text_input("Student #:", disabled=True, key="autofill_stu_id")

    st.markdown('<div id="teacher-report-checks"></div>', unsafe_allow_html=True)
    st.markdown("### This student:")
    selected_buttons = []

    all_button_items = (
        [(f"lb_{i}", btn) for i, btn in enumerate(LOW_BUTTONS)]
        + [(f"mb_{i}", btn) for i, btn in enumerate(MID_BUTTONS)]
        + [(f"hb_{i}", btn) for i, btn in enumerate(HIGH_BUTTONS)]
    )
    bcols = st.columns(3)
    for idx, (bkey, btn) in enumerate(all_button_items):
        if bcols[idx % 3].checkbox(btn, key=bkey):
            selected_buttons.append(btn)

    live_score = sum(BUTTON_POINTS.get(b, 0) for b in selected_buttons)

    other_notes = st.text_area("write notes", key="report_other_notes", placeholder=" ", height=68)

    b_sub, b_back = st.columns([1.5, 1.5])
    with b_sub:
        if st.button("Submit →", key="submit_report_btn", use_container_width=True):
            if not sel_student:
                st.warning("Please select a student before submitting.")
            else:
                st.session_state.extra_reports.append({
                    "student_id": sel_student,
                    "week": st.session_state.current_week,
                    "report_value": live_score if live_score > 0 else 1,
                    "report_buttons": ";".join(selected_buttons),
                    "written_notes": other_notes,
                    "teacher_report": 1,
                })
                for i in range(len(LOW_BUTTONS)):  st.session_state[f"lb_{i}"] = False
                for i in range(len(MID_BUTTONS)):  st.session_state[f"mb_{i}"] = False
                for i in range(len(HIGH_BUTTONS)): st.session_state[f"hb_{i}"] = False
                st.success(f"Report submitted for {student_display_name(sel_student)} ({sel_student}) — check-in priority updated.")
    with b_back:
        if st.button("← Back to Dashboard", key="back_to_dash", use_container_width=True):
            go("teacher_dashboard")

    st.markdown("</div>", unsafe_allow_html=True)
    render_footer()


# ── PAGE 10: FAQs Page ────────────────────────────────────────────────────────
def page_faqs():
    is_admin = st.session_state.role == "admin"
    is_teacher = st.session_state.role == "teacher"
    is_staff = is_admin or is_teacher
    top_bar(show_search=is_admin, show_menu_btn=is_staff)

    main_col = st.container()

    with main_col:
        back_target = "admin_home" if is_admin else ("teacher_dashboard" if is_teacher else "main")
        back_label = "← Back to Admin Home" if is_admin else ("← Back to Teacher Dashboard" if is_teacher else "← Back to Main Page")
        if st.button(back_label, key="faqs_back_btn"):
            go(back_target)

        st.markdown(f"""
        <div class="edu-banner" style="padding:1.6rem 1.8rem;margin-top:0.5rem;">
          <div style="font-size:0.82rem;text-transform:uppercase;letter-spacing:0.12em;opacity:0.8;margin-bottom:0.35rem;">EduBaseline · Frequently Asked Questions</div>
          <h2 style="color:{C_NAVY};margin:0 0 0.4rem 0;">How EduBaseline Works &amp; Protects Students</h2>
          <p style="margin:0;opacity:0.9;max-width:760px;">
            Built to measure students against themselves, not the crowd. Data that starts a conversation.
          </p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

        faq_items = [
            (
                "1. How does the EduBaseline system work?",
                """
EduBaseline plugs alongside existing grade and attendance trackers and establishes a **per-student baseline** over each student's first **4 weeks (Weeks 1–4)** — learning their typical grade level and attendance pattern.

Starting in Week 5, it monitors **three signal channels** for sustained shifts rather than single-week blips:
- **Grades:** Compares the recent 2-week mean against the student's own Weeks 1–4 baseline (**4.0–5.9** pt drop = minor deviation; **6.0+** pt drop = significant deviation). Normal weekly wobble (±5 pts) does not trigger a flag.
- **Attendance:** Flags **2+** consecutive weeks with absences above the student's own baseline (which often precedes grade drops by 1–2 weeks), with automatic escalation if attendance falls to **90% or below** (chronic absence).
- **Teacher Quick Reports (~30 seconds):** Teachers can log observable behaviors using quick buttons grouped into **Low (1 pt)**, **Mid (2 pts)**, and **High (5 pts, auto-High)** tiers — never diagnoses or causes.

Flagged students are ranked by **Check-In Priority** (**High**, **Moderate**, **Soft**) based on the magnitude of change from their own baseline, with plain-language explanations citing exact numbers and weeks. When a student's recent 2 weeks return within normal range of their baseline, active flags clear back to **Recovered** while preserving past flag history.
                """,
            ),
            (
                "2. What is the plan for student data protection?",
                """
Student privacy is built into the architecture:
- **Pseudonymous AI/Engine Layer:** The flagging and ranking engine only sees a pseudonymous **student ID**, grade history, attendance history, and report flags — **never student names, personal details, or demographic fields** (no race, gender, disability, income, or language).
- **Role-Based Staff Visibility:** Student names and identifying context stay strictly with authorized teachers and administrators. Teacher reports are editable only by the authoring teacher and visible only to that student's teachers and administrators.
- **FERPA-Aligned Design & Production Path:** In production, EduBaseline is designed for **FERPA-aligned handling** via secure school SIS / Supabase integration with row-level access controls.
- **Synthetic Demo Data:** In this prototype, **all student data is 100% synthetic and fictional. No real student records were used.** Every demo student was generated by a documented, seeded script from published aggregate statistics.
                """,
            ),
            (
                "3. What makes EduBaseline unique?",
                """
- **No universal cutoffs:** Traditional early warning systems rely on fixed thresholds (like failing grades or chronic absence cutoffs), which miss **high-performing students who are struggling but not failing** — for example, a student dropping from a **95** average to an **82**. EduBaseline learns what normal looks like for *each individual student* and flags a sustained change from *their own normal*.
- **Observable teacher context in ~30 seconds:** Research (Xia & Chen, 2026) shows combining quantitative data with teacher judgment measurably improves early warning. EduBaseline makes teacher input fast and non-diagnostic via observable-behavior buttons.
- **Plain-language explanations, never "risk" scores:** EduBaseline never labels students with a "risk" score or unexplained AI output. Every flag explains its exact source in plain language so staff can step in with context.
                """,
            ),
            (
                "4. What remains the school's responsibility?",
                """
Everything human. EduBaseline is a **human-in-the-loop** prompt for preventative check-ins, not an automated intervention or diagnostic tool:
- Staff can mark a flag as **Checked in**, **Dismiss with note**, or **Snooze**.
- **Nothing in EduBaseline contacts students or parents automatically.** All outreach, conversations, and care decisions remain 100% with school staff.
                """,
            ),
            (
                "5. What about students who are consistently struggling from Week 1?",
                """
To make sure EduBaseline doesn't only serve students whose metrics decline from a high baseline, it includes a secondary **Absolute Support Floor**:
- If a student's mean grade is **below 70.0** or mean attendance is **below 90.0%**, they are surfaced in **Moderate** or **Soft** check-in priority with a distinct **Support Floor** tag — even during the Weeks 1–4 baseline window.
                """,
            ),
            (
                "6. How is the synthetic demo dataset built?",
                """
Every student in this demo (**40** fictional students × **10** weeks = **400** rows) was generated by a documented, seeded Python script calibrated to published aggregate statistics (Cortes 2025, Marshall 2024, NCES 2023, IES/REL Southwest 2025, Xia & Chen 2026, Attendance Works 2026, CDC YRBS 2023). **All student data in this demo is synthetic and fictional. No real student records were used.**
                """,
            ),
            (
                "7. Sources and references",
                """
1. Regional Educational Laboratory Southwest. *Handout: Strategies to Address Chronic Absenteeism*. *Institute of Education Sciences*, https://ies.ed.gov/rel-southwest/2025/01/handout-strategies-address-chronic-absenteeism. Accessed 28 Nov. 2026.
2. Cortes, Juan B. *Variation in the Performance of High School Early Warning Indicators across Districts and Schools*. 18 Apr. 2025, *MLDS Research Series*, Maryland Longitudinal Data System Center, https://mldscenter.maryland.gov/uat/egov/Publications/ResearchSeries/2025/April/EarlyWarningSystems_Cortes.pdf. Accessed 28 Nov. 2026.
3. Marshall, David T. "Student Attendance Patterns as Actionable Early Warning Indicators of High School Graduation Outcomes: Findings from an Urban Alternative Charter School." *Urban Science*, vol. 8, no. 3, 5 July 2024, art. 78, https://www.mdpi.com/2413-8851/8/3/78. Accessed 28 Nov. 2026.
4. National Center for Education Statistics. "Table 227.52. Percentage distribution of 4th-, 8th-, and 12th-graders, by number of days absent from school in the last month and school locale: 2015, 2019, and 2022." *Digest of Education Statistics*, Aug. 2023, https://nces.ed.gov/programs/digest/d23/tables/dt23_227.52.asp. Accessed 28 Nov. 2026.
5. Xia, Hongxing, and Kexin Chen. "Bridging Algorithmic Prediction and Teacher Judgment: An Explainable AI Framework with Institutional Fairness Calibration for Early Warning Systems." *Frontiers in Education*, vol. 11, 22 July 2026, art. 1881571, https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2026.1881571/full. Accessed 28 Nov. 2026.
6. Chang, Hedy, et al. "Reducing Elevated School-Levels of Chronic Absence: Urgent and Still Within Our Reach." *Attendance Works* and Johns Hopkins Everyone Graduates Center, 2 June 2026, https://www.attendanceworks.org/reducing-elevated-school-levels-of-chronic-absence-urgent-and-still-within-our-reach/. Accessed 29 Nov. 2026.
7. Centers for Disease Control and Prevention. *Youth Risk Behavior Survey Data Summary & Trends Report: 2013–2023*. 6 Aug. 2024, https://www.cdc.gov/yrbs/dstr/. Accessed 29 Nov. 2026.
                """,
            ),
        ]

        for idx, (question, answer) in enumerate(faq_items):
            with st.expander(question, expanded=(idx == 0)):
                st.markdown(answer.strip())

    render_footer()


# ── PAGE 11: Helplines & Resources ───────────────────────────────────────────
def page_helplines():
    is_admin = st.session_state.role == "admin"
    is_teacher = st.session_state.role == "teacher"
    is_staff = is_admin or is_teacher
    top_bar(show_search=is_admin, show_menu_btn=is_staff)

    main_col = st.container()
    with main_col:
        back_target = "admin_home" if is_admin else ("teacher_dashboard" if is_teacher else "main")
        back_label = "← Back to Admin Home" if is_admin else ("← Back to Teacher Dashboard" if is_teacher else "← Back to Main Page")
        if st.button(back_label, key="helplines_back_btn"):
            go(back_target)

        st.markdown(f"""
        <div class="edu-hero-banner" style="margin-top:0.5rem;">
          <div>
            <h2 style="color:#FFFFFF;margin:0 0 0.25rem 0;">Helplines &amp; Resources</h2>
            <div style="opacity:0.88;">Crisis lines, counseling resources, and what to expect when you reach out.</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="edu-card-warm" style="margin-top:1rem;">
          <strong>How to use this page:</strong> Search through the websites at these links for information on mental health helplines and what to expect when calling them.
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

        HELPLINE_DATA = [
            {
                "name": "988 Suicide & Crisis Lifeline",
                "contact": "Call or text <strong>988</strong>",
                "description": "Free, confidential support for people in distress. Available 24/7 by call or text.",
                "url": "https://988lifeline.org/get-help/what-to-expect#",
                "url_label": "What to expect when you call 988 →",
                "expect": """
**When you call or text 988:**
- You'll be greeted by an automated message, then connected to a trained crisis counselor — usually within a minute or two.
- The counselor will listen without judgment and ask what's going on. You don't have to have all the answers.
- They may ask questions like "Are you having thoughts of suicide?" to understand what kind of support you need.
- The call is **confidential**. Emergency services are only contacted if the counselor believes there is imminent risk and no other way to keep you safe.
- Calls typically last 15–45 minutes, though there's no time limit.
- You can hang up at any time. You can also call back.
                """,
            },
            {
                "name": "Crisis Text Line",
                "contact": "Text <strong>HOME</strong> to <strong>741741</strong>",
                "description": "Free, 24/7 text-based crisis support. Connect with a trained crisis counselor via text.",
                "url": "https://www.crisistextline.org/",
                "url_label": "Learn more about Crisis Text Line →",
                "expect": """
**When you text HOME to 741741:**
- You'll receive an automated reply, then be connected to a live trained Crisis Counselor within a few minutes.
- The counselor will ask what's going on and work with you to reach a "calm and safe" state.
- The conversation is **confidential**. The only exception is if the counselor determines there is imminent risk to your life or someone else's.
- Texts are free on most carriers and do not appear as "Crisis Text Line" on your phone bill — they appear as a 741741 number.
- You can stop the conversation at any time by texting STOP.
                """,
            },
            {
                "name": "SAMHSA National Helpline",
                "contact": "Call <strong>1-800-662-4357</strong>",
                "description": "Free, confidential, 24/7 treatment referral and information service for substance use and mental health disorders.",
                "url": "https://www.samhsa.gov/find-help/national-helpline",
                "url_label": "SAMHSA National Helpline info →",
                "expect": """
**When you call 1-800-662-HELP (4357):**
- A trained information specialist answers immediately — no hold music, no waiting.
- They will listen to your situation and provide referrals to local treatment facilities, support groups, and community-based organizations.
- The service is **free and confidential**. You do not need to give your name.
- Available in English and Spanish. Translation services available for other languages.
- The specialist can also provide educational materials and guidance for family members.
                """,
            },
            {
                "name": "The Trevor Project (LGBTQ+ Youth)",
                "contact": "Call <strong>1-866-488-7386</strong> · Text <strong>START</strong> to <strong>678-678</strong>",
                "description": "Crisis intervention and suicide prevention for LGBTQ+ young people. Available 24/7.",
                "url": "https://www.thetrevorproject.org/get-help/",
                "url_label": "Get help from The Trevor Project →",
                "expect": """
**When you call or text The Trevor Project:**
- You'll be connected to a trained Trevor counselor who has experience supporting LGBTQ+ youth.
- They will listen to whatever you're going through — whether it's a crisis, questions about identity, bullying, family conflict, or anything else.
- The conversation is **confidential** unless there is imminent risk of harm.
- TrevorChat (online chat) is also available at thetrevorproject.org and typically connects in under 5 minutes.
- There's no judgment — counselors are specifically trained to understand LGBTQ+ experiences.
                """,
            },
            {
                "name": "NAMI Helpline",
                "contact": "Call <strong>1-800-950-6264</strong> · Text <strong>NAMI</strong> to <strong>741741</strong>",
                "description": "National Alliance on Mental Illness helpline. Information, referrals, and support Mon–Fri, 10am–10pm ET.",
                "url": "https://www.nami.org/help",
                "url_label": "NAMI helpline info →",
                "expect": """
**When you call NAMI (1-800-950-NAMI):**
- A trained volunteer or staff member will answer and listen to what you're going through.
- They can provide information about mental health conditions, treatment options, and local resources.
- This is **not** a crisis line — if you are in immediate danger, call 988 or 911.
- The helpline is best for people seeking information, guidance on navigating the mental health system, or support for family members of someone struggling.
- Available Monday–Friday, 10am–10pm ET. The texting option connects to Crisis Text Line for after-hours support.
                """,
            },
        ]

        RESOURCE_LINKS = [
            ("HelpGuide: Calling a Helpline", "https://www.helpguide.org/mental-health/treatment/calling-a-helpline"),
            ("HelpGuide: Find Help Near You", "https://www.helpguide.org/find-help"),
            ("Active Minds: What Really Happens When You Reach Out to Crisis Lines", "https://activeminds.org/blog/what-really-happens-when-you-reach-out-to-crisis-lines/"),
            ("988 Lifeline: What to Expect", "https://988lifeline.org/get-help/what-to-expect#"),
            ("CDC: Mental Health — Caring for Yourself and Others", "https://www.cdc.gov/mental-health/caring/index.html"),
        ]

        st.markdown(f"<h3 style='color:{C_NAVY};margin-top:1.2rem;'>Helplines</h3>", unsafe_allow_html=True)

        for hl in HELPLINE_DATA:
            st.markdown(f"""
            <div class="edu-card" style="margin-bottom:0.75rem;">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:0.5rem;">
                <div>
                  <div style="font-weight:800;font-size:1.05rem;color:{C_NAVY};">{hl['name']}</div>
                  <div style="font-size:0.95rem;margin-top:0.2rem;">{hl['contact']}</div>
                  <div style="font-size:0.88rem;color:#5C6B84;margin-top:0.25rem;">{hl['description']}</div>
                </div>
                <a href="{hl['url']}" target="_blank" style="font-size:0.82rem;color:{C_NAVY};white-space:nowrap;">{hl['url_label']}</a>
              </div>
            </div>
            """, unsafe_allow_html=True)
            with st.expander(f"What to expect when contacting {hl['name']} →"):
                st.markdown(hl["expect"].strip())

        st.markdown(f"<h3 style='color:{C_NAVY};margin-top:1.6rem;'>Additional Resources</h3>", unsafe_allow_html=True)
        st.markdown('<div class="edu-card">', unsafe_allow_html=True)
        for label, url in RESOURCE_LINKS:
            st.markdown(f'<div style="padding:0.45rem 0;border-bottom:1px solid {C_BORDER};"><a href="{url}" target="_blank" style="color:{C_NAVY};font-weight:600;">{label}</a></div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    render_footer()


def _page_menu_placeholder(title):
    top_bar(show_menu_btn=st.session_state.role in {"admin", "teacher"})
    st.markdown(f"""
    <div class="edu-banner">
      <div style="font-size:.82rem;text-transform:uppercase;letter-spacing:.12em;opacity:.8;">EduBaseline</div>
      <h2 style="color:{C_NAVY};margin:.35rem 0;">{title}</h2>
      <p style="margin:0;">This section is a placeholder for the demo site.</p>
    </div>
    """, unsafe_allow_html=True)
    back_page = "admin_home" if st.session_state.role == "admin" else ("teacher_dashboard" if st.session_state.role == "teacher" else "main")
    if st.button("← Back", key="menu_placeholder_back"):
        go(back_page)
    render_footer()


def page_story_placeholder():
    _page_menu_placeholder("The Story behind EduBaseline")


def page_menu_placeholder():
    destination = st.session_state.get("menu_destination", "This section")
    _page_menu_placeholder(destination)


# ── Router & Role Guard ───────────────────────────────────────────────────────
PAGE_MAP = {
    "main":                page_main,
    "faqs":                page_faqs,
    "admin_login":         page_admin_login,
    "teacher_login":       page_teacher_login,
    "admin_home":          page_admin_home,
    "admin_flags":         page_admin_flags,
    "student_profile":     page_student_profile,
    "teacher_note_detail": page_teacher_note_detail,
    "teacher_dashboard":   page_teacher_dashboard,
    "teacher_report_form": page_teacher_report_form,
    "helplines":           page_helplines,
    "story_placeholder":   page_story_placeholder,
    "menu_placeholder":    page_menu_placeholder,
}

ADMIN_ONLY_PAGES   = {"admin_home", "admin_flags", "student_profile", "teacher_note_detail"}
TEACHER_ONLY_PAGES = {"teacher_dashboard", "teacher_report_form"}

page = st.session_state.page
role = st.session_state.role

if role == "admin" and page in TEACHER_ONLY_PAGES:
    st.session_state.page = "admin_home"
    st.rerun()
elif role == "teacher" and page in ADMIN_ONLY_PAGES:
    st.session_state.page = "teacher_dashboard"
    st.rerun()
elif role is None and page in (ADMIN_ONLY_PAGES | TEACHER_ONLY_PAGES):
    st.session_state.page = "main"
    st.rerun()

PAGE_MAP.get(page, page_main)()
if (
    st.session_state.role in {"admin", "teacher"}
    and page not in {"main", "admin_login", "teacher_login"}
    and st.session_state.menu_open
):
    admin_drawer_panel()
elif st.session_state.menu_open:
    st.session_state.menu_open = False
