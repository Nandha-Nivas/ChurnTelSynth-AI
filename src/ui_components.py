"""Lumine-inspired Editorial Design System & Realistic SIM Competition Decision Animation.

Warm near-black obsidian (#100F0D), warm charcoal (#171613 / #1F1D1A),
hairline warm borders (#38352F), cream text (#F2EDE4), champagne sand (#C4A882).
"""
from __future__ import annotations

import streamlit as st
import streamlit.components.v1 as components


LUMINE_EDITORIAL_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,500;0,9..144,600;1,9..144,400;1,9..144,500&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

  :root {
    --bg: #1B1A18;
    --surface: #252320;
    --surface-raised: #2E2B27;
    --surface-hover: #38342E;
    --border: #524C44;
    --border-soft: #696258;
    --fg: #FFFFFF;
    --fg-body: #E5DFD5;
    --fg-muted: #CFC7BA;
    --fg-subtle: #A8A093;
    --sand: #E2C28E;
    --rust: #E8876D;
    --sage: #69BDB4;
  }

  html, body, [class*="css"] {
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--fg);
  }

  .stApp {
    background:
      radial-gradient(ellipse 80% 45% at 50% 0%, rgba(212, 180, 131, 0.08) 0%, transparent 65%),
      #1A1917 !important;
    color: var(--fg) !important;
  }

  /* CRITICAL: Completely remove Streamlit's fixed invisible top header overlay so top navbar clicks NEVER get intercepted */
  header[data-testid="stHeader"],
  div[data-testid="stToolbar"],
  div[data-testid="stDecoration"] {
    display: none !important;
    pointer-events: none !important;
    height: 0 !important;
  }

  /* Hide unused left sidebar completely */
  section[data-testid="stSidebar"],
  [data-testid="stSidebarCollapsedControl"],
  [data-testid="collapsedControl"] {
    display: none !important;
  }

  .block-container {
    padding-top: 1.15rem !important;
    padding-bottom: 3rem !important;
    max-width: 1360px !important;
  }

  /* Editorial Typography — Crisp, High-Visibility Weights */
  h1, h2 {
    font-family: 'Fraunces', Georgia, serif !important;
    font-weight: 500 !important;
    color: var(--fg) !important;
    letter-spacing: -0.015em !important;
    line-height: 1.08 !important;
  }
  h3, h4, h5 {
    font-family: 'Fraunces', Georgia, serif !important;
    font-weight: 500 !important;
    font-style: italic !important;
    color: var(--fg) !important;
  }
  p, label, span, [data-testid="stMarkdownContainer"] {
    color: var(--fg-body);
    font-weight: 400;
    line-height: 1.68;
  }
  /* Make Streamlit alert banners (success/info/warning/error) crisp and bright */
  [data-testid="stAlert"] p,
  [data-testid="stAlert"] div {
    color: #FFFFFF !important;
    font-weight: 500 !important;
  }
  /* Crisp widget labels (selectbox, number_input, slider) */
  [data-testid="stWidgetLabel"] p,
  [data-testid="stWidgetLabel"] label {
    color: var(--fg-body) !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
  }

  /* Top Editorial Brand */
  .lumine-brand {
    font-family: 'Fraunces', Georgia, serif;
    font-style: italic;
    font-weight: 300;
    font-size: 1.38rem;
    letter-spacing: 0.03em;
    color: var(--fg);
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 4px 0;
  }
  .lumine-brand-dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--sand);
    display: inline-block;
  }

  /* Top Horizontal Editorial Navbar (Native st.segmented_control — Zero Circles, Crisp 1px Sand Active Underline) */
  [data-testid="stButtonGroup"] {
    display: flex !important;
    justify-content: flex-end !important;
    position: relative !important;
    z-index: 20 !important;
  }
  [data-testid="stButtonGroup"] > div {
    background: transparent !important;
    border: none !important;
    gap: 6px !important;
    flex-wrap: wrap !important;
  }
  [data-testid="stButtonGroup"] button {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 999px !important;
    padding: 7px 15px !important;
    color: var(--fg-muted) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.03em !important;
    box-shadow: none !important;
    cursor: pointer !important;
    transition: all 0.18s ease !important;
  }
  [data-testid="stButtonGroup"] button p,
  [data-testid="stButtonGroup"] button span {
    color: var(--fg-muted) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
  }
  [data-testid="stButtonGroup"] button:hover {
    background: var(--surface-raised) !important;
    border-color: var(--border) !important;
  }
  [data-testid="stButtonGroup"] button:hover p,
  [data-testid="stButtonGroup"] button:hover span {
    color: var(--fg) !important;
  }
  [data-testid="stButtonGroup"] button[data-testid*="Active"],
  [data-testid="stButtonGroup"] button[data-testid="stBaseButton-segmented_controlActive"],
  [data-testid="stButtonGroup"] button[aria-pressed="true"],
  [data-testid="stButtonGroup"] button[kind*="Active"] {
    background: var(--sand) !important;
    border: 1px solid var(--sand) !important;
    border-radius: 999px !important;
    color: #181613 !important;
    box-shadow: 0 4px 16px rgba(226, 194, 142, 0.28) !important;
  }
  [data-testid="stButtonGroup"] button[data-testid*="Active"] p,
  [data-testid="stButtonGroup"] button[data-testid*="Active"] span,
  [data-testid="stButtonGroup"] button[aria-pressed="true"] p,
  [data-testid="stButtonGroup"] button[aria-pressed="true"] span {
    color: #181613 !important;
    font-weight: 700 !important;
  }

  .editorial-hairline {
    height: 1px;
    background: var(--border);
    margin: 0.65rem 0 1.65rem 0;
  }

  .sand-line {
    width: 40px;
    height: 1px;
    background: var(--sand);
    margin-bottom: 14px;
    transform-origin: left center;
    animation: sandReveal 0.65s cubic-bezier(0.16, 1, 0.3, 1) forwards;
  }
  @keyframes sandReveal {
    from { transform: scaleX(0); opacity: 0; }
    to { transform: scaleX(1); opacity: 1; }
  }

  .mono-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.16em;
    color: var(--sand);
    line-height: 1.5;
    margin-bottom: 0.5rem;
    display: inline-block;
  }

  /* Centered Airy Home Hero */
  .home-hero-center {
    text-align: center;
    max-width: 780px;
    margin: 0.4rem auto 1.4rem auto;
  }
  .home-hero-center .sand-line {
    margin: 0 auto 14px auto;
    transform-origin: center;
  }
  .home-hero-tagline {
    font-family: 'Fraunces', Georgia, serif;
    font-style: italic;
    font-weight: 400;
    font-size: clamp(1.35rem, 2.2vw, 1.85rem);
    color: var(--sand);
    margin: 0.35rem 0 0.75rem 0;
    line-height: 1.3;
  }
  .home-hero-desc {
    font-size: 0.96rem;
    color: var(--fg-body);
    line-height: 1.7;
    max-width: 640px;
    margin: 0 auto;
  }

  /* Clean Airy 3-Step Animated Lifecycle Row */
  .flow-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-top: 1.8rem;
  }
  .flow-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 24px 26px;
    position: relative;
    overflow: hidden;
    transition: transform 0.25s ease, border-color 0.25s ease;
  }
  .flow-card:hover {
    transform: translateY(-3px);
    border-color: var(--sand);
  }
  .flow-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    height: 2px;
    width: 100%;
    background: linear-gradient(90deg, transparent, var(--sand), transparent);
    background-size: 200% 100%;
    animation: shimmerLine 4.5s linear infinite;
    opacity: 0.65;
  }
  .flow-card.d2::before { animation-delay: 1.5s; }
  .flow-card.d3::before { animation-delay: 3s; }
  @keyframes shimmerLine {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
  }
  .flow-step {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 0.14em;
    color: var(--sand);
    margin-bottom: 10px;
  }
  .flow-title {
    font-family: 'Fraunces', Georgia, serif;
    font-weight: 500;
    font-size: 1.18rem;
    color: var(--fg);
    margin-bottom: 7px;
  }
  .flow-desc {
    font-size: 0.88rem;
    color: var(--fg-muted);
    line-height: 1.65;
  }

  /* Hero Lines */
  .hero-line-wrap { overflow: hidden; display: block; }
  .hero-line {
    display: block;
    font-family: 'Fraunces', Georgia, serif;
    font-weight: 300;
    font-size: clamp(2.15rem, 3.4vw, 3.15rem);
    line-height: 1.03;
    letter-spacing: -0.015em;
    color: var(--fg);
    animation: clipUp 0.75s cubic-bezier(0.76, 0, 0.24, 1) both;
  }
  .hero-line.d2 { animation-delay: 0.12s; }
  .hero-line.d3 { animation-delay: 0.24s; font-style: italic; color: var(--sand); }
  @keyframes clipUp {
    from { transform: translateY(110%); opacity: 0.2; }
    to { transform: translateY(0%); opacity: 1; }
  }

  .hero-sub {
    font-size: 0.93rem;
    color: var(--fg-muted);
    line-height: 1.8;
    max-width: 460px;
    margin: 1.15rem 0 1.25rem 0;
  }

  /* Clean Editorial Cards */
  .lumine-card {
    background: var(--surface-raised);
    border: 1px solid var(--border);
    border-radius: 2px;
    padding: 1.5rem 1.7rem;
    margin-bottom: 1.2rem;
    transition: border-color 0.22s ease;
  }
  .lumine-card:hover {
    border-color: var(--border-soft);
  }

  /* Compact 3-Column On-Point Pillars */
  .pillar-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    border: 1px solid var(--border);
    background: var(--surface);
    margin-top: 1.8rem;
  }
  .pillar-cell {
    padding: 24px 24px;
    border-right: 1px solid var(--border);
  }
  .pillar-cell:last-child { border-right: none; }
  .pillar-idx {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.14em;
    color: var(--sand);
    margin-bottom: 10px;
  }
  .pillar-title {
    font-family: 'Fraunces', Georgia, serif;
    font-weight: 300;
    font-size: 1.2rem;
    color: var(--fg);
    margin-bottom: 6px;
  }
  .pillar-desc {
    font-size: 0.84rem;
    color: var(--fg-muted);
    line-height: 1.65;
  }

  /* Telemetry Strip */
  .telemetry-bar {
    background: var(--surface);
    border-top: 1px solid var(--border);
    border-bottom: 1px solid var(--border);
    padding: 0.95rem 1.35rem;
    margin: 1rem 0 1.4rem 0;
  }

  /* Minimal Status Footer */
  .mini-footer {
    margin-top: 2rem;
    padding-top: 1rem;
    border-top: 1px solid var(--border);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.66rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--fg-muted);
  }

  /* Metrics — Crisp & Readable */
  div[data-testid="stMetric"] {
    background: transparent !important;
    border: none !important;
    padding: 0.2rem 0 !important;
  }
  div[data-testid="stMetric"] label,
  div[data-testid="stMetric"] label p {
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.72rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.1em !important;
    color: var(--fg-muted) !important;
    font-weight: 500 !important;
  }
  div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    font-family: 'Fraunces', Georgia, serif !important;
    font-size: 2.0rem !important;
    font-weight: 500 !important;
    color: var(--fg) !important;
  }

  /* Primary Buttons */
  div.stButton > button,
  [data-testid="stBaseButton-primary"],
  [data-testid="stFormSubmitButton"] > button {
    background: var(--fg) !important;
    color: var(--bg) !important;
    border: 1px solid var(--fg) !important;
    border-radius: 1px !important;
    padding: 0.62rem 1.6rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
    box-shadow: none !important;
    transition: all 0.2s ease !important;
  }
  div.stButton > button:hover,
  [data-testid="stBaseButton-primary"]:hover,
  [data-testid="stFormSubmitButton"] > button:hover {
    background: var(--sand) !important;
    border-color: var(--sand) !important;
    color: var(--bg) !important;
  }
  div.stButton > button *,
  [data-testid="stBaseButton-primary"] *,
  [data-testid="stFormSubmitButton"] > button * {
    color: var(--bg) !important;
  }

  /* Download Buttons */
  div.stDownloadButton > button {
    background: transparent !important;
    color: var(--sand) !important;
    border: 1px solid var(--sand) !important;
    border-radius: 1px !important;
    padding: 0.6rem 1.55rem !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.05em !important;
    text-transform: uppercase !important;
  }
  div.stDownloadButton > button:hover {
    background: var(--sand) !important;
    color: var(--bg) !important;
  }
  div.stDownloadButton > button:hover * { color: var(--bg) !important; }
  div.stDownloadButton > button * { color: var(--sand) !important; }

  /* Tabs — Crisp High Visibility */
  .stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    background: transparent;
    border-bottom: 1px solid var(--border);
    padding: 0;
  }
  .stTabs [data-baseweb="tab"] {
    height: 42px;
    padding: 0 6px;
    color: var(--fg-muted) !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    background: transparent !important;
  }
  .stTabs [data-baseweb="tab"] p {
    color: var(--fg-muted) !important;
    font-weight: 500 !important;
  }
  .stTabs [aria-selected="true"],
  .stTabs [aria-selected="true"] p {
    color: var(--fg) !important;
    font-weight: 600 !important;
  }
  .stTabs [aria-selected="true"] {
    border-bottom: 2px solid var(--sand) !important;
  }

  /* Native Streamlit st.container(border=True) Styled Cleanly (Zero Empty Ghost Boxes!) */
  [data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 0.35rem 0.45rem !important;
    transition: border-color 0.25s ease, box-shadow 0.25s ease !important;
    animation: cardFadeIn 0.45s cubic-bezier(0.16, 1, 0.3, 1) both;
  }
  [data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--border-soft) !important;
    box-shadow: 0 8px 24px -12px rgba(226, 194, 142, 0.12) !important;
  }
  @keyframes cardFadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
  }

  /* Seamlessly Blended Per-Section Topic Micro-Animations (Pure CSS/SVG — Zero Lag!) */
  .accent-wrap {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    height: 118px;
    padding-right: 6px;
    user-select: none;
  }
  .accent-svg {
    width: 240px;
    height: 112px;
    overflow: visible;
  }
  @keyframes pulseWave {
    0% { opacity: 0.85; transform: scale(0.75); }
    100% { opacity: 0; transform: scale(1.55); }
  }
  @keyframes dashFlow {
    to { stroke-dashoffset: -48; }
  }
  @keyframes radarSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  @keyframes eqBounce {
    0%, 100% { transform: scaleY(0.35); }
    50% { transform: scaleY(1); }
  }
  @keyframes blipBlink {
    0%, 100% { opacity: 0.3; transform: scale(0.85); }
    50% { opacity: 1; transform: scale(1.25); }
  }
  @keyframes floatSoft {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
  }
  .anim-flow { stroke-dasharray: 6 6; animation: dashFlow 1.6s linear infinite; }
  .anim-flow-slow { stroke-dasharray: 5 7; animation: dashFlow 2.4s linear infinite; }
  .anim-radar { transform-origin: 120px 56px; animation: radarSpin 3.6s linear infinite; }
  .anim-blip { transform-box: fill-box; transform-origin: center; animation: blipBlink 1.8s ease-in-out infinite; }
  .anim-float { animation: floatSoft 3.2s ease-in-out infinite; }
  .eq-bar { transform-box: fill-box; transform-origin: bottom; animation: eqBounce 1.5s ease-in-out infinite; }
  .eq-2 { animation-delay: 0.2s; }
  .eq-3 { animation-delay: 0.4s; }
  .eq-4 { animation-delay: 0.6s; }
  .eq-5 { animation-delay: 0.8s; }
  .eq-6 { animation-delay: 1.0s; }
  .tower-ring { transform-box: fill-box; transform-origin: center; animation: pulseWave 2.4s ease-out infinite; }
  .tower-ring-2 { animation-delay: 1.2s; }

  /* Crisp, Clear Number & Text Inputs (Fix Invisible Value & Remove Overlapping "Press Enter to apply") */
  [data-testid="InputInstructions"] {
    display: none !important;
  }
  [data-testid="stNumberInput"] input,
  [data-testid="stTextInput"] input {
    color: var(--fg) !important;
    -webkit-text-fill-color: var(--fg) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.96rem !important;
    font-weight: 500 !important;
    text-align: left !important;
    padding-left: 12px !important;
  }
  [data-testid="stNumberInput"] [data-baseweb="input"],
  [data-testid="stTextInput"] [data-baseweb="input"],
  [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: var(--surface-raised) !important;
    border-color: var(--border) !important;
    border-radius: 6px !important;
  }
  [data-testid="stNumberInput"] [data-baseweb="input"]:focus-within,
  [data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
    border-color: var(--sand) !important;
  }

  /* Clean Framed Plotly Chart Containers */
  div[data-testid="stPlotlyChart"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 8px 10px 4px 10px !important;
    margin-bottom: 1rem !important;
    overflow: hidden !important;
  }

  [data-testid="stDataFrame"] {
    border: 1px solid var(--border);
    border-radius: 8px;
  }

  .conn-badge-ok {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    padding: 3px 9px;
    background: rgba(143, 168, 139, 0.14);
    color: #A8C5A3;
    border: 1px solid rgba(143, 168, 139, 0.35);
  }
  .conn-badge-warn {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.64rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    padding: 3px 9px;
    background: rgba(196, 168, 130, 0.14);
    color: var(--sand);
    border: 1px solid rgba(196, 168, 130, 0.35);
  }

  @media (max-width: 860px) {
    .pillar-grid { grid-template-columns: 1fr; }
    .pillar-cell { border-right: none; border-bottom: 1px solid var(--border); }
  }
</style>
"""


def inject_lumine_theme():
    """Inject the warm obsidian & champagne sand editorial stylesheet."""
    st.markdown(LUMINE_EDITORIAL_CSS, unsafe_allow_html=True)


def render_section_accent(kind: str):
    """Render a lightweight, seamlessly blended pure-SVG/CSS topic animation next to section headers."""
    svgs = {
        # Generator: CTGAN neural rings streaming fresh records into a metallic 5G SIM
        "generator": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <circle cx="38" cy="30" r="5" fill="#69BDB4" class="anim-blip"/>
            <circle cx="38" cy="56" r="5" fill="#E2C28E" class="anim-blip" style="animation-delay:0.4s"/>
            <circle cx="38" cy="82" r="5" fill="#E8876D" class="anim-blip" style="animation-delay:0.8s"/>
            <path d="M44 30 C82 30, 82 56, 112 56" stroke="#69BDB4" stroke-width="1.6" class="anim-flow"/>
            <path d="M44 56 L112 56" stroke="#E2C28E" stroke-width="1.8" class="anim-flow"/>
            <path d="M44 82 C82 82, 82 56, 112 56" stroke="#E8876D" stroke-width="1.6" class="anim-flow"/>
            <circle cx="116" cy="56" r="14" stroke="#E2C28E" stroke-width="1.4" fill="rgba(226,194,142,0.12)"/>
            <text x="116" y="59" text-anchor="middle" fill="#FFFFFF" font-size="7.5" font-family="JetBrains Mono" font-weight="600">GAN</text>
            <path d="M132 56 L160 56" stroke="#E2C28E" stroke-width="2" class="anim-flow"/>
            <g class="anim-float">
              <polygon points="164,32 214,32 226,44 226,80 164,80" fill="#2E2B27" stroke="#E2C28E" stroke-width="1.5"/>
              <rect x="174" y="46" width="18" height="14" rx="2" fill="#E2C28E" opacity="0.9"/>
              <text x="197" y="56" fill="#FFFFFF" font-size="8" font-family="JetBrains Mono" font-weight="600">5G</text>
              <text x="174" y="72" fill="#CFC7BA" font-size="7" font-family="JetBrains Mono">SYNTH SIM</text>
            </g>
          </svg>
        """,
        # Prediction: Rotating churn risk radar scanning retained (teal) vs high-risk (coral) subscriber blips
        "prediction": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <circle cx="120" cy="56" r="46" stroke="#524C44" stroke-width="1" stroke-dasharray="3 3"/>
            <circle cx="120" cy="56" r="30" stroke="#524C44" stroke-width="1"/>
            <circle cx="120" cy="56" r="14" stroke="#E2C28E" stroke-width="1" opacity="0.6"/>
            <g class="anim-radar">
              <path d="M120 56 L120 10 A46 46 0 0 1 160 33 Z" fill="rgba(226,194,142,0.20)"/>
              <line x1="120" y1="56" x2="120" y2="10" stroke="#E2C28E" stroke-width="1.8"/>
            </g>
            <circle cx="144" cy="40" r="4.5" fill="#E8876D" class="anim-blip"/>
            <circle cx="96" cy="70" r="3.8" fill="#69BDB4" class="anim-blip" style="animation-delay:0.6s"/>
            <circle cx="136" cy="74" r="3.5" fill="#69BDB4" class="anim-blip" style="animation-delay:1.1s"/>
            <circle cx="120" cy="56" r="3" fill="#FFFFFF"/>
            <text x="180" y="34" fill="#E8876D" font-size="7.5" font-family="JetBrains Mono">RISK SCAN</text>
            <text x="180" y="46" fill="#69BDB4" font-size="7" font-family="JetBrains Mono">RF · 87.2%</text>
          </svg>
        """,
        # Explorer: 5G Telecom Cell Tower broadcasting concentric signal arcs to subscriber archive rows
        "explorer": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <circle cx="62" cy="34" r="10" stroke="#E2C28E" stroke-width="1.3" class="tower-ring"/>
            <circle cx="62" cy="34" r="10" stroke="#69BDB4" stroke-width="1.3" class="tower-ring tower-ring-2"/>
            <circle cx="62" cy="34" r="4" fill="#E2C28E"/>
            <path d="M62 38 L48 92 M62 38 L76 92 M53 66 L71 66 M50 80 L74 80" stroke="#CFC7BA" stroke-width="1.6" stroke-linecap="round"/>
            <path d="M78 38 C108 38, 114 42, 138 42" stroke="#E2C28E" stroke-width="1.5" class="anim-flow"/>
            <path d="M80 56 L138 56" stroke="#69BDB4" stroke-width="1.5" class="anim-flow-slow"/>
            <path d="M78 74 C108 74, 114 70, 138 70" stroke="#E8876D" stroke-width="1.5" class="anim-flow"/>
            <rect x="144" y="32" width="78" height="14" rx="3" fill="#2E2B27" stroke="#524C44"/>
            <rect x="150" y="37" width="38" height="4" rx="2" fill="#E2C28E"/>
            <rect x="144" y="51" width="78" height="14" rx="3" fill="#2E2B27" stroke="#524C44"/>
            <rect x="150" y="56" width="52" height="4" rx="2" fill="#69BDB4"/>
            <rect x="144" y="70" width="78" height="14" rx="3" fill="#2E2B27" stroke="#524C44"/>
            <rect x="150" y="75" width="30" height="4" rx="2" fill="#E8876D"/>
          </svg>
        """,
        # Analytics: Live animated telecom traffic equalizer bars + smooth trend curve
        "analytics": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <line x1="28" y1="90" x2="218" y2="90" stroke="#524C44" stroke-width="1.2"/>
            <rect x="42" y="42" width="16" height="48" rx="4" fill="#69BDB4" opacity="0.85" class="eq-bar"/>
            <rect x="68" y="30" width="16" height="60" rx="4" fill="#E2C28E" opacity="0.9" class="eq-bar eq-2"/>
            <rect x="94" y="48" width="16" height="42" rx="4" fill="#E8876D" opacity="0.85" class="eq-bar eq-3"/>
            <rect x="120" y="24" width="16" height="66" rx="4" fill="#69BDB4" opacity="0.9" class="eq-bar eq-4"/>
            <rect x="146" y="38" width="16" height="52" rx="4" fill="#E2C28E" opacity="0.9" class="eq-bar eq-5"/>
            <rect x="172" y="32" width="16" height="58" rx="4" fill="#E8876D" opacity="0.88" class="eq-bar eq-6"/>
            <path d="M36 62 Q78 26, 124 44 T212 24" stroke="#FFFFFF" stroke-width="1.6" fill="none" class="anim-flow-slow" opacity="0.85"/>
          </svg>
        """,
        # Evaluation: Dual empirical distribution curves (Original vs Synthetic) aligning cleanly
        "evaluation": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <line x1="22" y1="88" x2="220" y2="88" stroke="#524C44" stroke-width="1.2"/>
            <path d="M26 88 C62 88, 76 22, 114 22 C152 22, 166 88, 206 88 Z" fill="rgba(124,152,182,0.18)" stroke="#7C98B6" stroke-width="2"/>
            <path d="M38 88 C74 88, 90 28, 128 28 C166 28, 178 88, 216 88 Z" fill="rgba(226,194,142,0.18)" stroke="#E2C28E" stroke-width="2" class="anim-float"/>
            <line x1="121" y1="18" x2="121" y2="88" stroke="#E8876D" stroke-width="1.4" stroke-dasharray="3 3"/>
            <text x="128" y="20" fill="#E2C28E" font-size="7.5" font-family="JetBrains Mono">KS / TVD</text>
          </svg>
        """,
        # API Hub: Central FastAPI gold hub pulsing requests to CTGAN, RF-ML, World Bank & LLM nodes
        "api": """
          <svg class="accent-svg" viewBox="0 0 240 112" fill="none">
            <line x1="120" y1="56" x2="46" y2="28" stroke="#69BDB4" stroke-width="1.5" class="anim-flow"/>
            <line x1="120" y1="56" x2="46" y2="84" stroke="#E2C28E" stroke-width="1.5" class="anim-flow-slow"/>
            <line x1="120" y1="56" x2="196" y2="28" stroke="#E2C28E" stroke-width="1.5" class="anim-flow"/>
            <line x1="120" y1="56" x2="196" y2="84" stroke="#E8876D" stroke-width="1.5" class="anim-flow-slow"/>
            <circle cx="120" cy="56" r="19" fill="#2E2B27" stroke="#E2C28E" stroke-width="1.8"/>
            <text x="120" y="59" text-anchor="middle" fill="#FFFFFF" font-size="7.5" font-family="JetBrains Mono" font-weight="600">API</text>
            <circle cx="46" cy="28" r="11" fill="#252320" stroke="#69BDB4" stroke-width="1.3"/>
            <text x="46" y="30.5" text-anchor="middle" fill="#FFFFFF" font-size="6.2" font-family="JetBrains Mono">GAN</text>
            <circle cx="46" cy="84" r="11" fill="#252320" stroke="#E2C28E" stroke-width="1.3"/>
            <text x="46" y="86.5" text-anchor="middle" fill="#FFFFFF" font-size="6.2" font-family="JetBrains Mono">ML</text>
            <circle cx="196" cy="28" r="11" fill="#252320" stroke="#E2C28E" stroke-width="1.3"/>
            <text x="196" y="30.5" text-anchor="middle" fill="#FFFFFF" font-size="6.2" font-family="JetBrains Mono">EXT</text>
            <circle cx="196" cy="84" r="11" fill="#252320" stroke="#E8876D" stroke-width="1.3"/>
            <text x="196" y="86.5" text-anchor="middle" fill="#FFFFFF" font-size="6.2" font-family="JetBrains Mono">LLM</text>
          </svg>
        """,
    }
    svg = svgs.get(kind, "")
    if svg:
        st.markdown(f'<div class="accent-wrap">{svg}</div>', unsafe_allow_html=True)


def style_editorial_chart(fig):
    """Style Plotly charts to look crisp, modern, and seamlessly blended with warm charcoal cards."""
    if fig is None:
        return fig
    fig.update_layout(
        paper_bgcolor="rgba(36, 34, 31, 0)",
        plot_bgcolor="rgba(36, 34, 31, 0)",
        font=dict(color="#E8E2D8", family="DM Sans, sans-serif", size=12),
        title=dict(
            font=dict(color="#F7F3EC", family="Fraunces, Georgia, serif", size=17),
            x=0.01,
            xanchor="left",
            pad=dict(b=8),
        ),
        margin=dict(l=28, r=24, t=54, b=46),
        hoverlabel=dict(
            bgcolor="#2C2925",
            bordercolor="#575148",
            font=dict(color="#F7F3EC", family="DM Sans, sans-serif", size=12),
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(0,0,0,0)",
            borderwidth=0,
            font=dict(color="#D6CFC2", size=11.5),
            title_text="",
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        showline=True,
        linecolor="#443F38",
        tickfont=dict(color="#C8C0B4", size=11),
        title_font=dict(color="#B8B0A4", size=11.5),
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="rgba(247, 243, 236, 0.08)",
        griddash="dot",
        zeroline=False,
        showline=False,
        tickfont=dict(color="#C8C0B4", size=11),
        title_font=dict(color="#B8B0A4", size=11.5),
        automargin=True,
    )
    return fig


def render_sim_battle_decision_animation(churn_rate_pct: float = 29.0, active_cohort_str: str = "0"):
    """Seamless, natural, cinematic motion-graphic battle of two competing SIM carriers."""
    del churn_rate_pct, active_cohort_str
    html = """
    <!DOCTYPE html>
    <html>
    <head>
      <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,500;1,400&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: transparent;
          font-family: 'DM Sans', sans-serif;
          color: #FFFFFF;
          overflow: hidden;
        }
        /* Seamlessly blended into #1B1A18 with feathered radial fade — zero box seams */
        .stage {
          position: relative;
          width: 100%;
          max-width: 1040px;
          height: 375px;
          margin: 0 auto;
          background: transparent;
          overflow: hidden;
          display: flex;
          flex-direction: column;
          justify-content: flex-end;
          align-items: center;
          padding-bottom: 12px;
        }
        #battleCanvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          pointer-events: none;
          z-index: 1;
        }
        /* Two Photorealistic 3D Brushed-Metal SIM Cards Positioned by Smooth Physics */
        .sim-shell {
          position: absolute;
          top: 50%;
          z-index: 4;
          display: flex;
          flex-direction: column;
          align-items: center;
          will-change: transform, opacity;
        }
        .sig-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 12px;
          font-family: 'JetBrains Mono', monospace;
          font-size: 9.5px;
          letter-spacing: 0.14em;
          text-transform: uppercase;
          color: #CFC7BA;
        }
        .bars {
          display: inline-flex;
          align-items: flex-end;
          gap: 2.5px;
          height: 11px;
        }
        .b { width: 3px; border-radius: 1px; background: rgba(255,255,255,0.16); transition: background 0.35s ease; }
        .b.on-rust { background: #E8876D; box-shadow: 0 0 6px rgba(232,135,109,0.7); }
        .b.on-gold { background: #E2C28E; box-shadow: 0 0 6px rgba(226,194,142,0.75); }

        .sim {
          width: 218px;
          height: 134px;
          border-radius: 15px;
          clip-path: polygon(0 0, calc(100% - 26px) 0, 100% 26px, 100% 100%, 0 100%);
          padding: 16px 20px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          position: relative;
          overflow: hidden;
        }
        /* Realistic brushed metallic light sweep */
        .sim::after {
          content: '';
          position: absolute;
          top: -30%;
          left: -75%;
          width: 48%;
          height: 160%;
          background: linear-gradient(90deg, transparent, rgba(255,255,255,0.20), transparent);
          transform: skewX(-24deg);
          animation: sheen 5.2s ease-in-out infinite;
          pointer-events: none;
        }
        @keyframes sheen {
          0%, 62% { left: -75%; }
          100% { left: 150%; }
        }

        .sim-a {
          background:
            radial-gradient(circle at 20% 20%, rgba(232, 135, 109, 0.25), transparent 55%),
            linear-gradient(135deg, #5D2922 0%, #371814 55%, #1E1110 100%);
          border: 1px solid rgba(232, 135, 109, 0.55);
          box-shadow: 0 24px 54px rgba(0, 0, 0, 0.62), inset 0 1px 0 rgba(255, 255, 255, 0.14);
          color: #F7F3EC;
        }
        .sim-b {
          background:
            radial-gradient(circle at 80% 20%, rgba(255, 248, 232, 0.45), transparent 52%),
            linear-gradient(135deg, #EAD1A6 0%, #BC9969 52%, #685134 100%);
          border: 1px solid rgba(255, 248, 235, 0.65);
          box-shadow: 0 24px 58px rgba(0, 0, 0, 0.62), 0 0 38px rgba(226, 194, 142, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.45);
          color: #181613;
        }

        .sim-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .chip {
          width: 40px;
          height: 30px;
          border-radius: 5px;
          background: linear-gradient(135deg, #FCF2C9 0%, #D5B37E 52%, #866B44 100%);
          border: 1px solid rgba(20, 18, 15, 0.42);
          position: relative;
          box-shadow: inset 0 1px 1px rgba(255,255,255,0.55);
        }
        .chip::before { content:''; position:absolute; left:0; right:0; top:50%; height:1px; background:rgba(20,18,15,0.38); }
        .chip::after { content:''; position:absolute; top:0; bottom:0; left:50%; width:1px; background:rgba(20,18,15,0.38); }
        .chip-core {
          position: absolute; left: 50%; top: 50%; width: 14px; height: 11px;
          transform: translate(-50%, -50%);
          border: 1px solid rgba(20,18,15,0.35); border-radius: 2px;
        }

        .net-tag {
          font-family: 'JetBrains Mono', monospace;
          font-size: 10px;
          font-weight: 500;
          letter-spacing: 0.1em;
          opacity: 0.9;
        }
        .sim-title { font-size: 14.5px; font-weight: 700; letter-spacing: 0.08em; }
        .sim-sub { font-size: 11px; opacity: 0.82; margin-top: 2px; }

        .caption {
          position: relative;
          z-index: 6;
          font-family: 'Fraunces', serif;
          font-style: italic;
          font-size: 14.5px;
          color: #CFC7BA;
          letter-spacing: 0.01em;
          text-align: center;
          transition: opacity 0.35s ease;
        }
      </style>
    </head>
    <body>
      <div class="stage">
        <canvas id="battleCanvas"></canvas>

        <!-- Carrier A · Legacy 4G -->
        <div class="sim-shell" id="shellA">
          <div class="sig-row">
            <span id="lblA">LEGACY 4G</span>
            <div class="bars" id="barsA">
              <div class="b on-rust" style="height:4px;"></div>
              <div class="b on-rust" style="height:6px;"></div>
              <div class="b" style="height:8px;"></div>
              <div class="b" style="height:11px;"></div>
            </div>
          </div>
          <div class="sim sim-a">
            <div class="sim-top">
              <div class="chip"><div class="chip-core"></div></div>
              <span class="net-tag">4G · LTE</span>
            </div>
            <div>
              <div class="sim-title">CARRIER A</div>
              <div class="sim-sub">Legacy Tariff · ₹699/mo</div>
            </div>
          </div>
        </div>

        <!-- Carrier B · Next-Gen 5G+ -->
        <div class="sim-shell" id="shellB">
          <div class="sig-row">
            <span id="lblB">5G+ NETWORK</span>
            <div class="bars" id="barsB">
              <div class="b on-gold" style="height:4px;"></div>
              <div class="b on-gold" style="height:6px;"></div>
              <div class="b on-gold" style="height:8px;"></div>
              <div class="b on-gold" style="height:11px;"></div>
            </div>
          </div>
          <div class="sim sim-b">
            <div class="sim-top">
              <div class="chip"><div class="chip-core"></div></div>
              <span class="net-tag">5G+ · PRO</span>
            </div>
            <div>
              <div class="sim-title">CARRIER B</div>
              <div class="sim-sub">Smart 5G Plan · ₹449/mo</div>
            </div>
          </div>
        </div>

        <div class="caption" id="cap">Rival telecom plans competing in real time — simulate churn before rollout.</div>
      </div>

      <script>
        const canvas = document.getElementById('battleCanvas');
        const ctx = canvas.getContext('2d');
        const shellA = document.getElementById('shellA');
        const shellB = document.getElementById('shellB');
        const barsA = document.querySelectorAll('#barsA .b');
        const lblA = document.getElementById('lblA');
        const lblB = document.getElementById('lblB');
        const cap = document.getElementById('cap');

        let w = 960, h = 375;
        function resize() {
          w = canvas.width = canvas.parentElement.clientWidth || 960;
          h = canvas.height = canvas.parentElement.clientHeight || 375;
        }
        resize();
        window.addEventListener('resize', resize);

        // Smooth migrating subscriber light particles
        const particles = Array.from({ length: 42 }, (_, i) => ({
          t: Math.random(),
          speed: 0.0028 + Math.random() * 0.0038,
          arc: (Math.random() - 0.5) * 145,
          size: 1.5 + Math.random() * 2.2,
          gold: i % 3 !== 0
        }));

        // Clash spark embers
        const sparks = Array.from({ length: 30 }, () => ({
          x: 0, y: 0, vx: 0, vy: 0, life: 0, gold: true
        }));

        function burstSparks(cx, cy, count) {
          let spawned = 0;
          for (const s of sparks) {
            if (s.life <= 0 && spawned < count) {
              const ang = Math.random() * Math.PI * 2;
              const spd = 1.6 + Math.random() * 4.4;
              s.x = cx; s.y = cy;
              s.vx = Math.cos(ang) * spd;
              s.vy = Math.sin(ang) * spd;
              s.life = 1.0;
              s.gold = Math.random() > 0.35;
              spawned++;
            }
          }
        }

        const CYCLE = 7200;
        let lastPhase = -1;
        const t0 = performance.now();

        function easeInOut(x) {
          return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
        }

        function draw(now) {
          const elapsed = now - t0;
          const p = (elapsed % CYCLE) / CYCLE;
          ctx.clearRect(0, 0, w, h);

          const cx = w * 0.5;
          const cy = h * 0.48;
          const baseSpread = Math.min(245, w * 0.25);

          // Natural damped choreography:
          // 0.00-0.22: poised glide inward
          // 0.22-0.36: dynamic clash 1 + recoil
          // 0.36-0.56: power surge & clash 2 (5G overpowers 4G)
          // 0.56-0.86: Carrier A drifts back (weak signal), Carrier B takes center glow
          // 0.86-1.00: smooth reset
          let ax, ay, arot, aop = 1, bx, by, brot, bscale = 1, clashGlow = 0, beamPower = 0;

          if (p < 0.22) {
            const k = easeInOut(p / 0.22);
            ax = cx - baseSpread + k * 52;
            bx = cx + baseSpread - k * 52;
            ay = cy + Math.sin(elapsed * 0.003) * 5;
            by = cy - Math.sin(elapsed * 0.003) * 5;
            arot = -6 + k * 4;
            brot = 6 - k * 4;
          } else if (p < 0.36) {
            const k = (p - 0.22) / 0.14;
            const hit = Math.sin(k * Math.PI);
            ax = cx - baseSpread + 52 + hit * 54;
            bx = cx + baseSpread - 52 - hit * 54;
            ay = cy - hit * 6;
            by = cy - hit * 6;
            arot = -2 + hit * 7;
            brot = 2 - hit * 7;
            clashGlow = hit;
            if (lastPhase !== 1 && k > 0.35) { burstSparks(cx, cy, 14); lastPhase = 1; }
          } else if (p < 0.58) {
            const k = (p - 0.36) / 0.22;
            const surge = Math.sin(k * Math.PI);
            ax = cx - baseSpread + 32 + surge * 38;
            bx = cx + baseSpread - 48 - surge * 64;
            ay = cy + surge * 4;
            by = cy - surge * 8;
            arot = -5 + surge * 5;
            brot = 5 - surge * 8;
            beamPower = Math.pow(surge, 0.7);
            clashGlow = surge * 1.15;
            if (lastPhase !== 2 && k > 0.4) { burstSparks(cx - 20, cy, 20); lastPhase = 2; }
          } else if (p < 0.86) {
            const k = Math.min(1, easeInOut((p - 0.58) / 0.14));
            ax = cx - baseSpread - k * 44;
            bx = cx + baseSpread - 48 - k * 52;
            ay = cy + k * 14;
            by = cy - k * 8;
            arot = -6 - k * 9;
            brot = 2 * (1 - k);
            aop = 1 - k * 0.42;
            bscale = 1 + k * 0.06;
            beamPower = Math.max(0, 1 - k * 1.4) * 0.65;
          } else {
            const k = easeInOut((p - 0.86) / 0.14);
            ax = (cx - baseSpread - 44) * (1 - k) + (cx - baseSpread) * k;
            bx = (cx + baseSpread - 100) * (1 - k) + (cx + baseSpread) * k;
            ay = cy + 14 * (1 - k);
            by = cy - 8 * (1 - k);
            arot = -15 * (1 - k) + -6 * k;
            brot = 6 * k;
            aop = 0.58 + k * 0.42;
            bscale = 1.06 - k * 0.06;
            lastPhase = 0;
          }

          // Update signal indicators & clean non-overlapping caption
          const weak = p >= 0.52 && p < 0.90;
          barsA.forEach((b, i) => { b.className = 'b' + (i < (weak ? 1 : 2) ? ' on-rust' : ''); });
          lblA.textContent = weak ? 'WEAK SIGNAL' : 'LEGACY 4G';
          lblB.textContent = weak ? 'SUBSCRIBER WON' : '5G+ NETWORK';
          cap.textContent = weak
            ? 'Higher speed & better value pull subscribers from Legacy 4G to Next-Gen 5G.'
            : 'Rival telecom plans competing in real time — simulate churn before rollout.';

          // Position both realistic SIM cards smoothly around center
          shellA.style.left = (ax - 109) + 'px';
          shellA.style.transform = `translateY(${ay - h * 0.5 - 82}px) rotate(${arot}deg)`;
          shellA.style.opacity = aop.toFixed(2);

          shellB.style.left = (bx - 109) + 'px';
          shellB.style.transform = `translateY(${by - h * 0.5 - 82}px) rotate(${brot}deg) scale(${bscale.toFixed(3)})`;

          // 1. Sleek Ambient Electromagnetic Signal Waves between carriers
          for (let wIdx = 0; wIdx < 3; wIdx++) {
            ctx.beginPath();
            const startX = ax + 70;
            const endX = bx - 70;
            const steps = 40;
            for (let i = 0; i <= steps; i++) {
              const u = i / steps;
              const x = startX + (endX - startX) * u;
              const env = Math.sin(u * Math.PI);
              const amp = (10 + beamPower * 22 + wIdx * 5) * env;
              const freq = 7 + wIdx * 2.5;
              const y = cy + Math.sin(u * freq - elapsed * (0.0045 + wIdx * 0.0012) + wIdx) * amp;
              if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }
            const grad = ctx.createLinearGradient(startX, cy, endX, cy);
            grad.addColorStop(0, `rgba(232, 135, 109, ${0.18 + beamPower * 0.35})`);
            grad.addColorStop(0.5, `rgba(226, 194, 142, ${0.32 + beamPower * 0.55})`);
            grad.addColorStop(1, `rgba(105, 189, 180, ${0.22 + beamPower * 0.35})`);
            ctx.strokeStyle = grad;
            ctx.lineWidth = wIdx === 1 ? 2.2 : 1.2;
            ctx.stroke();
          }

          // 2. Clean Luminous Collision Lens Flare + Concentric Shockwave Ring
          if (clashGlow > 0.04) {
            const g = ctx.createRadialGradient(cx, cy, 2, cx, cy, 88 * clashGlow + 20);
            g.addColorStop(0, `rgba(255, 248, 232, ${clashGlow * 0.72})`);
            g.addColorStop(0.35, `rgba(226, 194, 142, ${clashGlow * 0.35})`);
            g.addColorStop(1, 'rgba(226, 194, 142, 0)');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(cx, cy, 88 * clashGlow + 20, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = `rgba(226, 194, 142, ${clashGlow * 0.55})`;
            ctx.lineWidth = 1.6;
            ctx.beginPath();
            ctx.arc(cx, cy, 26 + (1 - clashGlow) * 95, 0, Math.PI * 2);
            ctx.stroke();
          }

          // 3. Smooth Curved Subscriber Migration Stream (Carrier A -> Carrier B)
          particles.forEach(pt => {
            pt.t += pt.speed * (weak ? 1.55 : 1.0);
            if (pt.t > 1) pt.t = 0;
            const u = pt.t;
            const x0 = ax + 35, y0 = cy;
            const x2 = bx - 35, y2 = cy;
            const x1 = cx, y1 = cy + pt.arc;
            const x = (1 - u) * (1 - u) * x0 + 2 * (1 - u) * u * x1 + u * u * x2;
            const y = (1 - u) * (1 - u) * y0 + 2 * (1 - u) * u * y1 + u * u * y2;
            const alpha = Math.sin(u * Math.PI) * 0.82;
            ctx.fillStyle = pt.gold ? `rgba(226, 194, 142, ${alpha})` : `rgba(105, 189, 180, ${alpha})`;
            ctx.beginPath();
            ctx.arc(x, y, pt.size, 0, Math.PI * 2);
            ctx.fill();
          });

          // 4. Crisp Clash Spark Embers
          for (const s of sparks) {
            if (s.life > 0) {
              s.x += s.vx;
              s.y += s.vy;
              s.vx *= 0.96;
              s.vy *= 0.96;
              s.life -= 0.028;
              if (s.life > 0) {
                ctx.fillStyle = s.gold
                  ? `rgba(247, 232, 196, ${s.life})`
                  : `rgba(232, 135, 109, ${s.life})`;
                ctx.beginPath();
                ctx.arc(s.x, s.y, 1.8 * s.life + 0.6, 0, Math.PI * 2);
                ctx.fill();
              }
            }
          }

          requestAnimationFrame(draw);
        }
        requestAnimationFrame(draw);
      </script>
    </body>
    </html>
    """
    components.html(html, height=385, scrolling=False)
