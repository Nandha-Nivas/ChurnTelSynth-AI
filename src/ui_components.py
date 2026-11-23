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
    box-shadow: none !important;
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
    """Seamless, high-intensity cinematic 3D SIM rivalry with dynamic carrier attribute callouts."""
    del churn_rate_pct, active_cohort_str
    html = """
    <!DOCTYPE html>
    <html>
    <head>
      <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,400;0,500;1,400&family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: transparent;
          font-family: 'DM Sans', sans-serif;
          color: #FFFFFF;
          overflow: hidden;
        }
        /* Seamlessly blended cinema stage — zero borders or edge seams */
        .stage {
          position: relative;
          width: 100%;
          max-width: 1080px;
          height: 445px;
          margin: 0 auto;
          background: transparent;
          overflow: hidden;
          perspective: 1100px;
          display: flex;
          flex-direction: column;
          justify-content: flex-end;
          align-items: center;
          padding-bottom: 12px;
        }
        #camera {
          position: absolute;
          inset: 0;
          transform-style: preserve-3d;
          will-change: transform;
          -webkit-mask-image: radial-gradient(ellipse 92% 86% at 50% 50%, #000 60%, rgba(0,0,0,0.65) 80%, transparent 100%);
          mask-image: radial-gradient(ellipse 92% 86% at 50% 50%, #000 60%, rgba(0,0,0,0.65) 80%, transparent 100%);
        }
        #battleCanvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          pointer-events: none;
          z-index: 2;
        }
        #fgCanvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          pointer-events: none;
          z-index: 6;
        }

        /* Center Battle-Beat Header Pill (never overlaps cards) */
        .clash-pill {
          position: absolute;
          top: 18px;
          left: 50%;
          transform: translateX(-50%);
          z-index: 8;
          font-family: 'JetBrains Mono', monospace;
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.2em;
          text-transform: uppercase;
          color: #F2DAB0;
          background: rgba(24, 22, 19, 0.72);
          border: 1px solid rgba(226, 194, 142, 0.34);
          backdrop-filter: blur(8px);
          padding: 5px 15px;
          border-radius: 999px;
          white-space: nowrap;
          transition: opacity 0.25s ease, transform 0.25s ease, border-color 0.25s ease;
        }

        /* 3D Photorealistic Brushed-Metal SIM Cards with Dynamic Depth-of-Field */
        .sim-shell {
          position: absolute;
          top: 50%;
          z-index: 4;
          display: flex;
          flex-direction: column;
          align-items: center;
          transform-style: preserve-3d;
          will-change: transform, opacity, filter;
        }

        /* Sleek Floating Carrier Attribute Callout Pill (smooth staggered dialogue war) */
        .attr-pill {
          font-family: 'DM Sans', sans-serif;
          font-size: 11.8px;
          font-weight: 600;
          letter-spacing: 0.015em;
          padding: 6px 14px;
          border-radius: 999px;
          margin-bottom: 10px;
          white-space: nowrap;
          backdrop-filter: blur(8px);
          box-shadow: 0 8px 22px rgba(0, 0, 0, 0.45);
          transform: translateY(0) scale(1);
          opacity: 1;
          transition:
            opacity 0.34s cubic-bezier(0.22, 1, 0.36, 1),
            transform 0.38s cubic-bezier(0.22, 1, 0.36, 1),
            border-color 0.3s ease,
            box-shadow 0.3s ease;
        }
        .attr-pill.swap-out {
          opacity: 0 !important;
          transform: translateY(7px) scale(0.94) !important;
        }
        .attr-pill.muted {
          opacity: 0.58;
          transform: translateY(2px) scale(0.97);
        }
        .attr-pill.speaking {
          opacity: 1;
          transform: translateY(-4px) scale(1.04);
        }
        .attr-a {
          background: rgba(54, 24, 20, 0.86);
          border: 1px solid rgba(232, 135, 109, 0.55);
          color: #FFDCD2;
        }
        .attr-a.speaking {
          border-color: rgba(232, 135, 109, 0.95);
          box-shadow: 0 8px 24px rgba(232, 135, 109, 0.25);
        }
        .attr-b {
          background: rgba(46, 38, 25, 0.88);
          border: 1px solid rgba(241, 213, 162, 0.62);
          color: #FFF4DC;
        }
        .attr-b.speaking {
          border-color: rgba(255, 236, 194, 0.98);
          box-shadow: 0 8px 26px rgba(241, 213, 162, 0.30);
        }

        .sig-row {
          display: flex;
          align-items: center;
          gap: 8px;
          margin-bottom: 10px;
          font-family: 'JetBrains Mono', monospace;
          font-size: 9.5px;
          letter-spacing: 0.16em;
          text-transform: uppercase;
          color: #D8D0C3;
          text-shadow: 0 2px 10px rgba(0,0,0,0.75);
        }
        .bars {
          display: inline-flex;
          align-items: flex-end;
          gap: 2.5px;
          height: 11px;
        }
        .b { width: 3px; border-radius: 1px; background: rgba(255,255,255,0.16); transition: background 0.3s ease, box-shadow 0.3s ease; }
        .b.on-rust { background: #E8876D; box-shadow: 0 0 8px rgba(232,135,109,0.85); }
        .b.on-gold { background: #F1D5A2; box-shadow: 0 0 9px rgba(241,213,162,0.9); }

        .sim {
          width: 226px;
          height: 138px;
          border-radius: 16px;
          clip-path: polygon(0 0, calc(100% - 28px) 0, 100% 28px, 100% 100%, 0 100%);
          padding: 16px 20px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          position: relative;
          overflow: hidden;
          backface-visibility: hidden;
        }
        .sim::before {
          content: '';
          position: absolute;
          inset: 0;
          background: repeating-linear-gradient(
            115deg,
            rgba(255,255,255,0.025) 0px,
            rgba(255,255,255,0.025) 1px,
            transparent 1px,
            transparent 4px
          );
          pointer-events: none;
        }
        .sim::after {
          content: '';
          position: absolute;
          top: -35%;
          left: -85%;
          width: 52%;
          height: 175%;
          background: linear-gradient(90deg, transparent, rgba(255,252,240,0.32), transparent);
          transform: skewX(-24deg);
          animation: studioSweep 3.8s cubic-bezier(0.22, 1, 0.36, 1) infinite;
          pointer-events: none;
        }
        @keyframes studioSweep {
          0%, 48% { left: -85%; }
          100% { left: 160%; }
        }

        .sim-a {
          background:
            radial-gradient(circle at 18% 18%, rgba(232, 135, 109, 0.34), transparent 56%),
            linear-gradient(138deg, #692D24 0%, #3A1814 52%, #1D100F 100%);
          border: 1px solid rgba(232, 135, 109, 0.62);
          box-shadow:
            0 28px 62px rgba(0, 0, 0, 0.75),
            0 0 30px rgba(232, 135, 109, 0.16),
            inset 0 1px 1px rgba(255, 228, 218, 0.24);
          color: #F7F3EC;
        }
        .sim-b {
          background:
            radial-gradient(circle at 82% 16%, rgba(255, 250, 236, 0.62), transparent 50%),
            linear-gradient(138deg, #F4DDB3 0%, #C4A06E 48%, #6B5233 100%);
          border: 1px solid rgba(255, 249, 236, 0.82);
          box-shadow:
            0 30px 70px rgba(0, 0, 0, 0.75),
            0 0 46px rgba(226, 194, 142, 0.28),
            inset 0 1px 2px rgba(255, 255, 255, 0.65);
          color: #171512;
        }

        .sim-top {
          display: flex;
          justify-content: space-between;
          align-items: center;
          position: relative;
          z-index: 2;
        }
        .chip {
          width: 42px;
          height: 31px;
          border-radius: 5px;
          background: linear-gradient(135deg, #FFF5D2 0%, #D9B680 48%, #83663E 100%);
          border: 1px solid rgba(20, 18, 15, 0.45);
          position: relative;
          box-shadow: inset 0 1px 1px rgba(255,255,255,0.65), 0 1px 3px rgba(0,0,0,0.35);
        }
        .chip::before { content:''; position:absolute; left:0; right:0; top:50%; height:1px; background:rgba(20,18,15,0.4); }
        .chip::after { content:''; position:absolute; top:0; bottom:0; left:50%; width:1px; background:rgba(20,18,15,0.4); }
        .chip-core {
          position: absolute; left: 50%; top: 50%; width: 15px; height: 11px;
          transform: translate(-50%, -50%);
          border: 1px solid rgba(20,18,15,0.38); border-radius: 2px;
        }

        .net-tag {
          font-family: 'JetBrains Mono', monospace;
          font-size: 10px;
          font-weight: 600;
          letter-spacing: 0.12em;
          opacity: 0.92;
        }
        .sim-meta { position: relative; z-index: 2; }
        .sim-title { font-size: 15px; font-weight: 700; letter-spacing: 0.09em; }
        .sim-sub { font-size: 11.2px; opacity: 0.84; margin-top: 2px; }

        .caption {
          position: relative;
          z-index: 8;
          font-family: 'Fraunces', serif;
          font-style: italic;
          font-size: 14.5px;
          color: #CFC7BA;
          letter-spacing: 0.015em;
          text-align: center;
          text-shadow: 0 2px 12px rgba(0,0,0,0.8);
          transition: opacity 0.35s ease;
        }
      </style>
    </head>
    <body>
      <div class="stage">
        <div class="clash-pill" id="clashPill">SIGNAL CLASH · ROUND 01</div>

        <div id="camera">
          <canvas id="battleCanvas"></canvas>

          <!-- Carrier A · Legacy 4G -->
          <div class="sim-shell" id="shellA">
            <div class="attr-pill attr-a" id="attrA">“I have loyal customers!”</div>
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
              <div class="sim-meta">
                <div class="sim-title">CARRIER A</div>
                <div class="sim-sub">Legacy Tariff · ₹699/mo</div>
              </div>
            </div>
          </div>

          <!-- Carrier B · Next-Gen 5G+ -->
          <div class="sim-shell" id="shellB">
            <div class="attr-pill attr-b" id="attrB">“I have stronger 5G signal!”</div>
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
              <div class="sim-meta">
                <div class="sim-title">CARRIER B</div>
                <div class="sim-sub">Smart 5G Plan · ₹449/mo</div>
              </div>
            </div>
          </div>

          <canvas id="fgCanvas"></canvas>
        </div>

        <div class="caption" id="cap">Rival telecom plans fighting head-to-head for every subscriber.</div>
      </div>

      <script>
        const bgCanvas = document.getElementById('battleCanvas');
        const bg = bgCanvas.getContext('2d');
        const fgCanvas = document.getElementById('fgCanvas');
        const fg = fgCanvas.getContext('2d');
        const cam = document.getElementById('camera');
        const shellA = document.getElementById('shellA');
        const shellB = document.getElementById('shellB');
        const attrA = document.getElementById('attrA');
        const attrB = document.getElementById('attrB');
        const clashPill = document.getElementById('clashPill');
        const barsA = document.querySelectorAll('#barsA .b');
        const lblA = document.getElementById('lblA');
        const lblB = document.getElementById('lblB');
        const cap = document.getElementById('cap');

        let w = 1000, h = 445;
        function resize() {
          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          w = bgCanvas.parentElement.clientWidth || 1000;
          h = bgCanvas.parentElement.clientHeight || 445;
          [bgCanvas, fgCanvas].forEach(c => {
            c.width = Math.round(w * dpr);
            c.height = Math.round(h * dpr);
            c.getContext('2d').setTransform(dpr, 0, 0, dpr, 0, 0);
          });
        }
        resize();
        window.addEventListener('resize', resize);

        // Cinema atmospheric dust motes
        const motes = Array.from({ length: 36 }, () => ({
          x: Math.random(),
          y: Math.random(),
          r: 0.8 + Math.random() * 2.1,
          vx: (Math.random() - 0.5) * 0.00028,
          vy: -0.00010 - Math.random() * 0.00022,
          phase: Math.random() * Math.PI * 2,
          warm: Math.random() > 0.35
        }));

        // Luminous subscriber comet streams (A -> B)
        const comets = Array.from({ length: 34 }, (_, i) => ({
          t: Math.random(),
          speed: 0.0038 + Math.random() * 0.0048,
          arc: (Math.random() - 0.5) * 155,
          size: 1.4 + Math.random() * 2.0,
          gold: i % 3 !== 0
        }));

        // High-velocity impact sparks
        const sparks = Array.from({ length: 68 }, () => ({
          x: 0, y: 0, px: 0, py: 0, vx: 0, vy: 0, life: 0, gold: true
        }));

        // Expanding optical shockwave rings
        const rings = [];

        function triggerImpact(cx, cy, count, radiusScale) {
          rings.push({ x: cx, y: cy, r: 10, maxR: 165 * radiusScale, alpha: 0.95, w: 2.2 });
          rings.push({ x: cx, y: cy, r: 6, maxR: 112 * radiusScale, alpha: 0.72, w: 1.3 });
          rings.push({ x: cx, y: cy, r: 4, maxR: 68 * radiusScale, alpha: 0.55, w: 1.0 });
          let spawned = 0;
          for (const s of sparks) {
            if (s.life <= 0 && spawned < count) {
              const ang = Math.random() * Math.PI * 2;
              const spd = 3.2 + Math.random() * 8.2;
              s.x = s.px = cx; s.y = s.py = cy;
              s.vx = Math.cos(ang) * spd;
              s.vy = Math.sin(ang) * spd * 0.78;
              s.life = 1.0;
              s.gold = Math.random() > 0.32;
              spawned++;
            }
          }
        }

        // Draw jagged high-voltage plasma/signal lightning arc between two points
        function drawLightning(ctx, x1, y1, x2, y2, jitter, color, width) {
          const segs = 12;
          ctx.beginPath();
          ctx.moveTo(x1, y1);
          for (let i = 1; i < segs; i++) {
            const u = i / segs;
            const env = Math.sin(u * Math.PI);
            const lx = x1 + (x2 - x1) * u;
            const ly = y1 + (y2 - y1) * u + (Math.random() - 0.5) * jitter * env;
            ctx.lineTo(lx, ly);
          }
          ctx.lineTo(x2, y2);
          ctx.strokeStyle = color;
          ctx.lineWidth = width;
          ctx.stroke();
        }

        const CYCLE = 11600;
        let lastBeat = -1;
        let lastLineKey = '';
        let t0 = null;
        let prevNow = null;

        // Smooth animated text swap helper (cross-fade + gentle lift)
        function smoothSwap(el, text, clsToSet) {
          if (el.dataset.txt === text) {
            if (clsToSet) el.className = clsToSet;
            return;
          }
          el.dataset.txt = text;
          el.classList.add('swap-out');
          setTimeout(() => {
            el.textContent = text;
            if (clsToSet) el.className = clsToSet;
            else el.classList.remove('swap-out');
          }, 180);
        }

        // Staggered back-and-forth Dialogue War timeline (8 crisp conversational turns across 11.6s)
        const DIALOGUE_BEATS = [
          { at: 0.00, speaker: 'a', pill: 'ROUND 01 · LOYALTY VS SIGNAL', a: '“I have loyal customers!”', b: '“Full-bar 5G+ incoming…”', cap: 'Carrier A defends legacy loyalty as Carrier B enters with next-gen 5G+.' },
          { at: 0.11, speaker: 'b', pill: 'ROUND 01 · LOYALTY VS SIGNAL', a: '“I have loyal customers!”', b: '“Loyalty fades when calls drop!”', cap: 'Carrier B strikes first — poor signal quickly erodes even longtime loyalty.' },
          { at: 0.24, speaker: 'a', pill: 'ROUND 02 · TARIFF & SPEED WAR', a: '“We’ve been trusted for years!”', b: '“Loyalty fades when calls drop!”', cap: 'Carrier A counters with brand history as tariff pressure builds.' },
          { at: 0.35, speaker: 'b', pill: 'ROUND 02 · TARIFF & SPEED WAR', a: '“We’ve been trusted for years!”', b: '“₹449 Unlimited 5G · Full speed!”', cap: 'Smarter pricing and faster throughput collide head-on in the center.' },
          { at: 0.48, speaker: 'a', pill: 'FINAL CLASH · CHURN BREAKPOINT', a: '“Wait — keep your old SIM!”', b: '“₹449 Unlimited 5G · Full speed!”', cap: 'Legacy 4G fights to hold on as usage demand climbs.' },
          { at: 0.58, speaker: 'b', pill: 'FINAL CLASH · CHURN BREAKPOINT', a: '“Wait — keep your old SIM!”', b: '“Zero buffering · Zero complaints!”', cap: 'Superior network quality tips the balance in a full-power signal surge.' },
          { at: 0.71, speaker: 'a', pill: 'SUBSCRIBER MIGRATION · CHURN EVENT', a: '“Signal lost… customer churned.”', b: '“Zero buffering · Zero complaints!”', cap: 'Dropped bars and high tariffs push subscribers out of Legacy 4G.' },
          { at: 0.79, speaker: 'b', pill: 'SUBSCRIBER MIGRATION · CHURN EVENT', a: '“Signal lost… customer churned.”', b: '“Switched! New loyal subscriber.”', cap: 'Better signal & value win the subscriber — model every churn scenario before rollout.' }
        ];

        function ease(x) {
          const c = Math.max(0, Math.min(1, x));
          return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
        }
        function bezierPt(u, x0, y0, x1, y1, x2, y2) {
          const m = 1 - u;
          return [m * m * x0 + 2 * m * u * x1 + u * u * x2, m * m * y0 + 2 * m * u * y1 + u * u * y2];
        }

        // Continuous damped state (eliminates ANY frame jumps between phases!)
        const S = {
          init: false,
          ax: 0, ay: 0, aRotZ: -5, aRotY: 18, aScale: 1, aOp: 1, aBlur: 0,
          bx: 0, by: 0, bRotZ: 5, bRotY: -18, bScale: 1,
          flare: 0, beam: 0, arcPower: 0, shake: 0
        };

        function draw(now) {
          requestAnimationFrame(draw);
          if (t0 === null) { t0 = now; prevNow = now; }
          const dt = Math.min(0.05, Math.max(0.001, (now - prevNow) / 1000));
          prevNow = now;
          const elapsed = Math.max(0, now - t0);
          const p = (elapsed % CYCLE) / CYCLE;
          bg.clearRect(0, 0, w, h);
          fg.clearRect(0, 0, w, h);

          const cx = w * 0.5;
          const cy = h * 0.55;
          const spread = Math.min(225, w * 0.225);
          const idleFloat = Math.sin(elapsed * 0.0026) * 5;

          // Target pose driven by continuous smooth curves (interpolated smoothly into S)
          let tAx = cx - spread, tAy = cy + idleFloat, tARotZ = -5, tARotY = 18, tAScale = 1, tAOp = 1, tABlur = 0;
          let tBx = cx + spread, tBy = cy - idleFloat, tBRotZ = 5, tBRotY = -18, tBScale = 1;
          let tFlare = 0, tBeam = 0, tArc = 0.14, tShake = 0;

          if (p < 0.24) {
            // Round 1: Poised stance -> sharp inward slam -> fluid recoil
            const k = p / 0.24;
            const hit = Math.sin(Math.max(0, Math.min(1, (k - 0.18) / 0.64)) * Math.PI);
            const lunge = Math.pow(Math.max(0, hit), 1.4);
            tAx = cx - spread + lunge * 102;
            tBx = cx + spread - lunge * 102;
            tAy = cy + idleFloat * (1 - lunge) - lunge * 9;
            tBy = cy - idleFloat * (1 - lunge) - lunge * 9;
            tARotZ = -5 + lunge * 13;
            tBRotZ = 5 - lunge * 13;
            tARotY = 18 - lunge * 15;
            tBRotY = -18 + lunge * 15;
            tFlare = Math.pow(lunge, 2.0) * 1.15;
            tArc = 0.18 + lunge * 0.7;
            tShake = lunge > 0.72 ? (lunge - 0.72) * 15 : 0;
            if (lastBeat !== 1 && k > 0.48) { triggerImpact(cx, cy, 26, 1.05); lastBeat = 1; }
          } else if (p < 0.48) {
            // Round 2: Faster tariff counter-clash with deeper tilt & spark burst
            const k = (p - 0.24) / 0.24;
            const hit = Math.sin(Math.max(0, Math.min(1, (k - 0.14) / 0.70)) * Math.PI);
            const lunge = Math.pow(Math.max(0, hit), 1.25);
            tAx = cx - spread + 10 + lunge * 106;
            tBx = cx + spread - 10 - lunge * 114;
            tAy = cy - lunge * 11 + Math.sin(k * Math.PI * 2) * 5;
            tBy = cy - lunge * 11 - Math.sin(k * Math.PI * 2) * 5;
            tARotZ = -7 + lunge * 16;
            tBRotZ = 7 - lunge * 17;
            tARotY = 20 - lunge * 17;
            tBRotY = -20 + lunge * 17;
            tBScale = 1 + lunge * 0.04;
            tFlare = Math.pow(lunge, 1.8) * 1.35;
            tArc = 0.30 + lunge * 0.85;
            tBeam = lunge * 0.58;
            tShake = lunge > 0.68 ? (lunge - 0.68) * 18 : 0;
            if (lastBeat !== 2 && k > 0.46) { triggerImpact(cx - 8, cy, 36, 1.2); lastBeat = 2; }
          } else if (p < 0.70) {
            // Final Clash: Sustained plasma signal struggle -> 5G+ breakthrough
            const k = (p - 0.48) / 0.22;
            const surge = Math.max(0, Math.sin(k * Math.PI));
            const hum = Math.sin(elapsed * 0.032) * 3.2 * surge;
            tAx = cx - spread + 28 + surge * 62 + hum;
            tBx = cx + spread - 32 - surge * 82 - hum * 0.7;
            tAy = cy + surge * 7;
            tBy = cy - surge * 12;
            tARotZ = -4 + surge * 12;
            tBRotZ = 6 - surge * 15;
            tARotY = 16 + surge * 10;
            tBRotY = -16 + surge * 13;
            tBScale = 1.02 + surge * 0.07;
            tBeam = Math.pow(surge, 0.55);
            tArc = 0.55 + surge * 1.05;
            tFlare = surge * 1.5;
            tShake = surge * 4.8;
            if (lastBeat !== 3 && k > 0.50) { triggerImpact(cx - 24, cy, 52, 1.5); lastBeat = 3; }
          } else if (p < 0.92) {
            // Finale: Smooth shallow depth-of-field rack focus & subscriber stream
            const k = ease((p - 0.70) / 0.14);
            tAx = cx - spread - k * 26;
            tBx = cx + spread - 40 - k * 56;
            tAy = cy + k * 16 + idleFloat * 0.5;
            tBy = cy - k * 9 - idleFloat * 0.7;
            tARotZ = -7 - k * 9;
            tBRotZ = 3 * (1 - k);
            tARotY = 20 + k * 14;
            tBRotY = -12 + k * 8;
            tAScale = 1 - k * 0.11;
            tBScale = 1.03 + k * 0.06;
            tAOp = 1 - k * 0.40;
            tABlur = k * 1.15;
            tBeam = Math.max(0, 1 - k * 1.4) * 0.65;
            tArc = Math.max(0.08, (1 - k * 1.5) * 0.45);
          } else {
            // Silky glide back to opening stance
            const k = ease((p - 0.92) / 0.08);
            tAx = cx - spread - 26 * (1 - k);
            tBx = cx + spread - 96 * (1 - k);
            tAy = cy + 16 * (1 - k) + idleFloat * k;
            tBy = cy - 9 * (1 - k) - idleFloat * k;
            tARotZ = -16 * (1 - k) - 5 * k;
            tBRotZ = 5 * k;
            tARotY = 34 * (1 - k) + 18 * k;
            tBRotY = -4 * (1 - k) - 18 * k;
            tAScale = 0.89 + 0.11 * k;
            tBScale = 1.09 - 0.09 * k;
            tAOp = 0.60 + 0.40 * k;
            tABlur = 1.15 * (1 - k);
            lastBeat = 0;
          }

          // Exponentially damped smoothing (100% jitter-free, frame-rate independent)
          if (!S.init) {
            S.ax = tAx; S.ay = tAy; S.bx = tBx; S.by = tBy; S.init = true;
          } else {
            const f = 1 - Math.exp(-11.5 * dt);
            const fFast = 1 - Math.exp(-16 * dt);
            S.ax += (tAx - S.ax) * f;
            S.ay += (tAy - S.ay) * f;
            S.aRotZ += (tARotZ - S.aRotZ) * f;
            S.aRotY += (tARotY - S.aRotY) * f;
            S.aScale += (tAScale - S.aScale) * f;
            S.aOp += (tAOp - S.aOp) * f;
            S.aBlur += (tABlur - S.aBlur) * f;
            S.bx += (tBx - S.bx) * f;
            S.by += (tBy - S.by) * f;
            S.bRotZ += (tBRotZ - S.bRotZ) * f;
            S.bRotY += (tBRotY - S.bRotY) * f;
            S.bScale += (tBScale - S.bScale) * f;
            S.flare += (tFlare - S.flare) * fFast;
            S.beam += (tBeam - S.beam) * f;
            S.arcPower += (tArc - S.arcPower) * f;
            S.shake += (tShake - S.shake) * fFast;
          }

          const ax = S.ax, ay = S.ay, aRotZ = S.aRotZ, aRotY = S.aRotY, aScale = S.aScale, aOp = S.aOp, aBlur = S.aBlur;
          const bx = S.bx, by = S.by, bRotZ = S.bRotZ, bRotY = S.bRotY, bScale = S.bScale;
          const flare = S.flare, beam = S.beam, arcPower = S.arcPower, shake = S.shake;

          // Resolve active staggered dialogue beat (Carrier A -> Carrier B back-and-forth)
          let activeBeat = DIALOGUE_BEATS[0];
          for (let i = DIALOGUE_BEATS.length - 1; i >= 0; i--) {
            if (p >= DIALOGUE_BEATS[i].at) { activeBeat = DIALOGUE_BEATS[i]; break; }
          }
          const lineKey = activeBeat.at + '|' + activeBeat.speaker;
          if (lineKey !== lastLineKey) {
            lastLineKey = lineKey;
            smoothSwap(clashPill, activeBeat.pill, 'clash-pill');
            smoothSwap(attrA, activeBeat.a, 'attr-pill attr-a ' + (activeBeat.speaker === 'a' ? 'speaking' : 'muted'));
            smoothSwap(attrB, activeBeat.b, 'attr-pill attr-b ' + (activeBeat.speaker === 'b' ? 'speaking' : 'muted'));
            if (cap.textContent !== activeBeat.cap) {
              cap.style.opacity = '0';
              setTimeout(() => { cap.textContent = activeBeat.cap; cap.style.opacity = '1'; }, 170);
            }
          }

          // Smooth harmonic camera tremor (no jerky random jumps)
          const sx = shake > 0.15 ? Math.sin(elapsed * 0.048) * shake : 0;
          const sy = shake > 0.15 ? Math.cos(elapsed * 0.062) * shake * 0.65 : 0;
          cam.style.transform = `translate3d(${sx.toFixed(2)}px, ${sy.toFixed(2)}px, 0)`;

          // Update signal indicators
          const weak = p >= 0.66 && p < 0.94;
          barsA.forEach((b, i) => { b.className = 'b' + (i < (weak ? 1 : 2) ? ' on-rust' : ''); });
          lblA.textContent = weak ? 'SIGNAL DROPPED' : 'LEGACY 4G';
          lblB.textContent = weak ? 'SUBSCRIBER WON' : '5G+ NETWORK';

          // Position both 3D SIM shells cleanly
          shellA.style.left = (ax - 113).toFixed(1) + 'px';
          shellA.style.transform = `translate3d(0, ${(ay - h * 0.5 - 108).toFixed(1)}px, 0) rotateY(${aRotY.toFixed(2)}deg) rotateZ(${aRotZ.toFixed(2)}deg) scale(${aScale.toFixed(3)})`;
          shellA.style.opacity = aOp.toFixed(3);
          shellA.style.filter = aBlur > 0.04 ? `blur(${aBlur.toFixed(2)}px)` : 'none';

          shellB.style.left = (bx - 113).toFixed(1) + 'px';
          shellB.style.transform = `translate3d(0, ${(by - h * 0.5 - 108).toFixed(1)}px, 0) rotateY(${bRotY.toFixed(2)}deg) rotateZ(${bRotZ.toFixed(2)}deg) scale(${bScale.toFixed(3)})`;

          // === BACKGROUND CINEMA LAYER ===
          // 1. Contained Studio Spotlights
          const spotA = bg.createRadialGradient(ax, ay, 8, ax, ay, 148);
          spotA.addColorStop(0, `rgba(232, 135, 109, ${(0.11 + arcPower * 0.06) * aOp})`);
          spotA.addColorStop(0.55, `rgba(232, 135, 109, ${0.03 * aOp})`);
          spotA.addColorStop(1, 'rgba(232, 135, 109, 0)');
          bg.fillStyle = spotA;
          bg.beginPath(); bg.arc(ax, ay, 148, 0, Math.PI * 2); bg.fill();

          const spotB = bg.createRadialGradient(bx, by, 10, bx, by, 168);
          spotB.addColorStop(0, `rgba(226, 194, 142, ${weak ? 0.17 : 0.12 + arcPower * 0.07})`);
          spotB.addColorStop(0.5, `rgba(226, 194, 142, ${weak ? 0.05 : 0.035})`);
          spotB.addColorStop(1, 'rgba(226, 194, 142, 0)');
          bg.fillStyle = spotB;
          bg.beginPath(); bg.arc(bx, by, 168, 0, Math.PI * 2); bg.fill();

          // 2. Studio Horizon + Soft Contact Shadows
          const floorY = cy + 104;
          const horizGrad = bg.createLinearGradient(cx - 380, floorY, cx + 380, floorY);
          horizGrad.addColorStop(0, 'rgba(226, 194, 142, 0)');
          horizGrad.addColorStop(0.5, `rgba(226, 194, 142, ${0.14 + flare * 0.12})`);
          horizGrad.addColorStop(1, 'rgba(226, 194, 142, 0)');
          bg.strokeStyle = horizGrad;
          bg.lineWidth = 1;
          bg.beginPath(); bg.moveTo(cx - 380, floorY); bg.lineTo(cx + 380, floorY); bg.stroke();

          [
            { x: ax, y: floorY + 2, rx: 98 * aScale, col: `rgba(232,135,109,${0.12 * aOp})` },
            { x: bx, y: floorY + 2, rx: 112 * bScale, col: `rgba(226,194,142,${weak ? 0.22 : 0.15})` }
          ].forEach(sh => {
            bg.save();
            bg.translate(sh.x, sh.y);
            bg.scale(1, 0.14);
            const rg = bg.createRadialGradient(0, 0, 4, 0, 0, sh.rx);
            rg.addColorStop(0, sh.col);
            rg.addColorStop(1, 'rgba(0,0,0,0)');
            bg.fillStyle = rg;
            bg.beginPath(); bg.arc(0, 0, sh.rx, 0, Math.PI * 2); bg.fill();
            bg.restore();
          });

          // 3. Cinema Dust Motes
          motes.forEach(m => {
            m.x = (m.x + m.vx + 1) % 1;
            m.y = (m.y + m.vy + 1) % 1;
            const mx = m.x * w, my = m.y * h;
            const edgeFade = Math.sin(m.x * Math.PI) * Math.sin(m.y * Math.PI);
            const twinkle = 0.45 + 0.55 * Math.sin(elapsed * 0.002 + m.phase);
            const alpha = edgeFade * twinkle * 0.36;
            bg.fillStyle = m.warm ? `rgba(241, 213, 162, ${alpha})` : `rgba(105, 189, 180, ${alpha})`;
            bg.beginPath(); bg.arc(mx, my, m.r, 0, Math.PI * 2); bg.fill();
          });

          // 4. Layered Harmonic Electromagnetic Signal Ribbons
          for (let wIdx = 0; wIdx < 4; wIdx++) {
            bg.beginPath();
            const startX = ax + 64;
            const endX = bx - 64;
            const steps = 48;
            for (let i = 0; i <= steps; i++) {
              const u = i / steps;
              const x = startX + (endX - startX) * u;
              const env = Math.sin(u * Math.PI);
              const amp = (12 + beam * 30 + wIdx * 5) * env;
              const freq = 7 + wIdx * 2.4;
              const y = cy + Math.sin(u * freq - elapsed * (0.0065 + wIdx * 0.0016) + wIdx * 1.1) * amp;
              if (i === 0) bg.moveTo(x, y); else bg.lineTo(x, y);
            }
            const grad = bg.createLinearGradient(startX, cy, endX, cy);
            grad.addColorStop(0, `rgba(232, 135, 109, ${0.20 + beam * 0.42})`);
            grad.addColorStop(0.5, `rgba(255, 240, 208, ${0.38 + beam * 0.62})`);
            grad.addColorStop(1, `rgba(105, 189, 180, ${0.24 + beam * 0.42})`);
            bg.strokeStyle = grad;
            bg.lineWidth = wIdx === 1 ? 2.6 : 1.25;
            bg.stroke();
          }

          // 5. Subscriber Migration Comet Trails (Carrier A -> Carrier B)
          comets.forEach(c => {
            c.t += c.speed * (weak ? 1.8 : 1.15);
            if (c.t > 1) c.t = 0;
            const x0 = ax + 38, y0 = cy;
            const x2 = bx - 38, y2 = cy;
            const x1 = cx, y1 = cy + c.arc;
            const [hx, hy] = bezierPt(c.t, x0, y0, x1, y1, x2, y2);
            const [tx, ty] = bezierPt(Math.max(0, c.t - 0.072), x0, y0, x1, y1, x2, y2);
            const alpha = Math.sin(c.t * Math.PI) * (weak ? 0.95 : 0.75);
            const tg = bg.createLinearGradient(tx, ty, hx, hy);
            const rgb = c.gold ? '241, 213, 162' : '105, 189, 180';
            tg.addColorStop(0, `rgba(${rgb}, 0)`);
            tg.addColorStop(1, `rgba(${rgb}, ${alpha})`);
            bg.strokeStyle = tg;
            bg.lineWidth = c.size;
            bg.lineCap = 'round';
            bg.beginPath(); bg.moveTo(tx, ty); bg.lineTo(hx, hy); bg.stroke();

            bg.fillStyle = `rgba(255, 250, 236, ${alpha * 0.95})`;
            bg.beginPath(); bg.arc(hx, hy, c.size * 0.72, 0, Math.PI * 2); bg.fill();
          });

          // === FOREGROUND OPTICAL CINEMA LAYER (Above SIM Cards) ===
          fg.globalCompositeOperation = 'lighter';

          // 6. High-Voltage Signal Clash Lightning Arcs during intense clashes
          if (arcPower > 0.12) {
            const xLeft = ax + 82;
            const xRight = bx - 82;
            const midX = cx - (beam > 0.3 ? 16 : 0);
            drawLightning(fg, xLeft, cy, midX, cy, 34 * arcPower, `rgba(232, 135, 109, ${Math.min(0.85, arcPower * 0.75)})`, 1.7);
            drawLightning(fg, xRight, cy, midX, cy, 38 * arcPower, `rgba(248, 224, 174, ${Math.min(0.95, arcPower * 0.85)})`, 2.0);
            if (arcPower > 0.55) {
              drawLightning(fg, xLeft, cy - 12, xRight, cy + 12, 46 * arcPower, `rgba(255, 250, 232, ${Math.min(0.75, arcPower * 0.55)})`, 1.1);
            }
          }

          // 7. Intense Anamorphic Horizontal Lens Flare + Core Bloom
          if (flare > 0.03) {
            const fx = cx - (beam > 0.25 ? 16 : 0);
            const bloomR = 115 * flare + 24;
            const bloom = fg.createRadialGradient(fx, cy, 2, fx, cy, bloomR);
            bloom.addColorStop(0, `rgba(255, 253, 244, ${Math.min(0.95, flare * 0.82)})`);
            bloom.addColorStop(0.26, `rgba(241, 213, 162, ${Math.min(0.65, flare * 0.42)})`);
            bloom.addColorStop(1, 'rgba(226, 194, 142, 0)');
            fg.fillStyle = bloom;
            fg.beginPath(); fg.arc(fx, cy, bloomR, 0, Math.PI * 2); fg.fill();

            const streakW = Math.min(w * 0.46, 380 * flare + 85);
            const streakGrad = fg.createLinearGradient(fx - streakW, cy, fx + streakW, cy);
            streakGrad.addColorStop(0, 'rgba(241, 213, 162, 0)');
            streakGrad.addColorStop(0.32, `rgba(241, 213, 162, ${Math.min(0.55, flare * 0.36)})`);
            streakGrad.addColorStop(0.5, `rgba(255, 254, 248, ${Math.min(1.0, flare * 0.92)})`);
            streakGrad.addColorStop(0.68, `rgba(241, 213, 162, ${Math.min(0.55, flare * 0.36)})`);
            streakGrad.addColorStop(1, 'rgba(241, 213, 162, 0)');
            fg.fillStyle = streakGrad;
            fg.fillRect(fx - streakW, cy - 1.8, streakW * 2, 3.6);
          }

          // 8. Expanding Triple Optical Shockwave Rings
          for (let i = rings.length - 1; i >= 0; i--) {
            const r = rings[i];
            r.r += (r.maxR - r.r) * 0.13;
            r.alpha *= 0.90;
            if (r.alpha < 0.02) {
              rings.splice(i, 1);
            } else {
              fg.strokeStyle = `rgba(241, 213, 162, ${r.alpha * 0.72})`;
              fg.lineWidth = r.w;
              fg.beginPath(); fg.arc(r.x, r.y, r.r, 0, Math.PI * 2); fg.stroke();
            }
          }

          // 9. High-Velocity Golden & Copper Impact Embers
          for (const s of sparks) {
            if (s.life > 0) {
              s.px = s.x; s.py = s.y;
              s.x += s.vx; s.y += s.vy;
              s.vx *= 0.935; s.vy = s.vy * 0.935 + 0.05;
              s.life -= 0.025;
              if (s.life > 0) {
                fg.strokeStyle = s.gold
                  ? `rgba(255, 244, 212, ${s.life})`
                  : `rgba(232, 135, 109, ${s.life})`;
                fg.lineWidth = 2.0 * s.life + 0.6;
                fg.lineCap = 'round';
                fg.beginPath();
                fg.moveTo(s.px, s.py);
                fg.lineTo(s.x, s.y);
                fg.stroke();
              }
            }
          }
          fg.globalCompositeOperation = 'source-over';
        }
        requestAnimationFrame(draw);
      </script>
    </body>
    </html>
    """
    components.html(html, height=452, scrolling=False)
