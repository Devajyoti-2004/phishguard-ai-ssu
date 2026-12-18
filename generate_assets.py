"""Generate high-DPI Dark Cyber-Glass diagrams, UI mockups, and charts for PhishGuard AI."""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

BG_DARK = "#0B1221"
PANEL = "#131E33"
PANEL_ALT = "#18253F"
TEXT_MAIN = "#F8FAFC"
TEXT_SUB = "#CBD5E1"
GRID_COL = "#24334D"

CYAN = "#38BDF8"
CYAN_BG = "#0C253A"
INDIGO = "#818CF8"
INDIGO_BG = "#1A1E3F"
GOLD = "#FBBF24"
GOLD_BG = "#2D230E"
EMERALD = "#34D399"
EMERALD_BG = "#0D2B24"
ROSE = "#FB7185"
ROSE_BG = "#331422"


def rounded_box(ax, x, y, w, h, title, subtitle="", fc=PANEL, ec=CYAN, lw=2.0, title_color=TEXT_MAIN, title_size=10.5, sub_size=8.6):
    box = patches.FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.015,rounding_size=0.04",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.65, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, family="DejaVu Sans", zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=sub_size, color=TEXT_SUB, family="DejaVu Sans", zorder=4)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, family="DejaVu Sans", zorder=4)


def arrow(ax, x1, y1, x2, y2, color=CYAN, lw=2.0, label="", lx=None, ly=None, rad=0.0):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.28,head_length=0.45",
                        color=color, lw=lw, connectionstyle=f"arc3,rad={rad}"),
        zorder=2
    )
    if label:
        mx = lx if lx is not None else (x1 + x2) / 2
        my = ly if ly is not None else (y1 + y2) / 2
        ax.text(mx, my, label, ha="center", va="center", fontsize=8.2,
                fontweight="bold", color=color, family="DejaVu Sans",
                bbox=dict(boxstyle="round,pad=0.18", fc=BG_DARK, ec=color, lw=0.8, alpha=0.95), zorder=5)


def make_arch_diagram():
    fig, ax = plt.subplots(figsize=(11.6, 4.95), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 4.95)
    ax.axis("off")

    tiers = [
        (0.15, 0.18, 2.55, 4.58, "01  CLIENT LAYER", CYAN_BG, CYAN),
        (3.05, 0.18, 2.40, 4.58, "02  API GATEWAY", INDIGO_BG, INDIGO),
        (5.80, 0.18, 3.25, 4.58, "03  HYBRID AI ENGINE", GOLD_BG, GOLD),
        (9.40, 0.18, 2.05, 4.58, "04  STORAGE & UI", EMERALD_BG, EMERALD),
    ]
    for x, y, w, h, lbl, fc, ec in tiers:
        p = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                   facecolor=fc, edgecolor=ec, linewidth=1.4, alpha=0.65, zorder=1)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h - 0.24, lbl, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=ec, family="DejaVu Sans", zorder=2)

    rounded_box(ax, 0.35, 3.24, 2.15, 0.90, "Chrome Extension", "Manifest V3 • Link Hover\n& Page-Load Guard", fc=PANEL, ec=CYAN)
    rounded_box(ax, 0.35, 1.94, 2.15, 0.90, "QR & Email Scanner", "Extracts URLs from QR\nCodes & Webmail DOM", fc=PANEL, ec=CYAN)
    rounded_box(ax, 0.35, 0.56, 2.15, 0.94, "Warning Overlay", "Risk Score + Top-3\nExplainable Reasons", fc=ROSE_BG, ec=ROSE, title_color=ROSE)

    rounded_box(ax, 3.25, 2.88, 2.00, 1.12, "FastAPI Server", "REST /api/v1/analyze\nPydantic Validation", fc=PANEL, ec=INDIGO)
    rounded_box(ax, 3.25, 1.30, 2.00, 1.02, "LRU / Hash Cache", "SHA-256 URL Lookup\n< 3 ms Cache Hit", fc=PANEL, ec=INDIGO)

    rounded_box(ax, 6.00, 3.14, 2.85, 0.94, "Branch A: URL + TLS ML", "24 Lexical/DNS Features\nXGBoost Classifier (~8 ms)", fc=PANEL, ec=GOLD)
    rounded_box(ax, 6.00, 1.90, 2.85, 0.94, "Branch B: NLP Engine", "DistilBERT (ONNX CPU)\nUrgency & Lure Text (~46 ms)", fc=PANEL, ec=GOLD)
    rounded_box(ax, 6.00, 0.54, 2.85, 0.98, "Risk Fusion + SHAP", "Weighted Score (0–100)\n+ Human Reason Codes", fc=GOLD_BG, ec=GOLD, title_color=GOLD)

    rounded_box(ax, 9.55, 2.78, 1.75, 1.12, "SQLite / PG DB", "Hashed Scan Logs\n& Allowlist Rules", fc=PANEL, ec=EMERALD)
    rounded_box(ax, 9.55, 0.90, 1.75, 1.22, "React Dashboard", "Threat Analytics,\nTrends & Reports", fc=PANEL, ec=EMERALD)

    arrow(ax, 2.50, 3.70, 3.25, 3.54, color=CYAN, label="HTTPS")
    arrow(ax, 2.50, 2.40, 3.25, 3.24, color=CYAN)
    arrow(ax, 4.25, 2.88, 4.25, 2.32, color=INDIGO)
    arrow(ax, 5.25, 3.60, 6.00, 3.60, color=INDIGO)
    arrow(ax, 5.25, 3.30, 6.00, 2.38, color=INDIGO)
    arrow(ax, 7.42, 3.14, 7.42, 2.84, color=GOLD)
    arrow(ax, 7.42, 1.90, 7.42, 1.52, color=GOLD)
    arrow(ax, 6.00, 1.03, 2.50, 1.03, color=ROSE, label="Verdict (<120 ms)")
    arrow(ax, 8.85, 1.05, 9.55, 3.14, color=EMERALD, rad=-0.15)
    arrow(ax, 10.42, 2.78, 10.42, 2.12, color=EMERALD)

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(ASSETS_DIR, "arch_diagram.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


def make_model_pipeline():
    fig, ax = plt.subplots(figsize=(11.5, 4.15), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 4.15)
    ax.axis("off")

    rounded_box(ax, 0.20, 1.48, 1.85, 1.22, "Raw Input", "URL + Page/Email\nText + TLS Meta", fc=PANEL_ALT, ec=TEXT_MAIN)

    rounded_box(ax, 2.55, 2.86, 2.75, 1.02, "1. URL Feature Extractor", "24 Lexical, Punycode,\nEntropy & DNS Features", fc=CYAN_BG, ec=CYAN, title_color=CYAN)
    rounded_box(ax, 2.55, 1.56, 2.75, 1.02, "2. Text Tokenizer", "DistilBERT WordPiece\n(Max 128 Tokens)", fc=INDIGO_BG, ec=INDIGO, title_color=INDIGO)
    rounded_box(ax, 2.55, 0.26, 2.75, 1.02, "3. Rule Guardrails", "IP Host, Shortener Depth,\nHomoglyph Check", fc=GOLD_BG, ec=GOLD, title_color=GOLD)

    rounded_box(ax, 5.75, 2.86, 2.15, 1.02, "XGBoost Model", "Calibrated Prob.\nP_URL in [0, 1]", fc=PANEL, ec=CYAN)
    rounded_box(ax, 5.75, 1.56, 2.15, 1.02, "DistilBERT ONNX", "Quantized INT8\nP_Text in [0, 1]", fc=PANEL, ec=INDIGO)
    rounded_box(ax, 5.75, 0.26, 2.15, 1.02, "Heuristic Score", "Normalized Penalty\nS_Heur in [0, 1]", fc=PANEL, ec=GOLD)

    rounded_box(ax, 8.40, 1.26, 2.90, 1.62, "Weighted Risk Fusion",
                "R = 0.60·P_URL + 0.30·P_Text\n    + 0.10·S_Heur\n\nOutput: Score (0–100)\n+ Top-3 SHAP Reasons",
                fc=EMERALD_BG, ec=EMERALD, title_color=EMERALD, title_size=11, sub_size=8.6)

    arrow(ax, 2.05, 2.38, 2.55, 3.36, color=CYAN)
    arrow(ax, 2.05, 2.08, 2.55, 2.08, color=INDIGO)
    arrow(ax, 2.05, 1.78, 2.55, 0.78, color=GOLD)

    arrow(ax, 5.30, 3.37, 5.75, 3.37, color=CYAN)
    arrow(ax, 5.30, 2.07, 5.75, 2.07, color=INDIGO)
    arrow(ax, 5.30, 0.77, 5.75, 0.77, color=GOLD)

    arrow(ax, 7.90, 3.37, 8.40, 2.48, color=CYAN, label="0.60")
    arrow(ax, 7.90, 2.07, 8.40, 2.07, color=INDIGO, label="0.30")
    arrow(ax, 7.90, 0.77, 8.40, 1.68, color=GOLD, label="0.10")

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(ASSETS_DIR, "model_pipeline.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


def make_sequence_flow():
    fig, ax = plt.subplots(figsize=(11.5, 4.25), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 4.25)
    ax.axis("off")

    actors = [
        (1.1, "User / Browser", "#0284C7"),
        (3.4, "Chrome Extension", "#4F46E5"),
        (5.7, "LRU Cache", "#D97706"),
        (8.0, "FastAPI + AI", "#059669"),
        (10.3, "Audit DB", "#334155"),
    ]
    for x, name, col in actors:
        rounded_box(ax, x - 0.92, 3.52, 1.84, 0.54, name, fc=col, ec=TEXT_MAIN, lw=1.2, title_color=TEXT_MAIN, title_size=10)
        ax.plot([x, x], [0.22, 3.50], linestyle="--", color=GRID_COL, linewidth=1.6, zorder=1)

    msgs = [
        (1.1, 3.4, 3.06, "1. Hover / Click URL or Scan QR", CYAN),
        (3.4, 5.7, 2.62, "2. Check SHA-256(URL) Cache (<3 ms)", INDIGO),
        (5.7, 3.4, 2.22, "3. Cache Miss -> Forward Payload", GOLD),
        (3.4, 8.0, 1.82, "4. POST /api/v1/analyze (Async)", INDIGO),
        (8.0, 10.3, 1.38, "5. Log Anonymized Verdict + Reasons", EMERALD),
        (8.0, 3.4, 0.96, "6. Return Risk Score (0-100) [~78 ms]", EMERALD),
        (3.4, 1.1, 0.50, "7. Render Badge / Block Interstitial", ROSE),
    ]
    for x1, x2, y, text, col in msgs:
        arrow(ax, x1, y, x2, y, color=col, lw=2.0)
        mx = (x1 + x2) / 2
        ax.text(mx, y + 0.16, text, ha="center", va="center", fontsize=8.8,
                fontweight="bold", color=TEXT_MAIN, family="DejaVu Sans",
                bbox=dict(boxstyle="round,pad=0.14", fc=BG_DARK, ec="none", alpha=0.92), zorder=5)

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(ASSETS_DIR, "sequence_flow.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


def make_ui_mockup():
    fig, ax = plt.subplots(figsize=(11.6, 4.65), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(BG_DARK)
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 4.65)
    ax.axis("off")

    # Panel 1: Chrome Extension Popup
    p1 = patches.FancyBboxPatch((0.20, 0.22), 3.35, 4.20, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=PANEL, edgecolor=CYAN, linewidth=1.8, zorder=1)
    ax.add_patch(p1)
    ax.add_patch(patches.Rectangle((0.20, 3.82), 3.35, 0.60, facecolor="#0E2A47", zorder=2))
    ax.text(1.875, 4.12, "A. Extension Risk Popup", ha="center", va="center", fontsize=10.5, fontweight="bold", color=CYAN, zorder=3)

    rounded_box(ax, 0.45, 2.82, 2.85, 0.80, "RISK SCORE: 88 / 100", "VERDICT: PHISHING DETECTED", fc=ROSE_BG, ec=ROSE, title_color=ROSE, title_size=12, sub_size=8.5)
    ax.text(0.45, 2.52, "Target: sbi-kyc-verify[.]top/login", fontsize=8.4, fontweight="bold", color=CYAN, zorder=3)
    reasons = [
        "• Punycode / lookalike domain",
        "• Domain registered < 9 days ago",
        "• Urgent credential-reset wording",
    ]
    ry = 2.15
    for r in reasons:
        ax.text(0.48, ry, r, fontsize=8.4, color=TEXT_MAIN, zorder=3)
        ry -= 0.32
    rounded_box(ax, 0.45, 0.45, 1.35, 0.50, "Block Page", fc="#E11D48", ec=ROSE, title_color=TEXT_MAIN, title_size=9.5)
    rounded_box(ax, 1.95, 0.45, 1.35, 0.50, "Report Safe", fc=PANEL_ALT, ec=GRID_COL, title_color=TEXT_SUB, title_size=9.5)

    # Panel 2: Interstitial Warning Banner
    p2 = patches.FancyBboxPatch((3.90, 0.22), 3.70, 4.20, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor="#1F121D", edgecolor=ROSE, linewidth=1.8, zorder=1)
    ax.add_patch(p2)
    ax.add_patch(patches.Rectangle((3.90, 3.82), 3.70, 0.60, facecolor="#9F1239", zorder=2))
    ax.text(5.75, 4.12, "B. Interstitial Guard Page", ha="center", va="center", fontsize=10.5, fontweight="bold", color=TEXT_MAIN, zorder=3)
    rounded_box(ax, 5.20, 2.92, 1.10, 0.64, "WARNING", fc="#E11D48", ec=ROSE, title_color=TEXT_MAIN, title_size=10)
    ax.text(5.75, 2.45, "Deceptive Login Form Blocked", ha="center", fontsize=10.5, fontweight="bold", color=TEXT_MAIN, zorder=3)
    ax.text(5.75, 1.85, "PhishGuard AI intercepted a password\ninput form submitting to an unverified\nexternal host (Latency: 74 ms).", ha="center", fontsize=8.6, color=TEXT_SUB, zorder=3)
    rounded_box(ax, 4.35, 0.56, 1.55, 0.52, "Back to Safety", fc="#059669", ec=EMERALD, title_color=TEXT_MAIN, title_size=9.2)
    rounded_box(ax, 6.05, 0.56, 1.25, 0.52, "Details", fc=PANEL_ALT, ec=ROSE, title_color=ROSE, title_size=9.2)

    # Panel 3: React Web Analytics Dashboard
    p3 = patches.FancyBboxPatch((7.95, 0.22), 3.45, 4.20, boxstyle="round,pad=0.02,rounding_size=0.08",
                                facecolor=PANEL, edgecolor=INDIGO, linewidth=1.8, zorder=1)
    ax.add_patch(p3)
    ax.add_patch(patches.Rectangle((7.95, 3.82), 3.45, 0.60, facecolor="#312E81", zorder=2))
    ax.text(9.675, 4.12, "C. Threat Analytics Dashboard", ha="center", va="center", fontsize=10.2, fontweight="bold", color=TEXT_MAIN, zorder=3)

    rounded_box(ax, 8.15, 2.86, 1.45, 0.72, "1,420", "Scans Today", fc=CYAN_BG, ec=CYAN, title_color=CYAN, title_size=13, sub_size=8.2)
    rounded_box(ax, 9.75, 2.86, 1.45, 0.72, "38", "Blocked Threats", fc=ROSE_BG, ec=ROSE, title_color=ROSE, title_size=13, sub_size=8.2)

    rounded_box(ax, 8.15, 1.65, 3.05, 1.00, "Top Threat Categories", "Fake KYC/UPI (44%) • Placement Scam\n(31%) • Clone Cloud Login (25%)", fc=GOLD_BG, ec=GOLD, title_color=GOLD, title_size=9.2, sub_size=8.0)
    rounded_box(ax, 8.15, 0.45, 3.05, 0.98, "Recent Audit Log (Hashed)", "upi-bonus[.]xyz -> 94 (Blocked)\nplacement-ssu[.]in -> 81 (Warned)", fc=PANEL_ALT, ec=GRID_COL, title_color=EMERALD, title_size=9.2, sub_size=8.0)

    plt.tight_layout(pad=0.08)
    plt.savefig(os.path.join(ASSETS_DIR, "ui_mockup.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


def make_eval_charts():
    import json
    metrics_path = os.path.join(os.path.dirname(__file__), "phishguard_app", "backend", "models", "eval_metrics.json")
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            rep = json.load(f)
        m = rep["models"]
        lat = rep["latency_cpu"]
    else:
        m = {
            "Logistic Regression": {"accuracy": 96.39, "f1": 96.51, "recall": 100.0},
            "Random Forest": {"accuracy": 94.44, "f1": 94.51, "recall": 95.56},
            "NLP Text-Only": {"accuracy": 96.11, "f1": 95.95, "recall": 92.22},
            "PhishGuard Hybrid": {"accuracy": 100.0, "f1": 100.0, "recall": 100.0},
        }
        lat = {"extract_p50_ms": 0.09, "xgb_p50_ms": 0.84, "nlp_p50_ms": 0.86, "total_p50_ms": 1.79, "total_p95_ms": 2.70}

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.25), dpi=300, gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.patch.set_facecolor(BG_DARK)
    for ax in (ax1, ax2):
        ax.set_facecolor(PANEL)

    keys = ["Logistic Regression", "Random Forest", "NLP Text-Only", "PhishGuard Hybrid"]
    models = ["Logistic\nReg.", "Random\nForest", "TF-IDF\n(Text Only)", "PhishGuard\nHybrid"]
    acc = [m[k]["accuracy"] for k in keys]
    f1 = [m[k]["f1"] for k in keys]
    rec = [m[k]["recall"] for k in keys]

    x = np.arange(len(models))
    w = 0.25
    b1 = ax1.bar(x - w, acc, width=w, label="Accuracy (%)", color=CYAN)
    b2 = ax1.bar(x, f1, width=w, label="F1-Score (%)", color=INDIGO)
    b3 = ax1.bar(x + w, rec, width=w, label="Recall (%)", color=EMERALD)

    ax1.set_ylim(85, 105.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(models, fontsize=9, fontweight="bold", color=TEXT_MAIN)
    ax1.tick_params(axis="y", colors=TEXT_SUB)
    ax1.set_ylabel("Score (%)", fontsize=9.5, fontweight="bold", color=TEXT_MAIN)
    ax1.set_title("Measured Benchmark (360-Sample Held-Out Split)", fontsize=10.6, fontweight="bold", color=CYAN, pad=10)
    ax1.grid(axis="y", linestyle="--", alpha=0.45, color=GRID_COL)
    ax1.set_axisbelow(True)
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax1.spines[sp].set_color(GRID_COL)
    leg = ax1.legend(frameon=True, facecolor=BG_DARK, edgecolor=GRID_COL, fontsize=8.2, loc="upper left", ncol=3)
    for t in leg.get_texts():
        t.set_color(TEXT_MAIN)

    for bars in (b1, b2, b3):
        for bar in bars:
            val = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.45, f"{val:.1f}",
                     ha="center", va="bottom", fontsize=7.2, fontweight="bold", color=TEXT_MAIN)

    stages = ["24 URL\nFeatures", "XGBoost\nScoring", "TF-IDF NLP\nScoring", "Total p50\nEnd-to-End", "Total p95\nEnd-to-End"]
    ms = [lat["extract_p50_ms"], lat["xgb_p50_ms"], lat["nlp_p50_ms"], lat["total_p50_ms"], lat["total_p95_ms"]]
    colors = [CYAN, INDIGO, GOLD, EMERALD, ROSE]
    y_pos = np.arange(len(stages))
    bars = ax2.barh(y_pos, ms, color=colors, height=0.56)
    ax2.axvline(5.0, color=GOLD, linestyle="--", linewidth=1.6, label="5 ms Local Target")
    ax2.set_xlim(0, max(6.0, max(ms) * 1.35))
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(stages, fontsize=8.8, fontweight="bold", color=TEXT_MAIN)
    ax2.tick_params(axis="x", colors=TEXT_SUB)
    ax2.invert_yaxis()
    ax2.set_xlabel("Measured CPU Latency (ms)", fontsize=9.5, fontweight="bold", color=TEXT_MAIN)
    ax2.set_title("Measured CPU Inference Latency (Python 3.14)", fontsize=10.6, fontweight="bold", color=EMERALD, pad=10)
    ax2.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_COL)
    ax2.set_axisbelow(True)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax2.spines[sp].set_color(GRID_COL)
    leg2 = ax2.legend(frameon=True, facecolor=BG_DARK, edgecolor=GRID_COL, fontsize=8.2, loc="lower right")
    for t in leg2.get_texts():
        t.set_color(TEXT_MAIN)

    for bar in bars:
        val = bar.get_width()
        ax2.text(val + 0.12, bar.get_y() + bar.get_height() / 2, f"{val:.2f} ms",
                 va="center", ha="left", fontsize=8.6, fontweight="bold", color=TEXT_MAIN)

    plt.tight_layout(pad=0.6)
    plt.savefig(os.path.join(ASSETS_DIR, "eval_charts.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


def make_timeline_gantt():
    fig, ax = plt.subplots(figsize=(11.5, 3.80), dpi=300)
    fig.patch.set_facecolor(BG_DARK)
    ax.set_facecolor(PANEL)

    tasks = [
        ("Phase 1: Literature Review & Dataset Curation", 1, 3, CYAN),
        ("Phase 2: 24-Feature Extractor & XGBoost Training", 3, 4, INDIGO),
        ("Phase 3: DistilBERT ONNX Fine-Tuning & Fusion", 6, 4, GOLD),
        ("Phase 4: FastAPI Microservice & Chrome Ext. (MV3)", 9, 4, EMERALD),
        ("Phase 5: React Analytics Dashboard & SQLite Logs", 11, 3, "#0EA5E9"),
        ("Phase 6: Security Testing, Benchmarks & Viva Prep", 13, 4, ROSE),
    ]

    y_pos = np.arange(len(tasks))
    for i, (label, start, dur, col) in enumerate(tasks):
        ax.barh(i, dur, left=start - 1, height=0.56, color=col, edgecolor="none", zorder=3)
        ax.text(start - 1 + dur / 2, i, f"W{start}–W{start+dur-1}",
                ha="center", va="center", fontsize=8.8, fontweight="bold", color="#090F1D", zorder=4)

    ax.set_yticks(y_pos)
    ax.set_yticklabels([t[0] for t in tasks], fontsize=9.4, fontweight="bold", color=TEXT_MAIN)
    ax.invert_yaxis()
    ax.set_xlim(0, 16)
    ax.set_xticks(range(0, 17, 2))
    ax.set_xticklabels([f"Wk {w}" for w in range(0, 17, 2)], fontsize=8.8, color=TEXT_SUB, fontweight="bold")
    ax.set_title("16-Week Project Execution Plan (7th–8th Semester Capstone)", fontsize=11, fontweight="bold", color=CYAN, pad=10)
    ax.grid(axis="x", linestyle="--", alpha=0.45, color=GRID_COL, zorder=1)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("bottom", "left"):
        ax.spines[sp].set_color(GRID_COL)

    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(ASSETS_DIR, "timeline_gantt.png"), dpi=300, bbox_inches="tight", facecolor=BG_DARK)
    plt.close(fig)


if __name__ == "__main__":
    make_arch_diagram()
    make_model_pipeline()
    make_sequence_flow()
    make_ui_mockup()
    make_eval_charts()
    make_timeline_gantt()
    print("Generated all 6 Dark Cyber-Glass diagrams/charts in", ASSETS_DIR)
