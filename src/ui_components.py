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
    """Seamlessly blended, pure-looping comical action-anime battle between two SIM carriers."""
    del churn_rate_pct, active_cohort_str
    html = """
    <!DOCTYPE html>
    <html>
    <head>
      <link href="https://fonts.googleapis.com/css2?family=Bangers&family=Fraunces:ital,wght@0,500;1,500&family=DM+Sans:wght@500;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: transparent;
          font-family: 'DM Sans', sans-serif;
          color: #FFFFFF;
          overflow: hidden;
        }
        /* Seamlessly blended onto the #1B1A18 page — ZERO boxy border! */
        .stage {
          position: relative;
          width: 100%;
          max-width: 1020px;
          height: 390px;
          margin: 0 auto;
          background: radial-gradient(ellipse 68% 62% at 50% 50%, rgba(226, 194, 142, 0.11) 0%, rgba(27, 26, 24, 0) 72%);
          overflow: hidden;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          padding: 12px 24px 10px 24px;
          animation: screenShake 6.8s ease-in-out infinite;
        }

        @keyframes screenShake {
          0%, 22%, 29%, 47%, 55%, 64%, 100% { transform: translate(0, 0); }
          24% { transform: translate(-5px, 3px); }
          26% { transform: translate(5px, -3px); }
          49% { transform: translate(-6px, -4px); }
          51% { transform: translate(6px, 4px); }
          53% { transform: translate(-4px, 2px); }
          60% { transform: translate(-7px, 4px); }
          62% { transform: translate(7px, -4px); }
        }

        #fxCanvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          pointer-events: none;
          z-index: 1;
        }

        .arena {
          position: relative;
          z-index: 4;
          flex: 1;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        /* Anime 5G Kamehameha Energy Beam */
        .beam {
          position: absolute;
          right: calc(50% - 75px);
          height: 34px;
          width: 0px;
          border-radius: 99px;
          background: linear-gradient(180deg, #FFFFFF 0%, #E2C28E 45%, #D4A359 100%);
          box-shadow: 0 0 28px #E2C28E, 0 0 60px rgba(226, 194, 142, 0.75);
          opacity: 0;
          z-index: 5;
          transform-origin: right center;
          animation: fireBeam 6.8s ease-out infinite;
        }
        @keyframes fireBeam {
          0%, 54% { width: 0; opacity: 0; transform: scaleY(0.4); }
          57% { width: 260px; opacity: 1; transform: scaleY(1.25); }
          68% { width: 320px; opacity: 0.95; transform: scaleY(0.95); }
          74% { width: 340px; opacity: 0; transform: scaleY(0.2); }
          100% { width: 0; opacity: 0; }
        }

        /* Comic Impact Burst ("POW!!", "5G K.O.!!") */
        .sfx {
          position: absolute;
          font-family: 'Bangers', 'DM Sans', sans-serif;
          letter-spacing: 0.08em;
          text-transform: uppercase;
          pointer-events: none;
          z-index: 12;
          opacity: 0;
          text-shadow: 3px 3px 0 #181613, -1px -1px 0 #181613;
        }
        .sfx-pow {
          font-size: 46px;
          color: #E2C28E;
          transform: rotate(-10deg) scale(0.3);
          animation: popPow 6.8s cubic-bezier(0.18, 0.89, 0.32, 1.28) infinite;
        }
        .sfx-ko {
          font-size: 52px;
          color: #E8876D;
          left: calc(50% - 250px);
          top: 52px;
          transform: rotate(-14deg) scale(0.3);
          animation: popKo 6.8s cubic-bezier(0.18, 0.89, 0.32, 1.28) infinite;
        }
        @keyframes popPow {
          0%, 21% { opacity: 0; transform: rotate(-10deg) scale(0.2); }
          25% { opacity: 1; transform: rotate(-8deg) scale(1.2); }
          33% { opacity: 0; transform: rotate(-4deg) scale(1.45); }
          47% { opacity: 0; transform: rotate(8deg) scale(0.2); }
          50% { opacity: 1; transform: rotate(10deg) scale(1.3); }
          56% { opacity: 0; transform: rotate(12deg) scale(1.5); }
          100% { opacity: 0; }
        }
        @keyframes popKo {
          0%, 58% { opacity: 0; transform: rotate(-14deg) scale(0.2); }
          63% { opacity: 1; transform: rotate(-10deg) scale(1.18); }
          84% { opacity: 1; transform: rotate(-10deg) scale(1.05); }
          92%, 100% { opacity: 0; transform: rotate(-10deg) scale(0.8); }
        }

        /* Fighter Wrapper (holds HP bar + Speech Bubble + Anime SIM Character) */
        .fighter {
          position: absolute;
          display: flex;
          flex-direction: column;
          align-items: center;
          z-index: 6;
          will-change: transform;
        }
        .fighter-a {
          left: calc(50% - 315px);
          animation: animeLeft 6.8s cubic-bezier(0.22, 0.85, 0.36, 1) infinite;
        }
        .fighter-b {
          right: calc(50% - 315px);
          animation: animeRight 6.8s cubic-bezier(0.22, 0.85, 0.36, 1) infinite;
        }

        @keyframes animeLeft {
          0%   { transform: translate(0px, 0px) rotate(-6deg); opacity: 1; }
          16%  { transform: translate(-20px, -10px) rotate(-12deg) scale(1.02); }
          24%  { transform: translate(92px, -6px) rotate(12deg) scale(1.06); }
          34%  { transform: translate(-12px, 6px) rotate(-10deg); }
          45%  { transform: translate(-24px, -12px) rotate(-14deg); }
          49%  { transform: translate(86px, -4px) rotate(10deg) scale(1.04); }
          59%  { transform: translate(-34px, 4px) rotate(-18deg); }
          67%  { transform: translate(-115px, -38px) rotate(-42deg) scale(0.88); opacity: 0.85; }
          79%  { transform: translate(-130px, 28px) rotate(-64deg) scale(0.84); opacity: 0.62; }
          90%  { transform: translate(-130px, 28px) rotate(-64deg) scale(0.84); opacity: 0.62; }
          100% { transform: translate(0px, 0px) rotate(-6deg); opacity: 1; }
        }

        @keyframes animeRight {
          0%   { transform: translate(0px, 0px) rotate(6deg); }
          16%  { transform: translate(20px, -10px) rotate(12deg) scale(1.02); }
          24%  { transform: translate(-92px, -6px) rotate(-12deg) scale(1.06); }
          34%  { transform: translate(16px, 4px) rotate(8deg); }
          45%  { transform: translate(28px, -14px) rotate(14deg); }
          49%  { transform: translate(-96px, -6px) rotate(-10deg) scale(1.08); }
          56%  { transform: translate(22px, -8px) rotate(6deg) scale(1.1); }
          74%  { transform: translate(-70px, -14px) rotate(0deg) scale(1.1); }
          90%  { transform: translate(-70px, -14px) rotate(0deg) scale(1.1); }
          100% { transform: translate(0px, 0px) rotate(6deg); }
        }

        /* Manga Speech Bubble */
        .bubble {
          font-family: 'Bangers', 'DM Sans', sans-serif;
          font-size: 15px;
          letter-spacing: 0.06em;
          padding: 5px 12px;
          border-radius: 99px;
          margin-bottom: 10px;
          white-space: nowrap;
          position: relative;
          box-shadow: 0 6px 16px rgba(0,0,0,0.45);
        }
        .bubble-a {
          background: #2C1815;
          border: 1.5px solid #E8876D;
          color: #FFD5C8;
        }
        .bubble-b {
          background: #2B2418;
          border: 1.5px solid #E2C28E;
          color: #FFF3DC;
        }

        /* Mini Fighting Game HP / Signal Bar */
        .hp-wrap {
          width: 170px;
          margin-bottom: 8px;
        }
        .hp-meta {
          display: flex;
          justify-content: space-between;
          font-family: 'JetBrains Mono', monospace;
          font-size: 8.5px;
          letter-spacing: 0.08em;
          color: #CFC7BA;
          margin-bottom: 3px;
        }
        .hp-track {
          height: 6px;
          background: #2D2A26;
          border: 1px solid #4A453E;
          border-radius: 99px;
          overflow: hidden;
        }
        .hp-a {
          height: 100%;
          background: linear-gradient(90deg, #E8876D, #C9513E);
          animation: hpDrop 6.8s ease-out infinite;
        }
        .hp-b {
          height: 100%;
          width: 96%;
          background: linear-gradient(90deg, #E2C28E, #69BDB4);
        }
        @keyframes hpDrop {
          0%, 24% { width: 88%; }
          32%, 49% { width: 52%; }
          62%, 90% { width: 10%; }
          100% { width: 88%; }
        }

        /* Expressive Anime SIM Card Bodies */
        .sim {
          width: 204px;
          height: 126px;
          border-radius: 14px;
          clip-path: polygon(0 0, calc(100% - 24px) 0, 100% 24px, 100% 100%, 0 100%);
          padding: 13px 16px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          position: relative;
          box-shadow: 0 22px 44px rgba(0, 0, 0, 0.52);
        }
        .sim-a {
          background: linear-gradient(135deg, #7A332A 0%, #461D18 58%, #251311 100%);
          border: 1.5px solid rgba(232, 135, 109, 0.85);
          color: #FFFFFF;
        }
        .sim-b {
          background: linear-gradient(135deg, #F1D9B0 0%, #C29D6B 55%, #634E32 100%);
          border: 1.5px solid #FFF4DE;
          color: #181613;
          box-shadow: 0 0 34px rgba(226, 194, 142, 0.28), 0 22px 44px rgba(0, 0, 0, 0.5);
        }

        .sim-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
        }
        .chip {
          width: 34px; height: 26px; border-radius: 4px;
          background: linear-gradient(135deg, #FBF0C4 0%, #D4B483 55%, #846A44 100%);
          border: 1px solid rgba(20, 18, 15, 0.45);
          position: relative;
        }
        .chip::before { content:''; position:absolute; left:0; right:0; top:50%; height:1px; background:rgba(20,18,15,0.45); }
        .chip::after { content:''; position:absolute; top:0; bottom:0; left:50%; width:1px; background:rgba(20,18,15,0.45); }

        /* Comical Anime Eyes right on the SIM cards! */
        .face {
          display: flex;
          align-items: center;
          gap: 10px;
        }
        .eye-a {
          width: 14px; height: 9px; background: #FFFFFF; border-radius: 2px 2px 9px 9px;
          position: relative; transform: rotate(16deg); border: 1.5px solid #181613;
        }
        .eye-a.r { transform: rotate(-16deg); }
        .eye-a::after {
          content: ''; position: absolute; width: 5px; height: 5px; background: #181613;
          border-radius: 50%; top: 1px; right: 2px;
        }

        /* Cool Anime Shades on Carrier B 5G! */
        .shades {
          display: flex;
          align-items: center;
          gap: 3px;
        }
        .lens {
          width: 19px; height: 10px;
          background: #181613;
          border-radius: 2px 2px 6px 6px;
          border: 1px solid #E2C28E;
          position: relative;
          overflow: hidden;
        }
        .lens::after {
          content: ''; position: absolute; width: 6px; height: 14px;
          background: rgba(255,255,255,0.45); transform: rotate(24deg); left: 3px; top: -2px;
        }
        .bridge { width: 5px; height: 2px; background: #181613; }

        .sim-name { font-size: 14px; font-weight: 700; letter-spacing: 0.06em; }
        .sim-sub { font-size: 11px; opacity: 0.85; }

        /* Dizzy Anime Stars on Carrier A during K.O. */
        .dizzy {
          position: absolute;
          top: -18px;
          right: 12px;
          font-size: 18px;
          opacity: 0;
          animation: showDizzy 6.8s linear infinite;
        }
        @keyframes showDizzy {
          0%, 60% { opacity: 0; transform: rotate(0deg); }
          66%, 88% { opacity: 1; transform: rotate(360deg); }
          94%, 100% { opacity: 0; }
        }

        .bottom-line {
          position: relative;
          z-index: 4;
          text-align: center;
          font-family: 'Fraunces', serif;
          font-style: italic;
          font-size: 15px;
          color: #CFC7BA;
        }
      </style>
    </head>
    <body>
      <div class="stage">
        <canvas id="fxCanvas"></canvas>

        <div class="arena">
          <div class="sfx sfx-pow" id="sfxPow">CLANG!!</div>
          <div class="sfx sfx-ko">CHURNED!! K.O.</div>
          <div class="beam"></div>

          <!-- Fighter A: Panicking Legacy 4G SIM -->
          <div class="fighter fighter-a">
            <div class="bubble bubble-a" id="bubA">₹699 4G ATTACK!!</div>
            <div class="hp-wrap">
              <div class="hp-meta"><span>LEGACY 4G</span><span>1 BAR</span></div>
              <div class="hp-track"><div class="hp-a"></div></div>
            </div>
            <div class="sim sim-a">
              <div class="dizzy">💫⭐</div>
              <div class="sim-top">
                <div class="chip"></div>
                <div class="face"><div class="eye-a"></div><div class="eye-a r"></div></div>
              </div>
              <div>
                <div class="sim-name">CARRIER A · 4G</div>
                <div class="sim-sub">₹699/mo · Buffering...</div>
              </div>
            </div>
          </div>

          <!-- Fighter B: Cool Anime 5G+ SIM -->
          <div class="fighter fighter-b">
            <div class="bubble bubble-b" id="bubB">TRUE 5G BEAM!!</div>
            <div class="hp-wrap">
              <div class="hp-meta"><span>NEW 5G PLAN</span><span>MAX 5G</span></div>
              <div class="hp-track"><div class="hp-b"></div></div>
            </div>
            <div class="sim sim-b">
              <div class="sim-top">
                <div class="chip"></div>
                <div class="shades"><div class="lens"></div><div class="bridge"></div><div class="lens"></div></div>
              </div>
              <div>
                <div class="sim-name">CARRIER B · 5G+</div>
                <div class="sim-sub">₹449/mo · Unlimited 5G</div>
              </div>
            </div>
          </div>
        </div>

        <div class="bottom-line">When rival telecom plans battle for subscribers — simulate churn before rollout.</div>
      </div>

      <script>
        const canvas = document.getElementById('fxCanvas');
        const ctx = canvas.getContext('2d');
        const bubA = document.getElementById('bubA');
        const bubB = document.getElementById('bubB');
        const sfxPow = document.getElementById('sfxPow');

        let w, h;
        function resize() {
          w = canvas.width = canvas.parentElement.clientWidth || 960;
          h = canvas.height = canvas.parentElement.clientHeight || 390;
        }
        resize();
        window.addEventListener('resize', resize);

        // Anime speedlines + clash sparks
        const rays = Array.from({ length: 34 }, (_, i) => ({
          angle: (i / 34) * Math.PI * 2,
          len: 0.24 + Math.random() * 0.22,
          speed: 0.008 + Math.random() * 0.012
        }));
        const sparks = Array.from({ length: 28 }, () => ({
          x: 0.5, y: 0.5,
          vx: (Math.random() - 0.5) * 8,
          vy: (Math.random() - 0.5) * 6,
          r: 1.5 + Math.random() * 2.5,
          gold: Math.random() > 0.35
        }));

        const CYCLE = 6800;
        const start = performance.now();

        function loop(now) {
          const p = ((now - start) % CYCLE) / CYCLE;
          ctx.clearRect(0, 0, w, h);

          // Update comic dialogue bubbles synced with battle choreography
          if (p < 0.22) {
            bubA.textContent = 'STAY ON ₹699 4G!!';
            bubB.textContent = '₹449 5G — SWITCH!!';
          } else if (p < 0.48) {
            bubA.textContent = 'HOLD MY SIGNAL!!';
            bubB.textContent = 'TURBO 5G SLASH!!';
            sfxPow.textContent = p < 0.35 ? 'CLANG!!' : 'ZAP!!';
          } else if (p < 0.62) {
            bubA.textContent = 'NANI?! 1 BAR?!';
            bubB.textContent = '5G KAMEHAME-WAVE!!';
          } else {
            bubA.textContent = 'GAAAH!! CHURNED!!';
            bubB.textContent = 'SUBSCRIBER WON! ✨';
          }

          // Radiating manga action speedlines (stronger during clash & beam!)
          const intensity = (p > 0.20 && p < 0.72) ? 0.22 : 0.08;
          const cx = w * 0.5, cy = h * 0.5;
          const maxR = Math.hypot(cx, cy);
          rays.forEach(r => {
            r.angle += r.speed * (intensity > 0.15 ? 1.8 : 0.6);
            const r1 = maxR * (0.58 + Math.sin(now * 0.005 + r.angle * 3) * 0.06);
            const r2 = maxR;
            ctx.beginPath();
            ctx.moveTo(cx + Math.cos(r.angle) * r1, cy + Math.sin(r.angle) * r1);
            ctx.lineTo(cx + Math.cos(r.angle) * r2, cy + Math.sin(r.angle) * r2);
            ctx.strokeStyle = `rgba(226, 194, 142, ${intensity})`;
            ctx.lineWidth = 1.2;
            ctx.stroke();
          });

          // Flying golden/coral clash sparks during hits
          const burst = (p > 0.22 && p < 0.35) || (p > 0.48 && p < 0.70);
          sparks.forEach(s => {
            if (burst) {
              s.x += s.vx * 0.003;
              s.y += s.vy * 0.003;
              if (Math.hypot(s.x - 0.5, s.y - 0.5) > 0.45) { s.x = 0.5; s.y = 0.5; }
              ctx.fillStyle = s.gold ? 'rgba(226, 194, 142, 0.85)' : 'rgba(232, 135, 109, 0.85)';
              ctx.beginPath();
              ctx.arc(s.x * w, s.y * h, s.r, 0, Math.PI * 2);
              ctx.fill();
            } else {
              s.x = 0.5; s.y = 0.5;
            }
          });

          requestAnimationFrame(loop);
        }
        requestAnimationFrame(loop);
      </script>
    </body>
    </html>
    """
    components.html(html, height=402, scrolling=False)
