"""Build a publication-grade Word project report (ChurnTelSynth_AI_Project_Report.docx).

Generates crisp high-DPI matplotlib diagrams and charts from live project metrics
and compiles a formally structured academic/engineering report (cover page,
running headers/footers with page numbers, shaded tables, callout boxes, and
cohesive technical prose — completely eliminating the slide/PPT look).

Run with:
    python -m src.build_report
"""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import pandas as pd
from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = PROJECT_ROOT / "reports" / "figures"
REPORT_DOCX_PATH = PROJECT_ROOT / "ChurnTelSynth_AI_Project_Report.docx"
QUALITY_REPORT_PATH = PROJECT_ROOT / "reports" / "synthetic_quality_report.json"
METRICS_PATH = PROJECT_ROOT / "models" / "churn_metrics.json"
CHURN_MODEL_PATH = PROJECT_ROOT / "models" / "churn_model.pkl"

NAVY_HEX = "0F172A"
SLATE_HEX = "1E293B"
ACCENT_HEX = "0284C7"
LIGHT_BG_HEX = "F1F5F9"
CALLOUT_BG_HEX = "EFF6FF"
BORDER_HEX = "CBD5E1"

NAVY_RGB = RGBColor(15, 23, 42)
ACCENT_RGB = RGBColor(2, 132, 199)
MUTED_RGB = RGBColor(100, 116, 139)
BODY_RGB = RGBColor(30, 41, 59)


def _generate_architecture_diagram(out_path: Path) -> Path:
    """Create a clean vector-style system and hybrid API architecture figure."""
    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=220)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.4)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")

    ax.text(
        5.25, 5.08,
        "ChurnTelSynth AI v2.0 — Multi-Tier Hybrid API & 3D Analytics Architecture",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#0F172A",
    )

    def box(x, y, w, h, title, subtitle, bg, edge, title_color="#0F172A"):
        rect = patches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.06,rounding_size=0.14",
            linewidth=1.5, edgecolor=edge, facecolor=bg,
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color=title_color)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center", fontsize=7.6, color="#334155")

    def arrow(x1, y1, x2, y2, color="#475569"):
        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=2, shrinkB=2),
        )

    # Tier 1: Presentation Layer
    box(0.4, 3.65, 3.0, 1.05, "Editorial Telecom Web UI", "Warm Obsidian & Sand Theme\nTop Nav · SIM Churn Animation", "#E0F2FE", "#0284C7")
    box(3.85, 3.65, 2.8, 1.05, "FastAPI REST Server", "/api/v1/generate · /predict\n/evaluate · /ai-scenario · /docs", "#EDE9FE", "#6366F1")
    box(7.1, 3.65, 3.0, 1.05, "External API Ecosystem", "Gemini / OpenAI / Groq LLM\nWorld Bank & RandomUser APIs", "#FCE7F3", "#DB2777")

    # Tier 2: Core ML & Generative Services
    box(0.4, 1.95, 3.0, 1.15, "Scalable Generative Engine", "CTGAN Chunked Sampling (50k)\nHybrid API + Parametric Engine", "#ECFDF5", "#059669")
    box(3.85, 1.95, 2.8, 1.15, "Churn Risk Classifier", "Random Forest Pipeline\n87.2% Acc · 0.943 ROC-AUC", "#FEF3C7", "#D97706")
    box(7.1, 1.95, 3.0, 1.15, "Fidelity & Diagnostics", "Live KS · TVD · Correlation\nEnd-to-End Health Checks", "#F1F5F9", "#475569")

    # Tier 3: Persistence Layer
    box(0.4, 0.35, 9.7, 1.0, "Data, Model & Verification Artifact Layer",
        "data/processed/telecom_cleaned.csv (5k baseline)  |  models/ctgan_model.pkl  |  models/churn_model.pkl  |  reports/synthetic_quality_report.json  |  pytest Suite",
        "#0F172A", "#0F172A", title_color="#F8FAFC")
    # Fix subtitle color on dark bar
    ax.texts[-1].set_color("#CBD5E1")

    # Connections
    arrow(3.4, 4.18, 3.85, 4.18, "#0284C7")
    arrow(3.85, 4.02, 3.4, 4.02, "#6366F1")
    arrow(6.65, 4.18, 7.1, 4.18, "#6366F1")
    arrow(7.1, 4.02, 6.65, 4.02, "#DB2777")

    arrow(1.9, 3.65, 1.9, 3.12, "#059669")
    arrow(5.25, 3.65, 5.25, 3.12, "#D97706")
    arrow(8.6, 3.65, 8.6, 3.12, "#475569")

    arrow(1.9, 1.95, 1.9, 1.38, "#0F172A")
    arrow(5.25, 1.95, 5.25, 1.38, "#0F172A")
    arrow(8.6, 1.95, 8.6, 1.38, "#0F172A")

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=220, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _generate_ks_chart(report: dict, out_path: Path) -> Path:
    """Create a publication-style KS statistics bar chart."""
    items = sorted(report["ks_statistics"].items(), key=lambda kv: kv[1]["statistic"])
    features = [k.replace("_", " ").title() for k, _ in items]
    values = [v["statistic"] for _, v in items]
    avg_ks = float(np.mean(values))

    fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=200)
    colors = ["#0284C7" if v <= avg_ks else "#6366F1" for v in values]
    bars = ax.barh(features, values, color=colors, height=0.62, edgecolor="#0F172A", linewidth=0.4)
    ax.axvline(avg_ks, color="#E11D48", linestyle="--", linewidth=1.4, label=f"Mean KS = {avg_ks:.4f}")
    for bar, val in zip(bars, values):
        ax.text(val + 0.006, bar.get_y() + bar.get_height() / 2, f"{val:.4f}", va="center", fontsize=8.5, color="#0F172A", fontweight="bold")
    ax.set_xlim(0, max(values) * 1.2)
    ax.set_xlabel("Two-Sample Kolmogorov-Smirnov (KS) Statistic (Lower = Closer Distribution)", fontsize=9.5, color="#1E293B")
    ax.set_title("Numerical Distribution Fidelity Across All 8 Telecom Features", fontsize=11.5, fontweight="bold", color="#0F172A", pad=12)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="#F8FAFC", edgecolor="#CBD5E1")
    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _generate_model_performance_chart(metrics: dict, out_path: Path) -> Path:
    """Dual-panel chart: Classifier metrics comparison + Top Random Forest feature importances."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.3), dpi=200)

    metric_names = ["Accuracy", "Precision", "Recall", "F1 Score"]
    keys = ["accuracy", "precision", "recall", "f1_score"]
    orig_vals = [metrics["original_test"][k] for k in keys]
    synth_vals = [metrics["synthetic_evaluation"][k] for k in keys]

    x = np.arange(len(metric_names))
    w = 0.36
    b1 = ax1.bar(x - w / 2, orig_vals, w, label="Original Held-Out Test", color="#0284C7")
    b2 = ax1.bar(x + w / 2, synth_vals, w, label="Synthetic Exploratory", color="#6366F1")
    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.018, f"{h:.2f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    ax1.set_ylim(0, 1.08)
    ax1.set_xticks(x)
    ax1.set_xticklabels(metric_names, fontsize=9)
    ax1.set_ylabel("Score", fontsize=9.5)
    ax1.set_title("Random Forest Performance Metrics", fontsize=11, fontweight="bold", color="#0F172A")
    ax1.grid(axis="y", linestyle=":", alpha=0.5)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(fontsize=8, loc="upper right")

    model = joblib.load(CHURN_MODEL_PATH)
    prep = model.named_steps["preprocessor"]
    clf = model.named_steps["classifier"]
    names = [n.replace("numerical__", "").replace("categorical__", "").replace("_", " ").title() for n in prep.get_feature_names_out()]
    imp = pd.Series(clf.feature_importances_, index=names).sort_values(ascending=False).head(8).sort_values()

    ax2.barh(imp.index, imp.values, color="#0D9488", height=0.62)
    for idx, val in enumerate(imp.values):
        ax2.text(val + 0.005, idx, f"{val:.3f}", va="center", fontsize=8, fontweight="bold", color="#0F172A")
    ax2.set_xlim(0, imp.values.max() * 1.22)
    ax2.set_xlabel("Gini Feature Importance", fontsize=9.5)
    ax2.set_title("Top 8 Churn Predictive Features", fontsize=11, fontweight="bold", color="#0F172A")
    ax2.grid(axis="x", linestyle=":", alpha=0.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out_path


def _generate_segment_churn_chart(report: dict, out_path: Path) -> Path:
    """Compare observed churn rates by Plan Type and Network Quality."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.2, 4.0), dpi=200)

    for ax, group_key, title in [
        (ax1, "plan_type", "Churn Rate by Plan Type (%)"),
        (ax2, "network_quality", "Churn Rate by Network Quality (%)"),
    ]:
        df = pd.DataFrame(report["churn_rates_by_group"][group_key])
        piv = df.pivot(index="Group", columns="Dataset", values="Churn Percentage").fillna(0)
        x = np.arange(len(piv.index))
        w = 0.36
        cols = list(piv.columns)
        colors = ["#0F172A", "#0284C7"]
        for i, col in enumerate(cols[:2]):
            offset = -w / 2 if i == 0 else w / 2
            bars = ax.bar(x + offset, piv[col].values, w, label=col, color=colors[i])
            for bar in bars:
                h = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2, h + 1.0, f"{h:.1f}%", ha="center", va="bottom", fontsize=8, fontweight="bold")
        ax.set_xticks(x)
        ax.set_xticklabels(piv.index, fontsize=9)
        ax.set_ylim(0, max(piv.values.max() * 1.22, 45))
        ax.set_ylabel("Churn Rate (%)", fontsize=9)
        ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A")
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(fontsize=7.5)

    fig.tight_layout()
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return out_path


# ---------- python-docx OOXML Helpers ----------

def _set_cell_shading(cell, hex_color: str):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_cell_margins(cell, top=100, bottom=100, left=140, right=140):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def _set_table_borders(table, border_color: str = BORDER_HEX):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{border_color}"/>'
        f'  <w:bottom w:val="single" w:sz="8" w:space="0" w:color="{NAVY_HEX}"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>'
        f'  <w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def _add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def _add_styled_heading(doc: Document, text: str, level: int = 1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(6)
        pPr = p._p.get_or_add_pPr()
        pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="10" w:space="4" w:color="{ACCENT_HEX}"/></w:pBdr>')
        pPr.append(pBdr)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(15)
        run.font.bold = True
        run.font.color.rgb = NAVY_RGB
    else:
        p.paragraph_format.space_before = Pt(11)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.color.rgb = ACCENT_RGB
    return p


def _add_body(doc: Document, text: str, bold_prefix: str | None = None, space_after: int = 6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.18
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.font.name = "Calibri"
        r0.font.size = Pt(10.5)
        r0.font.bold = True
        r0.font.color.rgb = NAVY_RGB
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = BODY_RGB
    return p


def _add_callout(doc: Document, title: str, body: str):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    cell.width = Inches(6.5)
    _set_cell_shading(cell, CALLOUT_BG_HEX)
    _set_cell_margins(cell, top=140, bottom=140, left=200, right=180)
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'  <w:left w:val="single" w:sz="24" w:space="0" w:color="{ACCENT_HEX}"/>'
        f'  <w:top w:val="none"/><w:right w:val="none"/><w:bottom w:val="none"/>'
        f'</w:tcBorders>'
    ))
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r_title = p.add_run(title)
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(10.5)
    r_title.font.bold = True
    r_title.font.color.rgb = NAVY_RGB

    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.15
    r_body = p2.add_run(body)
    r_body.font.name = "Calibri"
    r_body.font.size = Pt(9.8)
    r_body.font.color.rgb = BODY_RGB

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def _add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None):
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    for j, text in enumerate(headers):
        cell = hdr_row.cells[j]
        if col_widths:
            cell.width = Inches(col_widths[j])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        _set_cell_shading(cell, NAVY_HEX)
        _set_cell_margins(cell, top=100, bottom=100, left=110, right=110)
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(255, 255, 255)

    for i, row_vals in enumerate(rows):
        row = table.rows[i + 1]
        bg = LIGHT_BG_HEX if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_vals):
            cell = row.cells[j]
            if col_widths:
                cell.width = Inches(col_widths[j])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if bg != "FFFFFF":
                _set_cell_shading(cell, bg)
            _set_cell_margins(cell, top=80, bottom=80, left=110, right=110)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.2)
            r.font.color.rgb = BODY_RGB
            if j == 0:
                r.font.bold = True

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)
    return table


def _add_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 6.3):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(3)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    r = p_cap.add_run(caption)
    r.font.name = "Calibri"
    r.font.size = Pt(9)
    r.font.italic = True
    r.font.color.rgb = MUTED_RGB


def build_report(output_path: Path = REPORT_DOCX_PATH) -> Path:
    """Generate figures and compile the full redesigned Word report."""
    with QUALITY_REPORT_PATH.open("r", encoding="utf-8") as f:
        quality = json.load(f)
    with METRICS_PATH.open("r", encoding="utf-8") as f:
        metrics = json.load(f)

    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig_arch = _generate_architecture_diagram(FIGURES_DIR / "fig1_architecture.png")
    fig_ks = _generate_ks_chart(quality, FIGURES_DIR / "fig2_ks_fidelity.png")
    fig_perf = _generate_model_performance_chart(metrics, FIGURES_DIR / "fig3_model_performance.png")
    fig_seg = _generate_segment_churn_chart(quality, FIGURES_DIR / "fig4_segment_churn.png")

    doc = Document()

    # Page setup: clean 0.9" margins
    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.95)
        section.right_margin = Inches(0.95)
        section.different_first_page_header_footer = True

        # Running Header (pages 2+)
        hdr = section.header
        hp = hdr.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = hp.add_run("ChurnTelSynth AI v2.0  |  Technical Project Report")
        hr.font.name = "Calibri"
        hr.font.size = Pt(8.5)
        hr.font.color.rgb = MUTED_RGB

        # Running Footer with page number
        ftr = section.footer
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fr1 = fp.add_run("ChurnTelSynth AI — Synthetic Telecom Data & Churn Intelligence   ·   Page ")
        fr1.font.name = "Calibri"
        fr1.font.size = Pt(8.5)
        fr1.font.color.rgb = MUTED_RGB
        fr_num = fp.add_run()
        fr_num.font.name = "Calibri"
        fr_num.font.size = Pt(8.5)
        fr_num.font.bold = True
        fr_num.font.color.rgb = NAVY_RGB
        _add_page_number_field(fr_num)

    # ================= COVER PAGE =================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    bcell = banner.cell(0, 0)
    bcell.width = Inches(6.6)
    _set_cell_shading(bcell, NAVY_HEX)
    _set_cell_margins(bcell, top=360, bottom=360, left=300, right=300)

    bp0 = bcell.paragraphs[0]
    bp0.paragraph_format.space_after = Pt(6)
    br0 = bp0.add_run("TECHNICAL PROJECT REPORT  ·  VERSION 2.0")
    br0.font.name = "Calibri"
    br0.font.size = Pt(10)
    br0.font.bold = True
    br0.font.color.rgb = RGBColor(56, 189, 248)

    bp1 = bcell.add_paragraph()
    bp1.paragraph_format.space_after = Pt(8)
    br1 = bp1.add_run("ChurnTelSynth AI")
    br1.font.name = "Calibri"
    br1.font.size = Pt(30)
    br1.font.bold = True
    br1.font.color.rgb = RGBColor(255, 255, 255)

    bp2 = bcell.add_paragraph()
    bp2.paragraph_format.space_after = Pt(0)
    br2 = bp2.add_run(
        "Scalable Synthetic Telecom Usage Generation (10k–50k+ Cohorts), "
        "Hybrid REST & AI API Architecture, and Interactive Churn Intelligence Platform"
    )
    br2.font.name = "Calibri"
    br2.font.size = Pt(13)
    br2.font.color.rgb = RGBColor(203, 213, 225)

    doc.add_paragraph().paragraph_format.space_after = Pt(18)

    _add_callout(
        doc,
        "Executive Overview",
        "ChurnTelSynth AI addresses privacy and data-scarcity bottlenecks in telecommunications churn modeling by combining "
        "a trained Conditional Tabular Generative Adversarial Network (CTGAN) with a production FastAPI REST microservice, "
        "live external telemetry APIs (World Bank Open Data & RandomUser.me), optional multi-provider LLM scenario synthesis "
        "(Google Gemini, OpenAI, Groq), and a Random Forest churn prediction pipeline (87.20% held-out accuracy; 0.9432 ROC-AUC). "
        "Unlike static 5,000-row prototypes, Version 2.0 dynamically synthesizes 10,000 to 50,000+ brand-new subscriber records "
        "and presents them inside an interactive Three.js WebGL 3D analytics studio.",
    )

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    _add_styled_table(
        doc,
        ["Project Metadata", "Specification"],
        [
            ["Project Title", "ChurnTelSynth AI — Synthetic Telecom Usage & Churn Generator"],
            ["System Version", "v2.0 (Hybrid REST/AI API + 50k Scalable Generator + Editorial Luxury UI)"],
            ["Domain", "Telecommunications Analytics, Generative AI (CTGAN), Predictive ML"],
            ["Synthesis Capacity", "10 to 50,000+ Brand-New Records per Request (Batched CTGAN & Hybrid API)"],
            ["API Integrations", "FastAPI REST Server, World Bank Telecom API, RandomUser API, Gemini/OpenAI/Groq LLM"],
            ["Classification Model", "Random Forest Pipeline (Accuracy: 87.20% | Precision: 75.80% | Recall: 82.07% | ROC-AUC: 94.32%)"],
            ["Core Stack", "Python 3.12, PyTorch, CTGAN, Scikit-learn, FastAPI, Uvicorn, Streamlit, Plotly 3D, Three.js"],
            ["Report Date", date.today().strftime("%B %d, %Y")],
        ],
        col_widths=[2.1, 4.5],
    )

    doc.add_page_break()

    # ================= TABLE OF CONTENTS & ABSTRACT =================
    _add_styled_heading(doc, "Table of Contents", level=1)
    toc_rows = [
        ["1", "Introduction & Problem Statement", "Privacy challenges, static 5k limits, and project objectives"],
        ["2", "System Architecture & Hybrid API Design", "Multi-tier architecture, FastAPI endpoints, external API integrations"],
        ["3", "Data Engineering & Scalable Generation (10k–50k+)", "13-column schema, chunked CTGAN sampling, API demographic calibration"],
        ["4", "Machine Learning Churn Prediction & AI Retention", "Random Forest pipeline, label alignment, AI retention playbooks"],
        ["5", "Editorial Luxury UI & SIM Churn Animation", "Warm obsidian & sand palette, top navbar, SIM ejection narrative"],
        ["6", "Experimental Results & Statistical Fidelity", "KS statistics, TVD, Pearson correlation, segment churn evaluation"],
        ["7", "Verification, Automated Testing & Deployment", "End-to-end connection diagnostics, pytest suite, startup instructions"],
        ["8", "Limitations, Future Scope & Conclusion", "Methodological transparency, privacy roadmap, final conclusions"],
    ]
    _add_styled_table(doc, ["Sec.", "Chapter Title", "Key Topics Covered"], toc_rows, col_widths=[0.6, 2.5, 3.5])

    _add_styled_heading(doc, "Abstract", level=1)
    _add_body(
        doc,
        "Telecommunications operators rely heavily on predictive analytics to identify subscribers likely to discontinue service "
        "(churn). However, real subscriber billing, call detail records, and support logs contain personally identifiable and "
        "commercially sensitive information governed by strict privacy compliance frameworks. Consequently, data science teams "
        "and academic researchers frequently lack large, realistic datasets needed to stress-test churn classifiers across novel "
        "tariff plans or regional network conditions.",
    )
    _add_body(
        doc,
        "This report presents ChurnTelSynth AI v2.0, an end-to-end synthetic telecom intelligence platform. Building upon a "
        "cleaned 5,000-row baseline schema, the platform eliminates fixed-size dataset ceilings by integrating a chunked CTGAN "
        "neural generator, a live FastAPI REST microservice, real-time external public REST APIs (World Bank Telecom Indicators "
        "and RandomUser.me demographic telemetry), and multi-provider Large Language Model (LLM) scenario synthesis. The platform "
        "generates 10,000 to 50,000+ genuinely new, schema-validated subscriber records on demand, predicts individual churn "
        "probabilities using a trained Random Forest pipeline, evaluates live statistical fidelity (KS, TVD, Pearson correlation), "
        "and delivers an immersive 3D WebGL interactive experience.",
    )

    # ================= SECTION 1 =================
    _add_styled_heading(doc, "1. Introduction & Problem Statement", level=1)
    _add_body(
        doc,
        "Customer churn represents one of the highest revenue-leakage drivers in modern wireless telecommunications, where "
        "acquiring a new subscriber costs five to seven times more than retaining an existing customer. Predictive churn models "
        "enable proactive retention offers, yet training and demonstrating these pipelines requires representative tabular "
        "datasets capturing realistic interactions among tariff tier, data consumption, network quality, service complaints, "
        "payment delays, and tenure.",
    )
    _add_body(
        doc,
        "Earlier prototypes commonly suffer from two critical engineering limitations: (1) reliance on a static, pre-generated "
        "5,000-row CSV file that merely slices existing rows rather than synthesizing new subscriber cohorts at 10,000+ scale, "
        "and (2) monolithic single-script interfaces lacking REST API connectivity, external telemetry integration, or dynamic "
        "fidelity verification on newly generated datasets. ChurnTelSynth AI v2.0 resolves both limitations through a decoupled "
        "hybrid API architecture and a scalable neural generation engine.",
    )

    _add_styled_heading(doc, "1.1 Core Project Objectives", level=2)
    objectives = [
        ("Scalable Brand-New Data Synthesis (10k–50k+): ", "Sample arbitrary volumes of completely novel telecom customer profiles from CTGAN latent space and API-calibrated generators without ever slicing static 5,000-row CSVs."),
        ("Hybrid REST & External API Architecture: ", "Provide a documented FastAPI REST server alongside live public telemetry APIs (World Bank, RandomUser.me) and pluggable LLM APIs (Google Gemini, OpenAI, Groq) with offline-safe smart fallbacks."),
        ("High-Accuracy Churn Risk Inference: ", "Deploy a reproducible scikit-learn Random Forest pipeline with interactive probability gauges and tailored AI retention action plans."),
        ("Live Statistical Fidelity Benchmarking: ", "Quantify synthetic realism using Kolmogorov-Smirnov (KS) distance, Total Variation Distance (TVD), Pearson correlation error, and group-level churn comparisons on both benchmark and live-generated 10k+ cohorts."),
        ("Immersive 3D WebGL Analytics Studio: ", "Deliver a futuristic dark Cyber-Telecom web interface featuring Three.js 3D animations, 3D Plotly cluster/surface visualizations, and an integrated Connection Diagnostics hub."),
    ]
    for prefix, desc in objectives:
        _add_body(doc, desc, bold_prefix=prefix, space_after=4)

    # ================= SECTION 2 =================
    _add_styled_heading(doc, "2. System Architecture & Hybrid API Design", level=1)
    _add_body(
        doc,
        "ChurnTelSynth AI v2.0 adopts a modular three-tier software architecture that decouples visual presentation from "
        "generative neural inference, predictive machine learning, and external REST API orchestration. All services remain "
        "operable in both standalone microservice mode (Streamlit communicating with FastAPI over HTTP) and zero-setup embedded "
        "mode (automatic in-process fallback when only the Streamlit UI is launched).",
    )
    _add_figure(doc, fig_arch, "Figure 1: Multi-tier software and Hybrid API architecture of ChurnTelSynth AI v2.0.", width_inches=6.4)

    _add_styled_heading(doc, "2.1 FastAPI REST Microservice Endpoints", level=2)
    _add_body(
        doc,
        "The backend service (src/api_server.py) is built with FastAPI and Pydantic v2 validation, exposing interactive OpenAPI "
        "Swagger documentation at /docs. External applications, automated test suites, or the Streamlit frontend can programmatically "
        "generate 10,000–50,000+ rows in JSON or downloadable CSV stream format.",
    )
    _add_styled_table(
        doc,
        ["Method", "Endpoint", "Primary Function & Payload Scope"],
        [
            ["GET", "/api/v1/health", "Verifies service liveness, model presence, supported modes, and 50,000-row capacity."],
            ["GET", "/api/v1/schema", "Returns the 13-column telecom schema, valid numeric bounds, categories, and scenario presets."],
            ["GET", "/api/v1/connections", "Executes end-to-end health checks across local models, datasets, FastAPI, public APIs, and LLMs."],
            ["GET", "/api/v1/external/telecom-metrics", "Fetches live World Bank India cellular penetration indicators and RandomUser demographic seeds."],
            ["POST", "/api/v1/ai-scenario", "Converts natural-language market prompts into structured distribution-shift JSON via LLM or Smart Engine."],
            ["POST", "/api/v1/generate", "Generates 10 to 50,000 brand-new synthetic records (CTGAN, Hybrid API, or Parametric) as JSON or CSV."],
            ["POST", "/api/v1/predict", "Runs Random Forest churn inference with auto-label alignment and AI retention strategy output."],
            ["POST", "/api/v1/evaluate", "Computes KS, TVD, Pearson correlation, and validation metrics on saved or live-generated cohorts."],
        ],
        col_widths=[0.75, 2.15, 3.7],
    )

    _add_styled_heading(doc, "2.2 External Public & Generative AI API Integrations", level=2)
    _add_body(
        doc,
        "To ensure newly generated 10k–50k+ datasets reflect realistic macro-telecom context rather than repeating a closed "
        "5,000-row seed, src/api_integrations.py connects three complementary external API layers: (1) RandomUser.me Public REST "
        "API provides live demographic age/gender priors that gently calibrate freshly sampled cohorts; (2) World Bank Open Data "
        "REST API streams official India mobile cellular subscription metrics (indicator IT.CEL.SETS.P2) onto the executive "
        "dashboard; and (3) a unified HTTPS LLM connector supports Google Gemini, OpenAI, and Groq APIs for natural-language "
        "scenario engineering and customer retention playbooks, backed by a deterministic Built-in Smart Engine when offline.",
    )

    # ================= SECTION 3 =================
    _add_styled_heading(doc, "3. Data Engineering & Scalable Generation (10k–50k+)", level=1)
    _add_body(
        doc,
        "Every subscriber record conforms strictly to a validated 13-column telecom schema defined centrally in src/schema.py. "
        "Preprocessing (src/data_preprocessing.py) imputes missing numerics via column medians, strips string whitespace, removes "
        "duplicate customer identifiers, clips numeric bounds, and strips customer_id prior to CTGAN training so the generative "
        "network models purely behavioral and demographic distributions.",
    )
    _add_styled_table(
        doc,
        ["Column Name", "Data Type", "Valid Domain / Range", "Behavioral Role"],
        [
            ["customer_id", "String (Unique)", "CT000001+ / S00001+", "Unique subscriber identifier (excluded from ML features)"],
            ["age", "Integer", "18 – 80 years", "Demographic profile calibrated with live API priors"],
            ["gender", "Categorical", "Female, Male, Other", "Subscriber demographic balance"],
            ["plan_type", "Categorical", "Prepaid, Postpaid (Basic/Std/Prem)", "Tariff tier governing recharge & data usage"],
            ["network_quality", "Categorical", "Poor, Average (Fair), Good", "Signal QoS strongly linked to complaint rates"],
            ["monthly_recharge", "Integer (₹)", "₹149 – ₹1,499", "Monthly ARPU billing tier"],
            ["internet_usage_gb", "Float (GB)", "0.0 – 150.0 GB", "Monthly mobile data traffic volume"],
            ["call_minutes", "Integer (min)", "0 – 2,000 min", "Monthly voice usage volume"],
            ["complaints", "Integer", "0 – 10", "Service dissatisfaction count (top churn driver)"],
            ["customer_tenure", "Integer (mo)", "1 – 120 months", "Account longevity; early tenure elevates risk"],
            ["payment_delay_days", "Integer (days)", "0 – 30 days", "Billing friction indicator"],
            ["customer_support_calls", "Integer", "0 – 15", "Support escalation frequency"],
            ["churn", "Binary Target", "Yes, No", "Observed or synthesized subscriber attrition status"],
        ],
        col_widths=[1.45, 1.0, 1.85, 2.3],
    )

    _add_styled_heading(doc, "3.1 Multi-Engine Synthesis Architecture Beyond 5,000 Rows", level=2)
    _add_body(
        doc,
        "CTGAN (Conditional Tabular GAN) learns a mode-specific Gaussian mixture representation for continuous features and a "
        "conditional generator for imbalanced discrete columns. During inference, sampling draws fresh latent Gaussian vectors "
        "z ~ N(0, I) through the trained PyTorch generator network, producing mathematically novel records rather than copying "
        "training rows. In Version 2.0, src/synthetic_generator.py supports three selectable engines up to 50,000 rows per run: "
        "(1) Pure CTGAN Neural Network with automatic 10,000-row chunked batching for stable memory usage; (2) Hybrid API + CTGAN "
        "combining neural sampling with AI-generated telecom market shift parameters (e.g., 5G tariff hike, Tier-2 congestion "
        "outage, loyalty bundles) and RandomUser.me demographic calibration; and (3) Fast Parametric + Live Public API for sub-second "
        "generation of massive 50,000-row stress-test cohorts. Every generated cohort undergoes strict post-generation verification "
        "confirming zero NaN values, 100% unique customer IDs, exact 13-column schema alignment, and strict numeric range adherence.",
    )

    # ================= SECTION 4 =================
    _add_styled_heading(doc, "4. Machine Learning Churn Prediction & AI Retention", level=1)
    _add_body(
        doc,
        "The predictive engine (src/churn_prediction.py) wraps a ColumnTransformer (OneHotEncoder with unknown-category resilience "
        "for discrete attributes and numeric passthrough) together with a balanced 100-tree RandomForestClassifier into a single "
        "serialized scikit-learn Pipeline (models/churn_model.pkl). Training uses a stratified 80/20 split (4,000 training / 1,000 "
        "held-out test subscribers) verified for zero customer_id overlap.",
    )
    _add_styled_table(
        doc,
        ["Evaluation Metric", "Original Held-Out Test (1,000 rows)", "Synthetic Exploratory (5,000 rows)", "Delta (Synth − Orig)"],
        [
            ["Accuracy", f"{metrics['original_test']['accuracy']:.4f} (87.20%)", f"{metrics['synthetic_evaluation']['accuracy']:.4f} (65.96%)", f"{metrics['synthetic_evaluation']['accuracy'] - metrics['original_test']['accuracy']:+.4f}"],
            ["Precision", f"{metrics['original_test']['precision']:.4f} (75.80%)", f"{metrics['synthetic_evaluation']['precision']:.4f} (46.10%)", f"{metrics['synthetic_evaluation']['precision'] - metrics['original_test']['precision']:+.4f}"],
            ["Recall", f"{metrics['original_test']['recall']:.4f} (82.07%)", f"{metrics['synthetic_evaluation']['recall']:.4f} (40.09%)", f"{metrics['synthetic_evaluation']['recall'] - metrics['original_test']['recall']:+.4f}"],
            ["F1 Score", f"{metrics['original_test']['f1_score']:.4f} (78.81%)", f"{metrics['synthetic_evaluation']['f1_score']:.4f} (42.89%)", f"{metrics['synthetic_evaluation']['f1_score'] - metrics['original_test']['f1_score']:+.4f}"],
            ["ROC-AUC", f"{metrics['original_test']['roc_auc']:.4f} (94.32%)", "N/A (exploratory)", "—"],
        ],
        col_widths=[1.4, 1.85, 1.85, 1.5],
    )
    _add_figure(doc, fig_perf, "Figure 2: Random Forest classification performance and top predictive telecom features.", width_inches=6.4)
    _add_body(
        doc,
        "Beyond raw classification probability, the Churn Prediction Studio integrates an interactive neon radial risk gauge "
        "and an AI Retention Playbook generator that synthesizes three specific, telemetry-driven retention interventions "
        "(e.g., priority Tier-2 callback for high complaint counts, Wi-Fi calling credit for poor signal quality, or flexible "
        "auto-pay grace offers for payment delays).",
    )

    # ================= SECTION 5 =================
    _add_styled_heading(doc, "5. Editorial Luxury User Interface & Interactive SIM Churn Animation", level=1)
    _add_body(
        doc,
        "The Streamlit frontend (app.py and src/ui_components.py) blends a refined editorial design language — warm near-black "
        "obsidian surfaces (#100F0D / #171613), hairline borders (#38352F), warm cream typography (#F2EDE4), champagne sand "
        "accents (#C4A882), and Fraunces / DM Sans / JetBrains Mono typography — with telecom storytelling and clear navigation:",
    )
    ui_items = [
        ("Top Horizontal Editorial Navbar: ", "Single-line top navigation (Home, Generator, Prediction, Explorer, Analytics, Evaluation, API Hub) with 1px champagne-sand active underline and hidden left sidebar for distraction-free focus."),
        ("Split-Panel Hero & Interactive SIM Churn Ejection Animation: ", "Pairs a staggered clip-reveal Fraunces headline with a live 4-stage animated narrative where LegacyTel 4G and SynthTel 5G compete for subscribers: a dissatisfied customer experiencing poor signal and billing complaints physically ejects and discards their old SIM from a matte-obsidian handset before switching to the competing 5G carrier."),
        ("Editorial Credentials, Philosophy & 4-Step Process Strips: ", "Hairline-separated metric strips, numbered architectural principles, a 4-step workflow grid, and a live World Bank / FastAPI external telemetry band."),
        ("Familiar Analytics Dashboard in Warm Editorial Palette: ", "Preserves the four core analytics tabs (Customer Behavior, Service Quality, Original vs. Synthetic, Feature Importance) with an inline horizontal filter bar and warm sand/terracotta Plotly charts."),
        ("API Hub & End-to-End Connection Diagnostics: ", "Dedicated diagnostics page showing live status badges for every local model, dataset, FastAPI microservice, public REST API, and optional LLM provider alongside an interactive 10k+ API tester."),
    ]
    for prefix, desc in ui_items:
        _add_body(doc, desc, bold_prefix=prefix, space_after=4)

    # ================= SECTION 6 =================
    _add_styled_heading(doc, "6. Experimental Results & Statistical Fidelity Evaluation", level=1)
    ks_vals = [v["statistic"] for v in quality["ks_statistics"].values()]
    tvd_vals = list(quality["categorical_tvd"].values())
    avg_ks = float(np.mean(ks_vals))
    avg_tvd = float(np.mean(tvd_vals))
    corr_diff = float(quality["correlation_comparison"]["average_absolute_difference_excluding_diagonal"])
    churn_diff = float(quality["churn_distribution"]["absolute_percentage_point_difference"])

    _add_body(
        doc,
        "Synthetic data fidelity is evaluated rigorously in src/evaluation.py without collapsing multidimensional statistical "
        "behavior into an opaque single score. Evaluation supports both the committed 5,000-row benchmark report and live "
        "on-the-fly evaluation of newly generated 10,000–50,000 row cohorts directly inside the Model Evaluation page. Across "
        f"the baseline benchmark pair, the system records an average numerical KS statistic of {avg_ks:.4f}, an average "
        f"categorical Total Variation Distance (TVD) of {avg_tvd:.4f}, a mean absolute off-diagonal Pearson correlation error "
        f"of {corr_diff:.4f}, and an overall churn-rate difference of {churn_diff:.2f} percentage points (29.00% original vs. "
        "31.88% synthetic).",
    )
    _add_figure(doc, fig_ks, "Figure 3: Two-sample Kolmogorov-Smirnov (KS) statistics across all eight numerical attributes.", width_inches=6.2)

    num_table_rows = []
    for feat, stats in quality["numerical_statistics"].items():
        ks_stat = quality["ks_statistics"][feat]["statistic"]
        num_table_rows.append([
            feat.replace("_", " ").title(),
            f"{stats['original']['mean']:.2f}",
            f"{stats['synthetic']['mean']:.2f}",
            f"{stats['absolute_mean_difference']:.2f}",
            f"{ks_stat:.4f}",
        ])
    _add_styled_table(
        doc,
        ["Numerical Feature", "Original Mean", "Synthetic Mean", "Abs. Mean Diff", "KS Statistic"],
        num_table_rows,
        col_widths=[1.85, 1.15, 1.2, 1.2, 1.2],
    )

    _add_figure(doc, fig_seg, "Figure 4: Observed churn rate alignment by Plan Type and Network Quality segments.", width_inches=6.3)

    # ================= SECTION 7 =================
    _add_styled_heading(doc, "7. Verification, Automated Testing & Deployment Guide", level=1)
    _add_body(
        doc,
        "Reliability across every module and UI workflow is verified through an automated pytest suite (tests/test_project.py) "
        "covering artifact integrity, schema and range invariants, 10k+ multi-engine generation without overwriting committed "
        "datasets, FastAPI REST endpoint responses, Random Forest prediction boundary tests, and Streamlit AppTest headless UI "
        "verification across all seven pages.",
    )
    _add_styled_table(
        doc,
        ["Workflow Task", "Command (Windows PowerShell)"],
        [
            ["Install All Dependencies", "python -m pip install -r requirements.txt"],
            ["Start FastAPI REST Server", "python -m uvicorn src.api_server:app --host 127.0.0.1 --port 8000"],
            ["Start 3D Streamlit Web Studio", "python -m streamlit run app.py"],
            ["CLI 10k Synthetic Generation", "python -m src.synthetic_generator --rows 10000 --mode hybrid_api"],
            ["Refresh Evaluation Report", "python -m src.evaluation"],
            ["Rebuild Word Project Report", "python -m src.build_report"],
            ["Run Full Automated Test Suite", "python -m pytest -v"],
        ],
        col_widths=[2.3, 4.3],
    )

    # ================= SECTION 8 =================
    _add_styled_heading(doc, "8. Limitations, Future Work & Conclusion", level=1)
    _add_body(
        doc,
        "In keeping with rigorous scientific reporting, several methodological boundaries must be noted: (1) the original "
        "baseline records were simulated using domain-informed statistical rules rather than sourced from proprietary carrier "
        "CDRs; (2) the saved CTGAN checkpoint was trained on the complete 5,000-row baseline prior to the classifier train/test "
        "split, making synthetic classifier accuracy exploratory rather than an independent generalization benchmark; and "
        "(3) post-generation clipping and category normalization (Basic/Standard to Prepaid; Fair to Average) preserve schema "
        "validity while subtly altering tail distributions.",
    )
    _add_body(
        doc,
        "Future engineering iterations will train CTGAN strictly on the classifier training partition, incorporate formal "
        "differential privacy budgets (DP-CTGAN) and membership-inference privacy audits, and benchmark additional tabular "
        "generative architectures such as TVAE and Gaussian CopulaGAN.",
    )
    _add_callout(
        doc,
        "Conclusion",
        "ChurnTelSynth AI v2.0 demonstrates a complete, production-structured synthetic data and predictive churn engineering "
        "platform. By unifying scalable 10,000–50,000+ CTGAN and Hybrid API generation, a documented FastAPI REST service, "
        "live external telemetry and LLM scenario connectors, an 87.20%-accurate Random Forest churn pipeline, live statistical "
        "fidelity benchmarking, and an interactive 3D WebGL dark studio, the project successfully bridges academic generative AI "
        "theory with modern full-stack data engineering.",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Publication-grade report saved successfully: {output_path}")
    return output_path


if __name__ == "__main__":
    build_report()
