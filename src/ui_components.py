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
  }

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
    """Centered, spacious, button-free looping animation: two SIM carriers clashing with animated signal waves & subscriber flow."""
    del churn_rate_pct, active_cohort_str
    html = """
    <!DOCTYPE html>
    <html>
    <head>
      <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,500;1,400&family=DM+Sans:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
      <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
          background: transparent;
          font-family: 'DM Sans', sans-serif;
          color: #FFFFFF;
          overflow: hidden;
        }
        .stage {
          position: relative;
          width: 100%;
          max-width: 980px;
          height: 365px;
          margin: 0 auto;
          border-radius: 16px;
          border: 1px solid #524C44;
          background:
            radial-gradient(ellipse 65% 65% at 50% 48%, rgba(226, 194, 142, 0.14) 0%, transparent 62%),
            radial-gradient(circle at 22% 52%, rgba(232, 135, 109, 0.08) 0%, transparent 38%),
            radial-gradient(circle at 78% 52%, rgba(105, 189, 180, 0.08) 0%, transparent 38%),
            linear-gradient(180deg, #272420 0%, #1C1A17 100%);
          overflow: hidden;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          padding: 20px 32px;
        }

        /* Background animated 5G signal wave canvas */
        #waveCanvas {
          position: absolute;
          inset: 0;
          width: 100%;
          height: 100%;
          pointer-events: none;
          z-index: 1;
        }

        .top-kicker {
          position: relative;
          z-index: 4;
          text-align: center;
          font-family: 'JetBrains Mono', monospace;
          font-size: 10.5px;
          letter-spacing: 0.18em;
          text-transform: uppercase;
          color: #CFC7BA;
        }

        /* Spacious Centered Battle Arena */
        .arena {
          position: relative;
          z-index: 4;
          flex: 1;
          display: flex;
          align-items: center;
          justify-content: center;
          perspective: 1100px;
        }

        /* Pulsing Signal Ripples Behind Each Carrier */
        .radar {
          position: absolute;
          width: 130px;
          height: 130px;
          border-radius: 50%;
          pointer-events: none;
          opacity: 0;
        }
        .radar-left {
          left: calc(50% - 285px);
          border: 1.5px solid rgba(232, 135, 109, 0.55);
          animation: radarPulse 3.2s ease-out infinite;
        }
        .radar-right {
          right: calc(50% - 285px);
          border: 1.5px solid rgba(226, 194, 142, 0.65);
          animation: radarPulse 2.4s ease-out infinite;
        }
        .radar-right.r2 { animation-delay: 1.2s; }
        @keyframes radarPulse {
          0% { transform: scale(0.7); opacity: 0.7; }
          100% { transform: scale(2.2); opacity: 0; }
        }

        /* Center Golden Clash Shockwaves */
        .clash {
          position: absolute;
          width: 90px;
          height: 90px;
          border-radius: 50%;
          border: 2px solid rgba(226, 194, 142, 0.9);
          box-shadow: 0 0 36px rgba(226, 194, 142, 0.5);
          opacity: 0;
          animation: clashBurst 6s cubic-bezier(0.16, 1, 0.3, 1) infinite;
        }
        .clash.c2 {
          border-color: rgba(232, 135, 109, 0.7);
          animation-delay: 0.15s;
        }
        @keyframes clashBurst {
          0%, 19% { opacity: 0; transform: scale(0.2); }
          25% { opacity: 0.95; transform: scale(0.8); }
          39% { opacity: 0; transform: scale(2.4); }
          49% { opacity: 0; transform: scale(0.2); }
          54% { opacity: 0.95; transform: scale(0.9); }
          69% { opacity: 0; transform: scale(2.6); }
          100% { opacity: 0; transform: scale(0.2); }
        }

        .vs-halo {
          position: absolute;
          font-family: 'Fraunces', serif;
          font-style: italic;
          font-size: 44px;
          color: rgba(226, 194, 142, 0.25);
          user-select: none;
          animation: vsGlow 6s ease-in-out infinite;
        }
        @keyframes vsGlow {
          0%, 100% { transform: scale(0.95); opacity: 0.22; }
          25%, 54% { transform: scale(1.28); opacity: 0.65; color: #E2C28E; }
          76% { transform: scale(0.9); opacity: 0.15; }
        }

        /* Two Spacious Metallic 3D SIM Cards (Never Clipped!) */
        .sim {
          position: absolute;
          width: 214px;
          height: 132px;
          border-radius: 15px;
          clip-path: polygon(0 0, calc(100% - 26px) 0, 100% 26px, 100% 100%, 0 100%);
          padding: 16px 20px;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          box-shadow: 0 26px 52px rgba(0, 0, 0, 0.55);
          will-change: transform;
        }
        /* Subtle animated metallic specular glint */
        .sim::after {
          content: '';
          position: absolute;
          top: -20%;
          left: -70%;
          width: 45%;
          height: 140%;
          background: linear-gradient(90deg, transparent, rgba(255,255,255,0.22), transparent);
          transform: skewX(-24deg);
          animation: glint 4.8s ease-in-out infinite;
          pointer-events: none;
        }
        @keyframes glint {
          0%, 60% { left: -70%; }
          100% { left: 145%; }
        }

        .sim-left {
          left: calc(50% - 315px);
          background: linear-gradient(135deg, #743229 0%, #441D18 58%, #251311 100%);
          border: 1px solid rgba(232, 135, 109, 0.72);
          color: #FFFFFF;
          animation: battleLeft 6s cubic-bezier(0.22, 0.85, 0.36, 1) infinite;
        }
        .sim-right {
          right: calc(50% - 315px);
          background: linear-gradient(135deg, #ECD2A8 0%, #B99768 55%, #5D4A30 100%);
          border: 1px solid rgba(255, 255, 255, 0.65);
          color: #181613;
          animation: battleRight 6s cubic-bezier(0.22, 0.85, 0.36, 1) infinite;
        }

        @keyframes battleLeft {
          0%   { transform: translateX(0px) translateY(0px) rotate(-8deg) rotateY(14deg); opacity: 1; }
          18%  { transform: translateX(-18px) translateY(-6px) rotate(-13deg) rotateY(18deg); }
          25%  { transform: translateX(88px) translateY(-4px) rotate(5deg) rotateY(4deg) scale(1.04); }
          36%  { transform: translateX(-8px) translateY(3px) rotate(-10deg) rotateY(14deg); }
          48%  { transform: translateX(-20px) translateY(-5px) rotate(-13deg) rotateY(16deg); }
          54%  { transform: translateX(80px) translateY(-2px) rotate(4deg) rotateY(6deg); }
          72%  { transform: translateX(-52px) translateY(20px) rotate(-22deg) rotateY(22deg) scale(0.92); opacity: 0.52; }
          88%  { transform: translateX(-52px) translateY(20px) rotate(-22deg) rotateY(22deg) scale(0.92); opacity: 0.52; }
          100% { transform: translateX(0px) translateY(0px) rotate(-8deg) rotateY(14deg); opacity: 1; }
        }

        @keyframes battleRight {
          0%   { transform: translateX(0px) translateY(0px) rotate(8deg) rotateY(-14deg); }
          18%  { transform: translateX(18px) translateY(-6px) rotate(13deg) rotateY(-18deg); }
          25%  { transform: translateX(-88px) translateY(-4px) rotate(-5deg) rotateY(-4deg) scale(1.04); }
          36%  { transform: translateX(8px) translateY(2px) rotate(9deg) rotateY(-12deg); }
          48%  { transform: translateX(22px) translateY(-6px) rotate(14deg) rotateY(-18deg); }
          54%  { transform: translateX(-96px) translateY(-5px) rotate(-7deg) rotateY(-4deg) scale(1.06); }
          72%  { transform: translateX(-142px) translateY(-8px) rotate(0deg) rotateY(0deg) scale(1.08); box-shadow: 0 28px 64px rgba(226, 194, 142, 0.36); }
          88%  { transform: translateX(-142px) translateY(-8px) rotate(0deg) rotateY(0deg) scale(1.08); box-shadow: 0 28px 64px rgba(226, 194, 142, 0.36); }
          100% { transform: translateX(0px) translateY(0px) rotate(8deg) rotateY(-14deg); }
        }

        .sim-top { display: flex; justify-content: space-between; align-items: center; }
        .chip {
          width: 40px; height: 31px; border-radius: 5px;
          background: linear-gradient(135deg, #FBF0C4 0%, #D4B483 55%, #846A44 100%);
          border: 1px solid rgba(20, 18, 15, 0.45);
          position: relative;
        }
        .chip::before { content:''; position:absolute; left:0; right:0; top:50%; height:1px; background:rgba(20,18,15,0.45); }
        .chip::after { content:''; position:absolute; top:0; bottom:0; left:50%; width:1px; background:rgba(20,18,15,0.45); }
        .net { font-family:'JetBrains Mono',monospace; font-size:10.5px; font-weight:500; letter-spacing:0.08em; }
        .name { font-size:15px; font-weight:600; letter-spacing:0.08em; }
        .plan { font-size:11.5px; opacity:0.84; margin-top:2px; }

        .caption {
          position: relative;
          z-index: 4;
          text-align: center;
          font-family: 'Fraunces', serif;
          font-style: italic;
          font-size: 15.5px;
          color: #E5DFD5;
        }
      </style>
    </head>
    <body>
      <div class="stage">
        <canvas id="waveCanvas"></canvas>
        <div class="top-kicker">TELECOM CARRIER COMPETITION · LIVE SUBSCRIBER FLOW</div>

        <div class="arena">
          <div class="radar radar-left"></div>
          <div class="radar radar-right"></div>
          <div class="radar radar-right r2"></div>
          <div class="vs-halo">vs</div>
          <div class="clash"></div>
          <div class="clash c2"></div>

          <div class="sim sim-left">
            <div class="sim-top"><div class="chip"></div><span class="net">4G · LTE</span></div>
            <div>
              <div class="name">CARRIER A</div>
              <div class="plan">Legacy Plan · ₹699/mo</div>
            </div>
          </div>

          <div class="sim sim-right">
            <div class="sim-top"><div class="chip"></div><span class="net">5G+ · PRO</span></div>
            <div>
              <div class="name">CARRIER B</div>
              <div class="plan">New 5G Plan · ₹449/mo</div>
            </div>
          </div>
        </div>

        <div class="caption">Competing telecom plans fighting for subscribers across signal quality, usage, and pricing.</div>
      </div>

      <script>
        const c = document.getElementById('waveCanvas');
        const ctx = c.getContext('2d');
        let w, h;
        function resize() {
          w = c.width = c.parentElement.clientWidth || 900;
          h = c.height = c.parentElement.clientHeight || 365;
        }
        resize();
        window.addEventListener('resize', resize);

        // Floating subscriber orbs drifting from left (legacy carrier) toward right (new 5G carrier)
        const orbs = Array.from({ length: 24 }, (_, i) => ({
          x: Math.random(),
          y: 0.25 + Math.random() * 0.5,
          vx: 0.0008 + Math.random() * 0.0014,
          r: 1.8 + Math.random() * 2.2,
          phase: Math.random() * Math.PI * 2,
          gold: i % 3 !== 0
        }));

        let t = 0;
        function draw() {
          t += 0.018;
          ctx.clearRect(0, 0, w, h);

          // Flowing dual 5G signal ribbons
          for (let wave = 0; wave < 2; wave++) {
            ctx.beginPath();
            for (let x = 0; x <= w; x += 10) {
              const nx = x / w;
              const amp = wave === 0 ? 18 : 12;
              const y = h * 0.54 + Math.sin(nx * 6.5 + t * (wave === 0 ? 1.1 : -0.8) + wave) * amp;
              if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
            }
            ctx.strokeStyle = wave === 0 ? 'rgba(226, 194, 142, 0.16)' : 'rgba(105, 189, 180, 0.12)';
            ctx.lineWidth = 1.4;
            ctx.stroke();
          }

          // Subscriber orbs migrating across carriers
          orbs.forEach(o => {
            o.x += o.vx;
            if (o.x > 0.94) { o.x = 0.06; o.y = 0.25 + Math.random() * 0.5; }
            const px = o.x * w;
            const py = o.y * h + Math.sin(t * 1.4 + o.phase) * 9;
            const alpha = Math.sin(o.x * Math.PI) * 0.72;
            ctx.fillStyle = o.gold ? `rgba(226, 194, 142, ${alpha})` : `rgba(232, 135, 109, ${alpha})`;
            ctx.beginPath();
            ctx.arc(px, py, o.r, 0, Math.PI * 2);
            ctx.fill();
          });

          requestAnimationFrame(draw);
        }
        draw();
      </script>
    </body>
    </html>
    """
    components.html(html, height=378, scrolling=False)
