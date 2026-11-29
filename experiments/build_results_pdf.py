"""Build high-DPI figures and the overall MCG-Sched project results PDF
for the viva demonstration and final submission.

Outputs:
  results/figures/report_*.png
  MCG_Sched_Overall_Results.pdf
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"
FIG_DIR = RESULTS_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

TERRA = "#b8532f"
SAGE = "#2c6e49"
SLATE = "#334155"
OCHRE = "#b77213"
MUTED = "#64748b"
CREAM = "#faf8f4"


def load_all_data():
    with open(RESULTS_DIR / "overall_benchmarks.json", encoding="utf-8") as f:
        overall = json.load(f)
    with open(RESULTS_DIR / "e4_fairness_protection.json", encoding="utf-8") as f:
        e4 = json.load(f)
    with open(RESULTS_DIR / "e5_heterogeneous.json", encoding="utf-8") as f:
        e5 = json.load(f)
    with open(RESULTS_DIR / "e7_score_normalisation.json", encoding="utf-8") as f:
        e7_norm = json.load(f)
    with open(RESULTS_DIR / "e7_score_scale.json", encoding="utf-8") as f:
        e7_scale = json.load(f)
    return overall, e4, e5, e7_norm, e7_scale


def _style_ax(ax):
    ax.set_facecolor(CREAM)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.grid(True, axis="y", linestyle="--", alpha=0.45, color="#cbd5e1")
    ax.set_axisbelow(True)


def make_figures(overall, e4, e5, e7_norm):
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 10.5, "axes.titleweight": "bold"})

    # Fig 1: E1 Main Scheduler Comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.1), facecolor="white")
    scheds = ["fcfs", "random", "consolidate", "fgd", "mast", "mcg"]
    labels = ["FCFS", "Random", "Consolidate", "FGD", "MAST-like", "MCG-Sched"]

    v_homo = e5["venus_eta10_homo"]
    v_waits = [
        v_homo["fcfs"]["avg_wait"],
        overall["e1"]["venus_eta10"]["random"]["avg_wait"],
        v_homo["consolidate"]["avg_wait"],
        v_homo["fgd"]["avg_wait"],
        v_homo["mast"]["avg_wait"],
        v_homo["mcg"]["avg_wait"],
    ]
    cols_v = [SLATE, MUTED, "#64748b", OCHRE, "#475569", TERRA]
    bars1 = ax1.bar(labels, v_waits, color=cols_v, width=0.58)
    _style_ax(ax1)
    ax1.set_title("Venus Trace (eta=10, 6,941 jobs)")
    ax1.set_ylabel("Avg Wait Time (s)")
    ax1.set_ylim(0, max(v_waits) * 1.15)
    ax1.tick_params(axis="x", rotation=18)
    for b, val in zip(bars1, v_waits):
        ax1.text(b.get_x() + b.get_width() / 2, val + 300, f"{val / 1000:.1f}k", ha="center", va="bottom", fontsize=7.5)

    p_data = overall["e1"]["philly_eta4"]
    p_waits = [p_data[s]["avg_wait"] for s in scheds]
    bars2 = ax2.bar(labels, p_waits, color=cols_v, width=0.58)
    _style_ax(ax2)
    ax2.set_title("Philly Trace (eta=4, 5,043 jobs)")
    ax2.set_ylabel("Avg Wait Time (s)")
    ax2.set_ylim(0, max(p_waits) * 1.15)
    ax2.tick_params(axis="x", rotation=18)
    for b, val in zip(bars2, p_waits):
        ax2.text(b.get_x() + b.get_width() / 2, val + 24, f"{val:.0f}s", ha="center", va="bottom", fontsize=7.5)

    plt.tight_layout(pad=1.0)
    fig.savefig(FIG_DIR / "report_e1_reproduction.png", dpi=180)
    plt.close(fig)

    # Fig 2: E3 Component Ablation
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.0), facecolor="white")
    ab_keys = ["mcg", "mcg_noqueue", "mcg_nowindow", "mcg_plain"]
    ab_lbls = ["Full MCG", "No Queue Blend", "No Window", "Plain (Neither)"]
    ab_cols = [SAGE, "#52796f", OCHRE, TERRA]

    v_ab = [overall["e3"]["venus_eta10"][k]["avg_wait"] for k in ab_keys]
    b1 = ax1.bar(ab_lbls, v_ab, color=ab_cols, width=0.55)
    _style_ax(ax1)
    ax1.set_title("Ablation: Venus (eta=10)")
    ax1.set_ylabel("Avg Wait Time (s)")
    ax1.set_ylim(0, max(v_ab) * 1.15)
    ax1.tick_params(axis="x", rotation=14)
    for b, val in zip(b1, v_ab):
        ax1.text(b.get_x() + b.get_width() / 2, val + 320, f"{val / 1000:.1f}k", ha="center", va="bottom", fontsize=7.5)

    p_ab = [overall["e3"]["philly_eta4"][k]["avg_wait"] for k in ab_keys]
    b2 = ax2.bar(ab_lbls, p_ab, color=ab_cols, width=0.55)
    _style_ax(ax2)
    ax2.set_title("Ablation: Philly (eta=4)")
    ax2.set_ylabel("Avg Wait Time (s)")
    ax2.set_ylim(0, max(p_ab) * 1.15)
    ax2.tick_params(axis="x", rotation=14)
    for b, val in zip(b2, p_ab):
        ax2.text(b.get_x() + b.get_width() / 2, val + 26, f"{val:.0f}s", ha="center", va="bottom", fontsize=7.5)

    plt.tight_layout(pad=1.0)
    fig.savefig(FIG_DIR / "report_e3_ablation.png", dpi=180)
    plt.close(fig)

    # Fig 3: E4 Fairness Protection
    fig, ax = plt.subplots(figsize=(9.2, 3.2), facecolor="white")
    wanted = ["mcg", "aging", "guard (blocking)", "guard+reserve", "aging+guard+reserve", "sweep k=1.0", "sweep k=0.5"]
    lbl_map = {
        "mcg": "MCG Base",
        "aging": "Aging Only",
        "guard (blocking)": "Guard (Blocking)",
        "guard+reserve": "Guard+Reserve",
        "aging+guard+reserve": "MCG-Fair (k=3)",
        "sweep k=1.0": "MCG-Fair (k=1)",
        "sweep k=0.5": "MCG-Fair (k=0.5)",
    }
    rows_e4 = [next(r for r in e4 if r["trace"] == "venus" and r["eta"] == 15 and r["label"] == w) for w in wanted]
    x = np.arange(len(rows_e4))
    w = 0.27
    ax.bar(x - w, [r["avg_wait"] for r in rows_e4], w, label="Avg Wait", color=SLATE)
    ax.bar(x, [r["p99_wait"] for r in rows_e4], w, label="P99 Wait", color=TERRA)
    ax.bar(x + w, [r["avg_wait_8gpu"] for r in rows_e4], w, label="8-GPU Avg Wait", color=SAGE)
    _style_ax(ax)
    ax.set_xticks(x)
    ax.set_xticklabels([lbl_map[r["label"]] for r in rows_e4], rotation=12)
    ax.set_ylabel("Wait Time (s)")
    ax.set_title("E4 Fairness Extensions on Venus (eta=15, W_ref = 9,638 s)")
    ax.legend(frameon=False, ncol=3, loc="upper right")
    plt.tight_layout(pad=1.0)
    fig.savefig(FIG_DIR / "report_e4_fairness.png", dpi=180)
    plt.close(fig)

    # Fig 4: E5 Heterogeneous Servers
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.1), facecolor="white")
    m_scheds = ["fcfs", "consolidate", "fgd", "mcg"]
    m_lbls = ["FCFS", "Consolidate", "FGD", "MCG-Sched"]
    x2 = np.arange(len(m_scheds))
    w2 = 0.35
    h_vals = [e5["venus_eta15_homo"][s]["avg_wait"] for s in m_scheds]
    m_vals = [e5["venus_eta15_mixed"][s]["avg_wait"] for s in m_scheds]
    ax1.bar(x2 - w2 / 2, h_vals, w2, label="Homogeneous 8-GPU", color=SAGE)
    ax1.bar(x2 + w2 / 2, m_vals, w2, label="Mixed 4+8-GPU", color=TERRA)
    _style_ax(ax1)
    ax1.set_xticks(x2)
    ax1.set_xticklabels(m_lbls)
    ax1.set_ylabel("Avg Wait Time (s)")
    ax1.set_title("N2-A: Homogeneous vs Mixed (Venus eta=15)")
    ax1.legend(frameon=False)

    fc_lbls = ["MCG (Original F)", "MCG F_C (Trunc)", "MCG F_C (Norm)"]
    fc_15 = [
        e5["venus_eta15_mixed_fc"]["mcg"]["avg_wait"],
        e5["venus_eta15_mixed_fc"]["mcg_fc"]["avg_wait"],
        e5["venus_eta15_mixed_fc"]["mcg_fc_norm"]["avg_wait"],
    ]
    fc_10 = [
        e5["venus_eta10_mixed_fc"]["mcg"]["avg_wait"],
        e5["venus_eta10_mixed_fc"]["mcg_fc"]["avg_wait"],
        e5["venus_eta10_mixed_fc"]["mcg_fc_norm"]["avg_wait"],
    ]
    x3 = np.arange(3)
    ax2.bar(x3 - w2 / 2, fc_10, w2, label="Venus eta=10", color=SLATE)
    ax2.bar(x3 + w2 / 2, fc_15, w2, label="Venus eta=15", color=OCHRE)
    _style_ax(ax2)
    ax2.set_xticks(x3)
    ax2.set_xticklabels(fc_lbls, rotation=10)
    ax2.set_ylabel("Avg Wait Time (s)")
    ax2.set_title("N2-B: Original F vs Capacity-Aware F_C (Mixed)")
    ax2.legend(frameon=False)

    plt.tight_layout(pad=1.0)
    fig.savefig(FIG_DIR / "report_e5_hetero.png", dpi=180)
    plt.close(fig)

    # Fig 5: E7 Score Normalization Sweep
    fig, ax = plt.subplots(figsize=(9.2, 2.55), facecolor="white")
    dyn = [r for r in e7_norm if r.get("kwargs", {}).get("window") == "dynamic"]
    raw_pts = [r for r in dyn if r["scheduler"] == "mcg"]
    norm_pts = [r for r in dyn if r["scheduler"] == "mcg_norm"]
    ws = [str(r["kwargs"]["w"]) for r in raw_pts]
    ax.plot(ws, [r["avg_wait"] for r in raw_pts], marker="o", linewidth=2.2, color=TERRA, label="Raw Score (unscaled G and sigma^2)")
    ax.plot(ws, [r["avg_wait"] for r in norm_pts], marker="s", linewidth=2.2, color=SAGE, label="Min-Max Normalised Score (N4)")
    _style_ax(ax)
    ax.set_xlabel("Weight w (0 = fragmentation only, 1 = load balance only)")
    ax.set_ylabel("Avg Wait Time (s)")
    ax.set_title("E7 (N4): Sensitivity to Weight w on Venus (eta=10, Dynamic Window)")
    ax.legend(frameon=False)
    plt.tight_layout(pad=0.9)
    fig.savefig(FIG_DIR / "report_e7_norm.png", dpi=180)
    plt.close(fig)


def _tbl_style(header_bg=SLATE):
    return TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_bg)),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 7.8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
        ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 7.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f5f3ee")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("ALIGN", (0, 0), (0, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 1), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 3.5),
    ])


def build_pdf():
    overall, e4, e5, e7_norm, e7_scale = load_all_data()
    make_figures(overall, e4, e5, e7_norm)

    pdf_path = ROOT / "MCG_Sched_Overall_Results.pdf"
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.45 * inch,
        bottomMargin=0.45 * inch,
        title="MCG-Sched Overall Experimental Results",
    )

    styles = getSampleStyleSheet()
    s_title = ParagraphStyle("TitleCustom", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=colors.white)
    s_sub = ParagraphStyle("SubCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=9, leading=12.5, textColor=colors.HexColor("#e2e8f0"))
    s_h1 = ParagraphStyle("H1Custom", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=12.5, leading=15, textColor=colors.HexColor("#1d1b18"), spaceBefore=7, spaceAfter=3)
    s_h2 = ParagraphStyle("H2Custom", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=colors.HexColor(TERRA), spaceBefore=6, spaceAfter=3)
    s_body = ParagraphStyle("BodyCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=8.7, leading=12.2, textColor=colors.HexColor("#292524"), spaceAfter=4)
    s_cap = ParagraphStyle("CapCustom", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=7.8, leading=10, alignment=TA_CENTER, textColor=colors.HexColor("#5c574e"), spaceAfter=5)
    s_cell = ParagraphStyle("CellCustom", parent=styles["Normal"], fontName="Helvetica", fontSize=8.2, leading=11, textColor=colors.HexColor("#1d1b18"))
    s_cell_b = ParagraphStyle("CellBold", parent=s_cell, fontName="Helvetica-Bold")
    s_cell_code = ParagraphStyle("CellCode", parent=s_cell, fontName="Courier", fontSize=7.8, leading=10.5)

    story = []

    # ------------------------------------------------------------------
    # PAGE 1: BANNER + ARCHITECTURE + E1 REPRODUCTION
    # ------------------------------------------------------------------
    banner = Table(
        [[Paragraph("Fairness- and Heterogeneity-Aware MCG-Sched", s_title)],
         [Paragraph("Multi-Cluster GPU Resource Management: Reproduction of Wu et al. (IEEE TPDS 2025) &amp; Extensions (N1-N4)<br/>Complete Experimental Results &amp; Live Dashboard Viva Summary", s_sub)]],
        colWidths=[7.4 * inch],
    )
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#1d1b18")),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (0, 0), 11),
        ("BOTTOMPADDING", (0, 0), (0, 0), 3),
        ("TOPPADDING", (0, 1), (0, 1), 1),
        ("BOTTOMPADDING", (0, 1), (0, 1), 11),
        ("LINEBELOW", (0, -1), (-1, -1), 3, colors.HexColor(TERRA)),
    ]))
    story.append(banner)
    story.append(Spacer(1, 7))

    kpi_data = [
        ["SYSTEM SCOPE", "REAL WORKLOAD TRACES", "POLICIES TESTED", "AUTOMATED VERIFICATION"],
        ["15 Clusters / 1,080 GPUs\nHomogeneous & Mixed 4+8G", "Venus (6,941) & Philly (5,043)\n+ Earth, Saturn, Uranus", "15 Registered Schedulers\nBaselines, Ablations, N1, N2", "66 / 66 Unit & Integration\nTests Passing (pytest)"],
    ]
    kpi_tbl = Table(kpi_data, colWidths=[1.85 * inch] * 4)
    kpi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#efeae0")),
        ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#faf8f4")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor(TERRA)),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 7.2),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, 1), 7.8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d5cfc2")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(kpi_tbl)
    story.append(Spacer(1, 5))

    story.append(Paragraph("1. Project Architecture &amp; Core Mechanisms", s_h1))
    story.append(Paragraph(
        "This project implements a discrete-event GPU cluster simulator (single-server, exclusive GPU allocation, non-preemptive execution) "
        "in Python, reproducing <b>MCG-Sched</b> (Wu et al., IEEE TPDS 2025) and extending it across four dimensions: "
        "<b>N1</b> (wait-time aging, starvation guard, non-preemptive drain reservation), <b>N2</b> (heterogeneous 4-GPU/8-GPU nodes &amp; "
        "capacity-aware fragmentation F<sub>C</sub>), <b>N3</b> (additional Helios traces), and <b>N4</b> (score normalization).",
        s_body,
    ))
    story.append(Paragraph(
        "<b>Core Objective:</b> For every feasible server with <i>r</i> free GPUs in cluster <i>c</i>, MCG-Sched blends global and queue demand "
        "popularity <i>p<sub>blend,d</sub> = (p<sub>d</sub> + &#955; p<sub>d</sub><sup>Q</sup>) / (1 + &#955;)</i>, computes fragmentation "
        "<i>F(r) = &#931;<sub>d&gt;r</sub> p<sub>blend,d</sub> &#183; r</i> and gradient <i>G(r, g) = F(r - g) - F(r)</i>, evaluates post-placement cluster "
        "utilization variance <i>&#963;&#178;</i> in O(1) time, and minimizes <i>v = (1 - w)G + w&#963;&#178;</i> across dynamic priority window <i>L*</i>.",
        s_body,
    ))

    story.append(Paragraph("2. Paper Reproduction (E1): Main Scheduler Comparison", s_h1))
    v10 = e5["venus_eta10_homo"]
    v15 = e5["venus_eta15_homo"]
    p3 = overall["e1"]["philly_eta3"]
    p4 = overall["e1"]["philly_eta4"]

    e1_rows = [
        ["Policy", "Venus eta=10\nAvg Wait (s)", "Venus eta=10\nLB Index", "Venus eta=15\nAvg Wait (s)", "Philly eta=3\nAvg Wait (s)", "Philly eta=4\nAvg Wait (s)", "Philly eta=4\nLB Index"],
        ["fcfs", f"{v10['fcfs']['avg_wait']:,.0f}", f"{v10['fcfs']['avg_lb_index']:.5f}", f"{v15['fcfs']['avg_wait']:,.0f}", f"{p3['fcfs']['avg_wait']:,.1f}", f"{p4['fcfs']['avg_wait']:,.1f}", f"{p4['fcfs']['avg_lb_index']:.5f}"],
        ["random", f"{overall['e1']['venus_eta10']['random']['avg_wait']:,.0f}", f"{overall['e1']['venus_eta10']['random']['avg_lb_index']:.5f}", f"{overall['e1']['venus_eta15']['random']['avg_wait']:,.0f}", f"{p3['random']['avg_wait']:,.1f}", f"{p4['random']['avg_wait']:,.1f}", f"{p4['random']['avg_lb_index']:.5f}"],
        ["consolidate", f"{v10['consolidate']['avg_wait']:,.0f}", f"{v10['consolidate']['avg_lb_index']:.5f}", f"{v15['consolidate']['avg_wait']:,.0f}", f"{p3['consolidate']['avg_wait']:,.1f}", f"{p4['consolidate']['avg_wait']:,.1f}", f"{p4['consolidate']['avg_lb_index']:.5f}"],
        ["fgd", f"{v10['fgd']['avg_wait']:,.0f}", f"{v10['fgd']['avg_lb_index']:.5f}", f"{v15['fgd']['avg_wait']:,.0f}", f"{p3['fgd']['avg_wait']:,.1f}", f"{p4['fgd']['avg_wait']:,.1f}", f"{p4['fgd']['avg_lb_index']:.5f}"],
        ["mast (simple)", f"{v10['mast']['avg_wait']:,.0f}", f"{v10['mast']['avg_lb_index']:.5f}", f"{v15['mast']['avg_wait']:,.0f}", f"{p3['mast']['avg_wait']:,.1f}", f"{p4['mast']['avg_wait']:,.1f}", f"{p4['mast']['avg_lb_index']:.5f}"],
        ["mcg (ours)", f"{v10['mcg']['avg_wait']:,.0f}", f"{v10['mcg']['avg_lb_index']:.5f}", f"{v15['mcg']['avg_wait']:,.0f}", f"{p3['mcg']['avg_wait']:,.1f}", f"{p4['mcg']['avg_wait']:,.1f}", f"{p4['mcg']['avg_lb_index']:.5f}"],
    ]
    t_e1 = Table(e1_rows, colWidths=[1.15 * inch, 1.04 * inch, 0.95 * inch, 1.04 * inch, 1.04 * inch, 1.04 * inch, 1.04 * inch])
    st_e1 = _tbl_style()
    st_e1.add("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold")
    st_e1.add("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#f3ebe2"))
    t_e1.setStyle(st_e1)
    story.append(t_e1)
    story.append(Spacer(1, 5))
    story.append(Image(str(FIG_DIR / "report_e1_reproduction.png"), width=7.2 * inch, height=2.35 * inch))
    story.append(Paragraph("Figure 1: E1 main scheduler comparison across full Venus (6,941 jobs) and Philly (5,043 jobs) workloads.", s_cap))
    story.append(Paragraph(
        "<b>Key E1 Findings:</b> On Venus (eta=10), <b>MCG-Sched</b> achieves the lowest average waiting time among paper baselines "
        "(10,747 s vs 14,949 s for FGD, 14,610 s for Consolidate, and 16,453 s for Random) while cutting cluster load-balance variance "
        "<b>&#963;&#178; by 59% vs FGD</b> (0.00594 vs 0.01445). Across all four settings, MCG consistently delivers the lowest load imbalance. "
        "Simplified MAST obtains lower mean wait by placing small jobs onto emptiest nodes, at the cost of higher P99 wait (109.5k s vs 83.6k s on Venus eta=15) and 2.1x worse unallocated GPUs.",
        s_body,
    ))

    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 2: E2 BURST & E3 ABLATION
    # ------------------------------------------------------------------
    story.append(Paragraph("3. Burst Stress Test (E2) &amp; Component Ablation (E3)", s_h1))
    story.append(Paragraph("E2: 800-Job Simultaneous Burst (Homogeneous vs Mixed 4+8-GPU)", s_h2))
    e2h = overall["e2"]["homo"]
    e2m = overall["e2"]["mixed"]
    e2_rows = [
        ["Policy", "Homo Avg Wait", "Homo LB Index", "Homo Unalloc", "Mixed Avg Wait", "Mixed LB Index", "Mixed Unalloc"],
        ["fcfs", f"{e2h['fcfs']['avg_wait']:.1f} s", f"{e2h['fcfs']['avg_lb_index']:.5f}", f"{e2h['fcfs']['unalloc_ratio']:.4f}", f"{e2m['fcfs']['avg_wait']:.1f} s", f"{e2m['fcfs']['avg_lb_index']:.5f}", f"{e2m['fcfs']['unalloc_ratio']:.4f}"],
        ["consolidate", f"{e2h['consolidate']['avg_wait']:.1f} s", f"{e2h['consolidate']['avg_lb_index']:.5f}", f"{e2h['consolidate']['unalloc_ratio']:.4f}", f"{e2m['consolidate']['avg_wait']:.1f} s", f"{e2m['consolidate']['avg_lb_index']:.5f}", f"{e2m['consolidate']['unalloc_ratio']:.4f}"],
        ["fgd", f"{e2h['fgd']['avg_wait']:.1f} s", f"{e2h['fgd']['avg_lb_index']:.5f}", f"{e2h['fgd']['unalloc_ratio']:.4f}", f"{e2m['fgd']['avg_wait']:.1f} s", f"{e2m['fgd']['avg_lb_index']:.5f}", f"{e2m['fgd']['unalloc_ratio']:.4f}"],
        ["mcg", f"{e2h['mcg']['avg_wait']:.1f} s", f"{e2h['mcg']['avg_lb_index']:.5f}", f"{e2h['mcg']['unalloc_ratio']:.4f}", f"{e2m['mcg']['avg_wait']:.1f} s", f"{e2m['mcg']['avg_lb_index']:.5f}", f"{e2m['mcg']['unalloc_ratio']:.4f}"],
        ["mcg_fc", f"{e2h['mcg_fc']['avg_wait']:.1f} s", f"{e2h['mcg_fc']['avg_lb_index']:.5f}", f"{e2h['mcg_fc']['unalloc_ratio']:.4f}", f"{e2m['mcg_fc']['avg_wait']:.1f} s", f"{e2m['mcg_fc']['avg_lb_index']:.5f}", f"{e2m['mcg_fc']['unalloc_ratio']:.4f}"],
    ]
    t_e2 = Table(e2_rows, colWidths=[1.05 * inch] * 7)
    t_e2.setStyle(_tbl_style())
    story.append(t_e2)
    story.append(Spacer(1, 8))

    story.append(Paragraph("E3: Ablation of MCG Design Elements", s_h2))
    e3v = overall["e3"]["venus_eta10"]
    e3p = overall["e3"]["philly_eta4"]
    e3_rows = [
        ["Variant", "Components Active", "Venus eta=10\nAvg Wait", "Venus eta=10\nP99 Wait", "Philly eta=4\nAvg Wait", "Philly eta=4\nP99 Wait"],
        ["mcg (Full)", "Window + Queue Blend", f"{e3v['mcg']['avg_wait']:,.0f} s", f"{e3v['mcg']['p99_wait']:,.0f} s", f"{e3p['mcg']['avg_wait']:,.1f} s", f"{e3p['mcg']['p99_wait']:,.1f} s"],
        ["mcg_noqueue", "Window Only (Global Mix)", f"{e3v['mcg_noqueue']['avg_wait']:,.0f} s", f"{e3v['mcg_noqueue']['p99_wait']:,.0f} s", f"{e3p['mcg_noqueue']['avg_wait']:,.1f} s", f"{e3p['mcg_noqueue']['p99_wait']:,.1f} s"],
        ["mcg_nowindow", "Queue Blend Only (No Window)", f"{e3v['mcg_nowindow']['avg_wait']:,.0f} s", f"{e3v['mcg_nowindow']['p99_wait']:,.0f} s", f"{e3p['mcg_nowindow']['avg_wait']:,.1f} s", f"{e3p['mcg_nowindow']['p99_wait']:,.1f} s"],
        ["mcg_plain", "Neither (Base Select)", f"{e3v['mcg_plain']['avg_wait']:,.0f} s", f"{e3v['mcg_plain']['p99_wait']:,.0f} s", f"{e3p['mcg_plain']['avg_wait']:,.1f} s", f"{e3p['mcg_plain']['p99_wait']:,.1f} s"],
    ]
    t_e3 = Table(e3_rows, colWidths=[1.15 * inch, 1.85 * inch, 1.05 * inch, 1.05 * inch, 1.05 * inch, 1.05 * inch])
    t_e3.setStyle(_tbl_style())
    story.append(t_e3)
    story.append(Spacer(1, 6))
    story.append(Image(str(FIG_DIR / "report_e3_ablation.png"), width=7.2 * inch, height=2.4 * inch))
    story.append(Paragraph("Figure 2: E3 ablation showing dynamic window prioritization drives the primary wait-time reduction.", s_cap))
    story.append(Paragraph(
        "<b>Key E2 &amp; E3 Findings:</b> Removing dynamic window prioritization raises average wait by <b>78%</b> on Venus (10,747 s to 19,124 s) "
        "and <b>112%</b> on Philly (646 s to 1,373 s). Under the 800-job burst test, MCG achieves the lowest unallocated ratio (0.0247) and "
        "halves load-balance variance vs FGD (0.00457 vs 0.00929).",
        s_body,
    ))

    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 3: E4 FAIRNESS (N1)
    # ------------------------------------------------------------------
    story.append(Paragraph("4. Extension N1 (E4): Starvation Protection &amp; Drain Reservation", s_h1))
    story.append(Paragraph(
        "Because window reordering allows small jobs to jump ahead of large 8-GPU jobs, tail latency can grow under high load. "
        "We evaluated three mechanisms calibrated to trace mean duration <i>W<sub>ref</sub> = 9,638 s</i>: (1) score aging, "
        "(2) a hard wait guard at <i>k &#183; W<sub>ref</sub></i>, and (3) non-preemptive drain reservation on the server needing the fewest job completions.",
        s_body,
    ))
    wanted_e4 = ["mcg", "aging", "guard (blocking)", "guard+reserve", "aging+guard+reserve", "sweep k=1.0", "sweep k=0.5"]
    e4_rows = [["Configuration (Venus eta=15)", "Avg Wait", "P99 Wait", "Max Wait", "8-GPU Wait", "Starved (>3x)", "LB Index"]]
    for lbl in wanted_e4:
        r = next(x for x in e4 if x["trace"] == "venus" and x["eta"] == 15 and x["label"] == lbl)
        e4_rows.append([
            lbl,
            f"{r['avg_wait']:,.0f} s",
            f"{r['p99_wait']:,.0f} s",
            f"{r['max_wait']:,.0f} s",
            f"{r['avg_wait_8gpu']:,.0f} s",
            f"{r['starved_3x']:,}",
            f"{r['avg_lb_index']:.5f}",
        ])
    t_e4 = Table(e4_rows, colWidths=[1.85 * inch, 0.9 * inch, 0.9 * inch, 0.9 * inch, 0.95 * inch, 0.95 * inch, 0.85 * inch])
    t_e4.setStyle(_tbl_style())
    story.append(t_e4)
    story.append(Spacer(1, 6))
    story.append(Image(str(FIG_DIR / "report_e4_fairness.png"), width=7.2 * inch, height=2.55 * inch))
    story.append(Paragraph("Figure 3: E4 fairness trade-offs on Venus (eta=15). Guard + Drain Reservation cuts P99 and 8-GPU tail waits without stalling unreserved nodes.", s_cap))
    story.append(Paragraph(
        "<b>Key N1 Findings:</b> Aging alone fails to rescue blocked 8-GPU jobs because a higher priority score cannot create an 8-GPU hole. "
        "A naive blocking guard degrades average wait by <b>+25.9%</b> (35,630 s vs 28,310 s). Adding non-preemptive <b>Drain Reservation</b> "
        "cuts P99 wait by <b>13.7%</b> (83,625 s to 72,205 s) and 8-GPU wait by <b>20.5%</b> (33,100 s to 26,308 s). At <i>k = 0.5</i>, both average wait "
        "(26,582 s) and P99 wait (69,235 s) improve over baseline MCG.",
        s_body,
    ))

    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 4: E5 HETEROGENEITY (N2)
    # ------------------------------------------------------------------
    story.append(Paragraph("5. Extension N2 (E5): Heterogeneous Servers &amp; Capacity-Aware F<sub>C</sub>", s_h1))
    story.append(Paragraph(
        "To evaluate heterogeneous infrastructure, half of each cluster's 8-GPU servers in Venus (15 clusters, 1,080 GPUs) were split into two "
        "4-GPU servers (200 total nodes: 130 &#215; 4-GPU and 70 &#215; 8-GPU, exact same 1,080 total GPUs). We tested original <i>F(r)</i> against "
        "capacity-aware <i>F<sub>C</sub>(r)</i> (which excludes infeasible demands <i>d &gt; C</i> when scoring a server of capacity <i>C</i>).",
        s_body,
    ))
    e5_rows = [["Run (Venus Full Trace, 6,941 Jobs)", "eta=10\nAvg Wait", "eta=10\n8-GPU Wait", "eta=10\nUnalloc", "eta=15\nAvg Wait", "eta=15\n8-GPU Wait", "eta=15\nUnalloc"]]
    for tag, topo_key, sched_key in [
        ("Homogeneous: fcfs", "homo", "fcfs"),
        ("Homogeneous: fgd", "homo", "fgd"),
        ("Homogeneous: mcg (Original F)", "homo", "mcg"),
        ("Mixed 4+8G: fcfs", "mixed", "fcfs"),
        ("Mixed 4+8G: fgd", "mixed", "fgd"),
        ("Mixed 4+8G: mcg (Original F)", "mixed", "mcg"),
        ("Mixed 4+8G: mcg_fc (Truncated F_C)", "mixed_fc", "mcg_fc"),
        ("Mixed 4+8G: mcg_fc_norm (Renormed)", "mixed_fc", "mcg_fc_norm"),
    ]:
        r10 = e5[f"venus_eta10_{topo_key}"][sched_key]
        r15 = e5[f"venus_eta15_{topo_key}"][sched_key]
        e5_rows.append([
            tag,
            f"{r10['avg_wait']:,.0f} s",
            f"{r10['avg_wait_8gpu']:,.0f} s",
            f"{r10['avg_unallocated_ratio_during_allocation']:.4f}",
            f"{r15['avg_wait']:,.0f} s",
            f"{r15['avg_wait_8gpu']:,.0f} s",
            f"{r15['avg_unallocated_ratio_during_allocation']:.4f}",
        ])
    t_e5 = Table(e5_rows, colWidths=[2.2 * inch, 0.85 * inch, 0.88 * inch, 0.82 * inch, 0.85 * inch, 0.88 * inch, 0.82 * inch])
    t_e5.setStyle(_tbl_style())
    story.append(t_e5)
    story.append(Spacer(1, 6))
    story.append(Image(str(FIG_DIR / "report_e5_hetero.png"), width=7.2 * inch, height=2.5 * inch))
    story.append(Paragraph("Figure 4: E5 heterogeneous topology impact and negative empirical result for F<sub>C</sub>.", s_cap))
    story.append(Paragraph(
        "<b>Key N2 Findings (Empirical Negative Result):</b> Splitting half of 8-GPU nodes into 4-GPU nodes causes 8-GPU wait times to "
        "surge 3.1x (from 17.2k s to 53.9k s at eta=10) and raises MCG average wait 2.5x-5.0x. Crucially, <b>F<sub>C</sub> performs worse than original F</b> "
        "(64,499 s and 59,686 s vs 53,872 s at eta=10): ignoring 8-GPU demand when scoring 4-GPU servers reduces the perceived benefit of packing 4-GPU servers, "
        "causing small jobs to spill onto and fragment scarce 8-GPU nodes instead.",
        s_body,
    ))

    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 5: E6 GENERALIZATION (N3) & E7 NORMALIZATION (N4)
    # ------------------------------------------------------------------
    story.append(Paragraph("6. Multi-Trace Generalization (E6 / N3) &amp; Score Normalization (E7 / N4)", s_h1))
    story.append(Paragraph("E6 (N3): Generalization to Earth, Saturn, and Uranus Helios Traces (N = 2,500 jobs per cluster)", s_h2))
    e6_rows = [["Cluster (Config / eta)", "Policy", "Avg Wait (s)", "P99 Wait (s)", "GPU Util", "LB Index"]]
    for cname, desc in [
        ("earth", "Earth (19c / 1,232 GPUs, eta=15)"),
        ("saturn", "Saturn (23c / 2,096 GPUs, eta=120)"),
        ("uranus", "Uranus (15c / 2,072 GPUs, eta=100)"),
    ]:
        for idx, sname in enumerate(["fcfs", "consolidate", "fgd", "mcg", "mcg_noqueue"]):
            r = overall["e6"][cname][sname]
            e6_rows.append([
                desc if idx == 0 else "",
                sname,
                f"{r['avg_wait']:,.1f}",
                f"{r['p99_wait']:,.1f}",
                f"{r['gpu_utilization']:.4f}",
                f"{r['avg_lb_index']:.5f}",
            ])
    t_e6 = Table(e6_rows, colWidths=[2.35 * inch, 1.1 * inch, 1.0 * inch, 1.0 * inch, 0.9 * inch, 0.95 * inch])
    t_e6.setStyle(_tbl_style())
    story.append(t_e6)
    story.append(Spacer(1, 6))

    story.append(Paragraph("E7 (N4): Empirical Score Scale Gap &amp; Min-Max Normalization", s_h2))
    sc_rows = [["Trace / eta", "Sample Set", "Samples\n(n)", "Median\n|G|", "Median\nsigma^2", "Scale Ratio\n(|G| / sigma^2)"]]
    for row in e7_scale:
        for key in ("all_candidates", "chosen_placements"):
            sub = row[key]
            sc_rows.append([
                f"{row['trace']} eta={row['eta']}",
                key,
                f"{sub['n']:,}",
                f"{sub['median_abs_G']:.4f}",
                f"{sub['median_sigma2']:.5f}",
                f"{sub['ratio']:.1f}x",
            ])
    t_sc = Table(sc_rows, colWidths=[1.15 * inch, 1.55 * inch, 0.95 * inch, 1.1 * inch, 1.2 * inch, 1.35 * inch])
    t_sc.setStyle(_tbl_style())
    story.append(t_sc)
    story.append(Spacer(1, 5))
    story.append(Image(str(FIG_DIR / "report_e7_norm.png"), width=7.2 * inch, height=2.0 * inch))
    story.append(Paragraph("Figure 5: E7 sensitivity sweep across weight w in [0.01, 0.99] comparing raw vs min-max normalized scoring.", s_cap))
    story.append(Paragraph(
        "<b>Key N3 &amp; N4 Findings:</b> Across Earth, Saturn, and Uranus, MCG-Sched maintains the lowest cluster load-balance variance "
        "(0.00170 vs 0.00389 for FGD on Saturn; 0.00180 vs 0.00327 on Uranus), while <i>mcg_noqueue</i> slightly edges out full <i>mcg</i> on Earth "
        "(5,018.5 s vs 5,306.2 s). In E7, |G| is empirically <b>46.9x to 83.5x larger</b> than &#963;&#178;, making raw MCG insensitive to <i>w</i> until "
        "<i>w &gt; 0.9</i>, whereas min-max normalization makes <i>w</i> directly control the fragmentation-vs-balance trade-off.",
        s_body,
    ))

    story.append(PageBreak())

    # ------------------------------------------------------------------
    # PAGE 6: VIVA LIVE DEMONSTRATION SCRIPT
    # ------------------------------------------------------------------
    story.append(Paragraph("7. Live Viva Demonstration Walkthrough &amp; Reproducibility", s_h1))
    story.append(Paragraph(
        "The interactive web dashboard (<b>python -m dashboard.server</b> at <b>http://127.0.0.1:8501/</b>) executes the real discrete-event "
        "simulation engine in real time (zero pre-recorded animations). Use this checklist during the viva presentation:",
        s_body,
    ))

    demo_items = [
        ("1. Live Cluster Action", "Live Simulation -> Venus Peak Contention -> Play", "Shows all 15 clusters (C0-C14, 1,080 GPUs) running near peak utilization with real waiting jobs, 60fps animated dispatch packets, and live utilization trend."),
        ("2. Starvation Guard (N1)", "Scenario -> Fairness Drain Reserve (N1)", "Shows large 8-GPU jobs flagged PROTECTED in amber and a target server locked in Draining state (C0) so existing jobs finish without preemption."),
        ("3. Mixed 4+8-GPU (N2)", "Scenario -> Mixed 4+8-GPU Cluster (N2)", "Shows mixed topology (130x4G dashed nodes + 70x8G nodes, 1,080 GPUs total) and compares original MCG vs capacity-aware MCG-F_C."),
        ("4. Head-to-Head Arena", "Compare Policies -> Select fcfs, fgd, mcg, mcg_fair, mcg_fc", "Runs selected policies live on identical arrivals, plotting Avg vs P99 Wait, Wait by GPU Demand (1G/2G/4G/8G), and Load Balance sigma^2."),
        ("5. Mechanism & Benchmarks", "Fairness & Mixed-GPU -> Compute F(r) vs F_C(r)", "Interactively demonstrates why F_C drops 4-GPU gradients, alongside saved full-trace E4, E5, and E7 benchmarks."),
    ]
    demo_rows = [["Step", "Dashboard Tab / Control", "What to Show the Examiner"]] + [
        [Paragraph(a, s_cell_b), Paragraph(b, s_cell), Paragraph(c, s_cell)]
        for a, b, c in demo_items
    ]
    t_demo = Table(demo_rows, colWidths=[1.45 * inch, 2.25 * inch, 3.6 * inch])
    st_demo = _tbl_style(header_bg=TERRA)
    st_demo.add("ALIGN", (0, 0), (-1, -1), "LEFT")
    st_demo.add("VALIGN", (0, 0), (-1, -1), "TOP")
    t_demo.setStyle(st_demo)
    story.append(t_demo)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Reproducible CLI Commands", s_h2))
    cli_items = [
        ("Verify all 66 tests", "python -m pytest tests -q"),
        ("Launch live web dashboard", "python -m dashboard.server   (or double-click run_dashboard.bat)"),
        ("Launch Streamlit fallback", "streamlit run dashboard/app.py"),
        ("Quick CLI burst comparison", "python run.py --topology configs/venus15.json --jobs 800 --burst --scheduler fcfs fgd mcg"),
        ("Run E5 heterogeneity suite", "python experiments/run_e5_experiment.py"),
        ("Run E4/E7 fairness suite", "python experiments/run_fairness_experiments.py"),
    ]
    cli_rows = [["Task", "Command"]] + [
        [Paragraph(a, s_cell_b), Paragraph(b, s_cell_code)]
        for a, b in cli_items
    ]
    t_cli = Table(cli_rows, colWidths=[2.15 * inch, 5.15 * inch])
    st_cli = _tbl_style()
    st_cli.add("ALIGN", (0, 0), (-1, -1), "LEFT")
    st_cli.add("VALIGN", (0, 0), (-1, -1), "MIDDLE")
    t_cli.setStyle(st_cli)
    story.append(t_cli)

    doc.build(story)
    print(f"Successfully generated PDF: {pdf_path}")


if __name__ == "__main__":
    build_pdf()
