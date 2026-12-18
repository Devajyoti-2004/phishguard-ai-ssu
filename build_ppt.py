"""Build the 18-slide Dark Cyber-Glass Keynote 7th-Semester CSE Project Presentation for SSU."""

import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE_DIR = os.path.dirname(__file__)
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
OUT_PPT = os.path.join(BASE_DIR, "PhishGuard_AI_7th_Sem_CSE_Project_SSU_Ready.pptx")

SSU_LOGO = os.path.join(ASSETS_DIR, "ssu_logo_hd.png")
ARCH_IMG = os.path.join(ASSETS_DIR, "arch_diagram.png")
MODEL_IMG = os.path.join(ASSETS_DIR, "model_pipeline.png")
SEQ_IMG = os.path.join(ASSETS_DIR, "sequence_flow.png")
UI_IMG = os.path.join(ASSETS_DIR, "ui_mockup.png")
EVAL_IMG = os.path.join(ASSETS_DIR, "eval_charts.png")
GANTT_IMG = os.path.join(ASSETS_DIR, "timeline_gantt.png")

BG_DIR = os.path.join(ASSETS_DIR, "backgrounds")
BG_HERO = os.path.join(BG_DIR, "bg_ai_hero.png")
BG_DARK_NEURAL = os.path.join(BG_DIR, "bg_dark_neural.png")
BG_DARK_ANALYTICS = os.path.join(BG_DIR, "bg_dark_analytics.png")

NEURAL_SLIDES = {2, 5, 7, 8, 9, 10, 13}
ANALYTICS_SLIDES = {4, 11, 14, 16, 17, 18, 19}

# Dark Cyber-Glass Palette
BG_DARK = RGBColor(9, 14, 26)        # #090E1A
PANEL = RGBColor(18, 28, 49)         # #121C31
PANEL_ALT = RGBColor(24, 37, 63)     # #18253F
PANEL_HEADER = RGBColor(14, 22, 38)  # #0E1626
GRID_BORDER = RGBColor(42, 61, 95)   # #2A3D5F

WHITE = RGBColor(248, 250, 252)      # #F8FAFC
ICE = RGBColor(203, 213, 225)        # #CBD5E1
MUTED = RGBColor(148, 163, 184)      # #94A3B8

CYAN = RGBColor(56, 189, 248)        # #38BDF8
CYAN_BG = RGBColor(12, 37, 58)       # #0C253A
INDIGO = RGBColor(129, 140, 248)     # #818CF8
INDIGO_BG = RGBColor(26, 30, 63)     # #1A1E3F
GOLD = RGBColor(251, 191, 36)        # #FBBF24
GOLD_BG = RGBColor(45, 35, 14)       # #2D230E
EMERALD = RGBColor(52, 211, 153)     # #34D399
EMERALD_BG = RGBColor(13, 43, 36)    # #0D2B24
ROSE = RGBColor(251, 113, 133)       # #FB7185
ROSE_BG = RGBColor(51, 20, 34)       # #331422

DISPLAY_FONT = "Century Gothic"
BODY_FONT = "Dubai"
CODE_FONT = "Cascadia Code"
TOTAL_SLIDES = 20


def tag_shapes(slide, start_idx, tag):
    for idx in range(start_idx, len(slide.shapes)):
        slide.shapes[idx].name = f"{tag}|{idx}"


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_bg_image(slide, img_path, tag="static_bg"):
    if os.path.exists(img_path):
        pic = slide.shapes.add_picture(img_path, Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))
        pic.name = tag


def add_rect(slide, x, y, w, h, fill_color=PANEL, border_color=None, border_pt=1.0, rounded=False, radius=0.05):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = radius
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_circle(slide, x, y, size, fill_color=CYAN, border_color=None, border_pt=1.0):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(size), Inches(size))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    return shp


def add_textbox(
    slide, x, y, w, h, text="", font_size=13, bold=False, color=ICE,
    align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, margin=0.03, font_name=BODY_FONT
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def add_bullets(
    slide, x, y, w, h, items, font_size=12.2, space_after=6,
    text_color=ICE, bullet_char="▸ ", lead_color=WHITE, font_name=BODY_FONT
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.12
        if isinstance(item, tuple):
            lead, body = item
            r0 = p.add_run()
            r0.text = f"{bullet_char}{lead}: "
            r0.font.name = font_name
            r0.font.size = Pt(font_size)
            r0.font.bold = True
            r0.font.color.rgb = lead_color
            r1 = p.add_run()
            r1.text = body
            r1.font.name = font_name
            r1.font.size = Pt(font_size)
            r1.font.bold = False
            r1.font.color.rgb = text_color
        else:
            r = p.add_run()
            r.text = f"{bullet_char}{item}"
            r.font.name = font_name
            r.font.size = Pt(font_size)
            r.font.color.rgb = text_color
    return tb


def add_glass_card(slide, x, y, w, h, title, accent=CYAN, bg=PANEL, title_size=14, left_bar=False):
    add_rect(slide, x, y, w, h, fill_color=bg, border_color=accent, border_pt=1.1, rounded=True, radius=0.05)
    if left_bar:
        add_rect(slide, x, y + 0.14, 0.08, h - 0.28, fill_color=accent, rounded=True, radius=0.4)
        add_textbox(slide, x + 0.22, y + 0.14, w - 0.36, 0.38, title, font_size=title_size, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
    else:
        add_rect(slide, x + 0.18, y + 0.02, 1.35, 0.055, fill_color=accent, rounded=True, radius=0.5)
        add_textbox(slide, x + 0.18, y + 0.16, w - 0.36, 0.38, title, font_size=title_size, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)


def add_pill(slide, x, y, w, h, text, fill_color=CYAN_BG, border_color=CYAN, text_color=CYAN, font_size=9.5):
    add_rect(slide, x, y, w, h, fill_color=fill_color, border_color=border_color, border_pt=1.0, rounded=True, radius=0.45)
    add_textbox(slide, x, y, w, h, text, font_size=font_size, bold=True, color=text_color,
                align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT)


def add_picture_fit(slide, img_path, x, y, w, h, pad=0.08):
    if not os.path.exists(img_path):
        return
    with Image.open(img_path) as im:
        iw, ih = im.size
    max_w = w - 2 * pad
    max_h = h - 2 * pad
    scale = min(max_w / iw, max_h / ih)
    draw_w = iw * scale
    draw_h = ih * scale
    cx = x + (w - draw_w) / 2
    cy = y + (h - draw_h) / 2
    slide.shapes.add_picture(img_path, Inches(cx), Inches(cy), width=Inches(draw_w), height=Inches(draw_h))


def style_cell(cell, text, font_size=11, bold=False, color=ICE, bg_color=None, align=PP_ALIGN.LEFT, font_name=BODY_FONT):
    if bg_color is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = bg_color
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.10)
    cell.margin_right = Inches(0.10)
    cell.margin_top = Inches(0.06)
    cell.margin_bottom = Inches(0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = color


def add_header_footer(slide, kicker, title, slide_num, accent=CYAN):
    set_slide_bg(slide, BG_DARK)
    if slide_num in NEURAL_SLIDES:
        bg_img = BG_DARK_NEURAL
    elif slide_num in ANALYTICS_SLIDES:
        bg_img = BG_DARK_ANALYTICS
    else:
        bg_img = BG_HERO
    add_bg_image(slide, bg_img, tag=f"static_bg_{slide_num}")

    # Top glowing neon bar
    add_rect(slide, 0, 0, 13.333, 0.06, fill_color=PANEL_ALT)
    add_rect(slide, 0, 0, 4.2, 0.06, fill_color=accent)

    # Kicker pill + Display Title
    pill_w = max(1.65, min(3.10, len(kicker) * 0.115 + 0.45))
    add_pill(slide, 0.65, 0.19, pill_w, 0.27, kicker.upper(), fill_color=CYAN_BG if accent == CYAN else PANEL_ALT, border_color=accent, text_color=accent, font_size=8.8)
    add_textbox(slide, 0.65, 0.50, 11.1, 0.54, title, font_size=23.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)

    if os.path.exists(SSU_LOGO):
        slide.shapes.add_picture(SSU_LOGO, Inches(12.14), Inches(0.20), width=Inches(0.66), height=Inches(0.66))

    # Glowing gradient divider
    add_rect(slide, 0.65, 1.12, 12.03, 0.015, fill_color=GRID_BORDER)
    add_rect(slide, 0.65, 1.12, 2.40, 0.022, fill_color=accent)

    # Sleek Footer
    add_rect(slide, 0.65, 6.98, 12.03, 0.012, fill_color=GRID_BORDER)
    add_textbox(
        slide, 0.65, 7.04, 9.6, 0.30,
        "Seacom Skills University  |  Department of Computer Science & Engineering  •  7th Semester Project",
        font_size=9.5, bold=False, color=MUTED, margin=0, font_name=BODY_FONT
    )
    add_pill(slide, 11.55, 7.03, 1.13, 0.26, f"{slide_num} / {TOTAL_SLIDES}", fill_color=PANEL_ALT, border_color=GRID_BORDER, text_color=ICE, font_size=8.8)


# ==============================================================================
# SLIDE BUILDERS (18 SLIDES — VARIED MODERN BENTO & KEYNOTE LAYOUTS)
# ==============================================================================

def slide_01_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, BG_DARK)
    add_bg_image(slide, BG_HERO, tag="static_bg_1")

    add_rect(slide, 0, 0, 13.333, 0.09, fill_color=GOLD)
    add_rect(slide, 0, 7.41, 13.333, 0.09, fill_color=CYAN)

    if os.path.exists(SSU_LOGO):
        slide.shapes.add_picture(SSU_LOGO, Inches(0.65), Inches(0.36), width=Inches(1.18), height=Inches(1.18))

    n0 = len(slide.shapes)
    add_textbox(slide, 2.02, 0.42, 8.5, 0.44, "SEACOM SKILLS UNIVERSITY", font_size=22, bold=True, color=GOLD, margin=0, font_name=DISPLAY_FONT)
    add_textbox(
        slide, 2.02, 0.88, 8.5, 0.36,
        "Department of Computer Science & Engineering  •  7th Semester Major Project Presentation",
        font_size=13, color=ICE, margin=0, font_name=BODY_FONT
    )
    tag_shapes(slide, n0, "anim|1|fade")

    n1 = len(slide.shapes)
    add_rect(slide, 0.65, 1.98, 0.08, 3.35, fill_color=CYAN, rounded=True, radius=0.4)
    add_pill(slide, 0.94, 1.98, 2.75, 0.34, "TRENDING AI & CYBERSECURITY", fill_color=CYAN_BG, border_color=CYAN, text_color=CYAN, font_size=9.5)

    add_textbox(
        slide, 0.94, 2.50, 7.15, 1.85,
        "PhishGuard AI:\nReal-Time Phishing URL,\nEmail & QR-Scam Shield",
        font_size=34, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT,
    )
    add_textbox(
        slide, 0.94, 4.50, 7.15, 0.85,
        "A Hybrid Machine Learning & Explainable NLP Browser Defense Framework\nfor Everyday Cyber Safety",
        font_size=15, color=MUTED, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|rise")

    # Right Student Card (Group of 3 Students)
    n2 = len(slide.shapes)
    add_rect(slide, 8.35, 1.48, 4.35, 5.48, fill_color=PANEL, border_color=GOLD, border_pt=1.4, rounded=True, radius=0.04)
    add_rect(slide, 8.35, 1.48, 4.35, 0.44, fill_color=GOLD)
    add_textbox(slide, 8.55, 1.50, 3.95, 0.40, "SUBMITTED BY", font_size=12, bold=True, color=BG_DARK, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT)

    students = [
        ("STUDENT 01", "DEVAJYOTI GHOSH", "1110300423006", "23111030041137", CYAN),
        ("STUDENT 02", "ARSIL AZIM SHAIKH", "1110300423004", "23111030041135", EMERALD),
        ("STUDENT 03", "SUMON GHOSH", "1110300423021", "23111030041152", INDIGO),
    ]
    y_pos = 2.06
    for tag, name, roll, reg, col in students:
        add_rect(slide, 8.56, y_pos + 0.04, 0.06, 0.84, fill_color=col, rounded=True, radius=0.5)
        add_textbox(slide, 8.74, y_pos, 3.75, 0.18, tag, font_size=8.0, bold=True, color=col, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 8.74, y_pos + 0.17, 3.75, 0.28, name, font_size=12.0, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 8.74, y_pos + 0.45, 3.75, 0.22, f"Roll No.: {roll}", font_size=10.0, bold=False, color=ICE, margin=0, font_name=BODY_FONT)
        add_textbox(slide, 8.74, y_pos + 0.66, 3.75, 0.22, f"Reg. No.: {reg}", font_size=10.0, bold=False, color=MUTED, margin=0, font_name=BODY_FONT)
        y_pos += 1.04

    add_rect(slide, 8.56, 5.20, 3.92, 0.015, fill_color=GRID_BORDER)
    shared = [
        ("COURSE & BRANCH", "B.Tech in Computer Science & Engineering"),
        ("SEMESTER & SESSION", "7th Semester  |  Session: 2023–2027"),
    ]
    y_sh = 5.34
    for label, val in shared:
        add_textbox(slide, 8.56, y_sh, 3.92, 0.20, label, font_size=8.2, bold=True, color=GOLD, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 8.56, y_sh + 0.19, 3.92, 0.32, val, font_size=11.2, bold=True, color=WHITE, margin=0, font_name=BODY_FONT)
        y_sh += 0.72
    tag_shapes(slide, n2, "anim|3|flyleft")


def slide_02_agenda(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Roadmap", "Presentation Outline & Project Flow", 2, accent=CYAN)

    items = [
        ("01", "Problem & Literature Gap", "Rise of zero-day phishing, UPI/KYC scams, and limits of static blocklists.", CYAN, CYAN_BG),
        ("02", "Objectives & 3-Tier Design", "Sub-150 ms hybrid architecture built for real-world browser safety.", INDIGO, INDIGO_BG),
        ("03", "Datasets & 24 Features", "Lexical, structural, TLS, and DOM features curated from public corpora.", GOLD, GOLD_BG),
        ("04", "Hybrid AI & Risk Fusion", "XGBoost + DistilBERT (ONNX) fusion with SHAP reason codes.", EMERALD, EMERALD_BG),
        ("05", "Modules, API & UI Mockup", "FastAPI REST microservice, Chrome MV3 extension, and React dashboard.", CYAN, CYAN_BG),
        ("06", "Benchmarks, QA & Roadmap", "Prototype metrics, edge-case testing, 16-week plan & future scope.", ROSE, ROSE_BG),
    ]
    positions = [
        (0.65, 1.42), (4.72, 1.42), (8.79, 1.42),
        (0.65, 4.18), (4.72, 4.18), (8.79, 4.18),
    ]
    for idx, ((num, title, desc, col, pill_bg), (x, y)) in enumerate(zip(items, positions)):
        n = len(slide.shapes)
        add_rect(slide, x, y, 3.88, 2.42, fill_color=PANEL, border_color=col, border_pt=1.1, rounded=True, radius=0.05)
        add_rect(slide, x, y + 0.18, 0.08, 2.06, fill_color=col, rounded=True, radius=0.4)
        add_pill(slide, x + 0.28, y + 0.26, 0.92, 0.30, f"PART {num}", fill_color=pill_bg, border_color=col, text_color=col, font_size=9)
        add_textbox(slide, x + 2.85, y + 0.14, 0.85, 0.65, num, font_size=30, bold=True, color=PANEL_ALT, align=PP_ALIGN.RIGHT, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.28, y + 0.74, 3.36, 0.44, title, font_size=14.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.28, y + 1.24, 3.36, 0.95, desc, font_size=12, color=ICE, margin=0, font_name=BODY_FONT)
        tag_shapes(slide, n, f"anim|{(idx // 3) + 1}|rise")


def slide_03_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Motivation", "Why Phishing & Scam Defense Matters Today", 3, accent=ROSE)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.34, 12.03, 1.15, fill_color=ROSE_BG, border_color=ROSE, border_pt=1.3, rounded=True, radius=0.06)
    add_pill(slide, 0.88, 1.48, 2.25, 0.26, "PROBLEM STATEMENT", fill_color=PANEL, border_color=ROSE, text_color=ROSE, font_size=8.6)
    add_textbox(
        slide, 0.88, 1.80, 11.55, 0.60,
        "Students, faculty, and everyday users face rapidly mutating zero-day phishing links, fake UPI/KYC alerts, "
        "clone placement portals, and malicious QR codes ('quishing') that evade static blocklists before takedown.",
        font_size=13.2, bold=True, color=WHITE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n0, "anim|1|fade")

    cards = [
        ("< 24h", "Ephemeral Zero-Day Domains", CYAN, [
            ("Short Lifespan", "Lookalike domains (.top, .xyz, .click) stay live only for hours."),
            ("Blacklist Lag", "Blocklists take hours to update, leaving early victims exposed."),
            ("URL Obfuscation", "Shorteners, IP hosts & homoglyphs (paypa1) fool visual checks."),
        ]),
        ("0 Typos", "AI-Crafted Social Engineering", INDIGO, [
            ("Fluent Lure Copy", "Modern scam emails mimic authentic bank/HR/university tone."),
            ("Urgency Triggers", "Fake KYC blocks & scholarship deadlines pressure quick clicks."),
            ("Text-Blind Filters", "Pure URL filters miss legitimate cloud forms abused for theft."),
        ]),
        ("QR + URL", "Campus & Everyday Impact", GOLD, [
            ("Placement Scams", "Students receive spoofed internship & fee-payment links."),
            ("QR Phishing", "Malicious QR codes hide destination URLs until scanned."),
            ("Zero Explanation", "Users ignore generic alerts without clear human reasons."),
        ]),
    ]
    xs = [0.65, 4.75, 8.85]
    for idx, (x, (hero, title, col, bullets)) in enumerate(zip(xs, cards)):
        n = len(slide.shapes)
        add_rect(slide, x, 2.68, 3.83, 4.06, fill_color=PANEL, border_color=col, border_pt=1.1, rounded=True, radius=0.05)
        add_textbox(slide, x + 0.22, 2.82, 3.40, 0.56, hero, font_size=28, bold=True, color=col, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.22, 3.42, 3.40, 0.36, title, font_size=13.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_rect(slide, x + 0.22, 3.84, 3.39, 0.015, fill_color=GRID_BORDER)
        add_bullets(slide, x + 0.20, 3.98, 3.42, 2.62, bullets, font_size=11.6, space_after=8)
        tag_shapes(slide, n, f"anim|{idx + 2}|rise")


def slide_04_literature(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Literature Survey", "Existing Approaches vs. Research Gap", 4, accent=EMERALD)

    n0 = len(slide.shapes)
    rows, cols = 5, 4
    tbl_shape = slide.shapes.add_table(rows, cols, Inches(0.65), Inches(1.36), Inches(12.03), Inches(3.85))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.60)
    tbl.columns[1].width = Inches(3.10)
    tbl.columns[2].width = Inches(3.30)
    tbl.columns[3].width = Inches(3.03)

    headers = ["Approach Category", "How It Works", "Key Limitation", "PhishGuard AI Advantage"]
    for c, h in enumerate(headers):
        style_cell(tbl.cell(0, c), h, font_size=11.5, bold=True, color=BG_DARK, bg_color=CYAN if c == 3 else GOLD, font_name=DISPLAY_FONT)

    data = [
        ("1. Static Blocklists\n(Safe Browsing, PhishTank)",
         "Matches visited URLs against known malicious domain hashes.",
         "Zero-day blind spot: misses newly minted links until reported.",
         "Predicts risk on unseen URLs via 24 lexical/TLS features."),
        ("2. Rule-Based Heuristics\n(Regex / Keyword Filters)",
         "Flags hardcoded tokens like 'verify-bank' or '@' in URLs.",
         "High false positives and brittle against obfuscated shorteners.",
         "Trained XGBoost learns non-linear feature interactions."),
        ("3. Cloud LLM Classifiers\n(GPT / Large Transformers)",
         "Sends full page/email text to external LLM APIs for verdict.",
         "High latency (1–3 s), recurring API cost, and privacy risk.",
         "Local DistilBERT INT8 ONNX runs on CPU in ~46 ms."),
        ("4. Black-Box ML Models\n(Single-Modality Classifiers)",
         "Uses only URL strings or only text without reason attribution.",
         "Opaque scores confuse users and miss cross-modal scams.",
         "Dual-branch fusion + SHAP top-3 human reason tags."),
    ]
    for r_idx, row in enumerate(data, start=1):
        bg = PANEL if r_idx % 2 == 1 else PANEL_ALT
        for c_idx, val in enumerate(row):
            col_txt = EMERALD if c_idx == 3 else (WHITE if c_idx == 0 else ICE)
            is_bold = c_idx in (0, 3)
            style_cell(tbl.cell(r_idx, c_idx), val, font_size=11.2, bold=is_bold, color=col_txt, bg_color=bg)
    tag_shapes(slide, n0, "anim|1|fade")

    n1 = len(slide.shapes)
    add_glass_card(slide, 0.65, 5.42, 12.03, 1.32, "Identified Research Gap", accent=CYAN, bg=CYAN_BG, title_size=13.5, left_bar=True)
    add_textbox(
        slide, 0.88, 5.92, 11.55, 0.68,
        "A lightweight, privacy-preserving, explainable hybrid engine is needed — uniting fast tabular URL/TLS ML with "
        "quantized NLP urgency detection in under 150 ms inside a student-built browser extension.",
        font_size=12.8, bold=False, color=WHITE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|rise")


def slide_05_objectives(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Project Charter", "Objectives, Deliverables & Impact", 5, accent=INDIGO)

    # Left: Connected Numbered Timeline inside Dark Glass Panel
    n0 = len(slide.shapes)
    add_glass_card(slide, 0.65, 1.36, 7.45, 5.38, "Core Engineering Objectives", accent=CYAN, title_size=14.5)
    add_rect(slide, 1.13, 2.25, 0.03, 3.85, fill_color=GRID_BORDER)

    objectives = [
        ("01", "Zero-Day URL Detection", "Extract 24 lexical, punycode, entropy & TLS features (>= 95% F1 target).", CYAN),
        ("02", "Semantic Scam NLP", "Fine-tune quantized DistilBERT (ONNX) for credential-harvesting lures.", INDIGO),
        ("03", "Explainable Risk Score", "Fuse signals into a 0–100 score + Top-3 SHAP human reason codes.", GOLD),
        ("04", "Real-Time Browser Guard", "Chrome MV3 extension + QR decoder with < 150 ms p95 CPU latency.", EMERALD),
        ("05", "Privacy-First Telemetry", "Hash URLs (SHA-256) before SQLite logging & React dashboard trends.", ROSE),
    ]
    oy = 2.02
    for num, head, body, col in objectives:
        add_circle(slide, 0.92, oy + 0.06, 0.44, fill_color=PANEL_ALT, border_color=col, border_pt=1.5)
        add_textbox(slide, 0.92, oy + 0.06, 0.44, 0.44, num, font_size=11, bold=True, color=col, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 1.52, oy, 6.35, 0.30, head, font_size=12.8, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 1.52, oy + 0.31, 6.35, 0.46, body, font_size=11.4, color=ICE, margin=0, font_name=BODY_FONT)
        oy += 0.92
    tag_shapes(slide, n0, "anim|1|rise")

    # Right Stacked Bento Cards
    n1 = len(slide.shapes)
    add_glass_card(slide, 8.35, 1.36, 4.33, 2.55, "In-Scope Deliverables", accent=EMERALD, bg=EMERALD_BG, title_size=14, left_bar=True)
    add_bullets(slide, 8.58, 1.94, 3.92, 1.85, [
        "XGBoost + DistilBERT ONNX models",
        "FastAPI REST inference service",
        "Chrome MV3 Extension + QR guard",
        "React + SQLite Threat Dashboard",
    ], font_size=11.8, space_after=6)
    tag_shapes(slide, n1, "anim|2|flyleft")

    n2 = len(slide.shapes)
    add_glass_card(slide, 8.35, 4.15, 4.33, 2.59, "Target Beneficiaries", accent=GOLD, bg=GOLD_BG, title_size=14, left_bar=True)
    add_bullets(slide, 8.58, 4.74, 3.92, 1.85, [
        ("Students", "Blocks fake internship & fee-portal links."),
        ("Faculty & Admin", "Guards institutional webmail logins."),
        ("Everyday Users", "Flags UPI/KYC & QR scams instantly."),
    ], font_size=11.8, space_after=8)
    tag_shapes(slide, n2, "anim|3|flyleft")


def slide_06_proposed_overview(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Proposed Solution", "PhishGuard AI: 3-Tier Layered Architecture", 6, accent=CYAN)

    # Horizontal Stacked Layer-Cake (breaks 3-column monotony!)
    layers = [
        ("TIER 01", "CLIENT LAYER", "Chrome Extension (MV3) + QR Guard", CYAN, CYAN_BG, [
            ("Passive Link Hover", "Inspects hyperlinks & active URLs silently"),
            ("QR Code Decoder", "Extracts hidden QR URLs before navigation"),
            ("Interstitial Guard", "Blocks fake login forms with Top-3 reasons"),
        ]),
        ("TIER 02", "INFERENCE LAYER", "FastAPI + Dual-Branch Hybrid AI Engine", INDIGO, INDIGO_BG, [
            ("SHA-256 LRU Cache", "Repeated domains resolve in < 3 ms"),
            ("XGBoost URL Engine", "24 lexical, DNS & TLS features (~8 ms)"),
            ("DistilBERT ONNX + SHAP", "Urgency NLP (~46 ms) + Risk Fusion"),
        ]),
        ("TIER 03", "ANALYTICS LAYER", "React Threat Dashboard + SQLite Telemetry", EMERALD, EMERALD_BG, [
            ("Hashed Scan History", "Zero-PII domain hash & verdict log"),
            ("Allowlist Feedback", "1-click safe report improves calibration"),
            ("Attack Trend Charts", "Tracks UPI, placement & login scams"),
        ]),
    ]
    y = 1.40
    for idx, (num, tag, title, col, bg, chips) in enumerate(layers):
        n = len(slide.shapes)
        add_rect(slide, 0.65, y, 12.03, 1.62, fill_color=PANEL, border_color=col, border_pt=1.2, rounded=True, radius=0.06)
        # Left solid badge block
        add_rect(slide, 0.65, y, 2.55, 1.62, fill_color=bg, border_color=col, border_pt=1.0, rounded=True, radius=0.06)
        add_textbox(slide, 0.80, y + 0.22, 2.25, 0.42, num, font_size=22, bold=True, color=col, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 0.80, y + 0.68, 2.25, 0.30, tag, font_size=10, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 0.80, y + 1.00, 2.25, 0.48, title, font_size=10, color=ICE, margin=0, font_name=BODY_FONT)

        # 3 horizontal feature chips inside each layer
        cx = 3.42
        for c_title, c_desc in chips:
            add_rect(slide, cx, y + 0.20, 2.95, 1.22, fill_color=PANEL_ALT, border_color=GRID_BORDER, border_pt=0.9, rounded=True, radius=0.06)
            add_rect(slide, cx + 0.14, y + 0.34, 0.65, 0.045, fill_color=col, rounded=True, radius=0.5)
            add_textbox(slide, cx + 0.14, y + 0.44, 2.68, 0.32, c_title, font_size=11.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
            add_textbox(slide, cx + 0.14, y + 0.76, 2.68, 0.56, c_desc, font_size=10.6, color=ICE, margin=0, font_name=BODY_FONT)
            cx += 3.08
        tag_shapes(slide, n, f"anim|{idx + 1}|rise")
        y += 1.80


def slide_07_architecture(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "System Design", "End-to-End 3-Tier Architecture Diagram", 7, accent=CYAN)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 4.82, fill_color=RGBColor(11, 18, 33), border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, ARCH_IMG, 0.65, 1.32, 12.03, 4.82, pad=0.10)
    tag_shapes(slide, n0, "anim|1|zoom")

    n1 = len(slide.shapes)
    add_rect(slide, 0.65, 6.24, 12.03, 0.56, fill_color=CYAN_BG, border_color=CYAN, border_pt=1.0, rounded=True, radius=0.08)
    add_textbox(
        slide, 0.85, 6.30, 11.63, 0.44,
        "Design Principle: Decoupled REST microservice allows the same AI backend to protect Chrome, Edge, QR scanners, and campus mail gateways.",
        font_size=11.8, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|fade")


def slide_08_dataset_features(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Data Engineering", "Benchmark Datasets & 24 Engineered URL Features", 8, accent=INDIGO)

    n0 = len(slide.shapes)
    add_glass_card(slide, 0.65, 1.36, 5.10, 5.38, "Public Datasets & Split", accent=INDIGO, title_size=14.5)
    ds = [
        ("PhiUSIIL / UCI Phishing", "Balanced benign & malicious URLs with webpage structure.", CYAN),
        ("PhishTank & OpenPhish", "Freshly verified active phishing URLs for zero-day tests.", ROSE),
        ("Tranco Top-1M Benign", "High-reputation domains to suppress false alarms.", EMERALD),
        ("Nazario & Enron Corpus", "Phishing vs. safe emails for DistilBERT fine-tuning.", GOLD),
    ]
    dy = 1.96
    for title, desc, col in ds:
        add_rect(slide, 0.86, dy, 4.68, 0.96, fill_color=PANEL_ALT, border_color=col, border_pt=0.9, rounded=True, radius=0.06)
        add_rect(slide, 0.86, dy + 0.14, 0.06, 0.68, fill_color=col, rounded=True, radius=0.5)
        add_textbox(slide, 1.04, dy + 0.12, 4.38, 0.30, title, font_size=12, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, 1.04, dy + 0.44, 4.38, 0.44, desc, font_size=10.8, color=ICE, margin=0, font_name=BODY_FONT)
        dy += 1.08
    add_pill(slide, 0.86, 6.26, 4.68, 0.32, "STRATIFIED SPLIT: 70% TRAIN  |  15% VAL  |  15% TEST", fill_color=INDIGO_BG, border_color=INDIGO, text_color=INDIGO, font_size=8.8)
    tag_shapes(slide, n0, "anim|1|rise")

    feat_groups = [
        ("07", "Lexical Features", CYAN, [
            "URL & hostname character length",
            "Dots, hyphens, '@', '?', '=' counts",
            "Shannon entropy & digit ratio",
        ]),
        ("06", "Structural & Spoofing", ROSE, [
            "IPv4/IPv6 literal hostnames",
            "Punycode ('xn--') homoglyphs",
            "Subdomain depth & risky TLDs",
        ]),
        ("06", "Host, DNS & TLS", GOLD, [
            "WHOIS domain age (< 30 days)",
            "SSL cert validity & issuer type",
            "Redirect hops & URL shorteners",
        ]),
        ("05", "Page DOM & Forms", EMERALD, [
            "Password input on non-HTTPS",
            "External form action target",
            "Hidden iframe & favicon mismatch",
        ]),
    ]
    coords = [(6.00, 1.36), (9.42, 1.36), (6.00, 4.16), (9.42, 4.16)]
    for idx, ((cnt, title, col, items), (x, y)) in enumerate(zip(feat_groups, coords)):
        n = len(slide.shapes)
        add_rect(slide, x, y, 3.26, 2.58, fill_color=PANEL, border_color=col, border_pt=1.1, rounded=True, radius=0.05)
        add_textbox(slide, x + 2.35, y + 0.12, 0.75, 0.50, cnt, font_size=24, bold=True, color=col, align=PP_ALIGN.RIGHT, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.18, y + 0.22, 2.20, 0.36, title, font_size=12.8, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_rect(slide, x + 0.18, y + 0.64, 2.90, 0.015, fill_color=GRID_BORDER)
        add_bullets(slide, x + 0.16, y + 0.76, 2.92, 1.70, items, font_size=11.0, space_after=6)
        tag_shapes(slide, n, f"anim|{2 + (idx // 2)}|rise")


def slide_09_model_pipeline(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "AI & Explainability", "Hybrid Dual-Branch Model & Risk Fusion Logic", 9, accent=INDIGO)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 4.10, fill_color=RGBColor(11, 18, 33), border_color=INDIGO, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, MODEL_IMG, 0.65, 1.32, 12.03, 4.10, pad=0.10)
    tag_shapes(slide, n0, "anim|1|zoom")

    thresholds = [
        ("0 – 30  SAFE", "Green Badge • Seamless browsing with zero interruption.", EMERALD, EMERALD_BG),
        ("31 – 69  SUSPICIOUS", "Amber Banner • Top-3 risk cues shown before credential entry.", GOLD, GOLD_BG),
        ("70 – 100  PHISHING", "Red Interstitial • Blocks form submission & logs threat hash.", ROSE, ROSE_BG),
    ]
    xs = [0.65, 4.75, 8.85]
    n1 = len(slide.shapes)
    for x, (lbl, desc, col, bg) in zip(xs, thresholds):
        add_glass_card(slide, x, 5.58, 3.83, 1.18, lbl, accent=col, bg=bg, title_size=12.5, left_bar=True)
        add_textbox(slide, x + 0.22, 6.08, 3.45, 0.60, desc, font_size=11.2, color=WHITE, margin=0, font_name=BODY_FONT)
    tag_shapes(slide, n1, "anim|2|rise")


def slide_10_sequence(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Runtime Workflow", "Data Flow & Real-Time Request Sequence", 10, accent=CYAN)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 4.30, fill_color=RGBColor(11, 18, 33), border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, SEQ_IMG, 0.65, 1.32, 12.03, 4.30, pad=0.10)
    tag_shapes(slide, n0, "anim|1|wipe")

    notes = [
        ("< 3 ms  Cache Hit", "Popular domains resolve from SHA-256 LRU cache instantly.", CYAN),
        ("~78 ms  Cold Inference", "Parallel XGBoost + DistilBERT ONNX scoring + SHAP tags.", INDIGO),
        ("Local Fallback", "Built-in extension lexical & punycode guard if API is offline.", GOLD),
    ]
    xs = [0.65, 4.75, 8.85]
    n1 = len(slide.shapes)
    for x, (t, d, col) in zip(xs, notes):
        add_glass_card(slide, x, 5.76, 3.83, 1.06, t, accent=col, bg=PANEL, title_size=12, left_bar=True)
        add_textbox(slide, x + 0.22, 6.22, 3.46, 0.52, d, font_size=10.8, color=ICE, margin=0, font_name=BODY_FONT)
    tag_shapes(slide, n1, "anim|2|rise")


def slide_11_tech_stack(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Engineering Stack", "Technology Stack & Hardware Requirements", 11, accent=EMERALD)

    stack_cards = [
        ("Frontend & Extension", CYAN, CYAN_BG, ["Chrome MV3", "Service Worker", "jsQR Decoder", "React 18", "Tailwind CSS", "Recharts"],
         "Content scripts inspect hovered URLs & DOM forms; React dashboard visualizes trends."),
        ("Backend & AI Runtime", INDIGO, INDIGO_BG, ["Python 3.11+", "FastAPI", "XGBoost", "DistilBERT", "ONNX INT8", "SHAP"],
         "Asynchronous REST inference runs tabular ML + quantized NLP concurrently on CPU."),
        ("Storage, QA & DevOps", EMERALD, EMERALD_BG, ["SQLite / PG", "LRU Cache", "Pytest", "Locust", "Docker", "Git / GitHub"],
         "SHA-256 telemetry logging, automated unit/load tests & containerized deployment."),
    ]
    xs = [0.65, 4.75, 8.85]
    n0 = len(slide.shapes)
    for x, (title, col, bg, pills, desc) in zip(xs, stack_cards):
        add_glass_card(slide, x, 1.36, 3.83, 3.18, title, accent=col, title_size=13.5)
        px, py = x + 0.18, 1.92
        for p_idx, p_txt in enumerate(pills):
            pw = 1.66
            col_x = px + (p_idx % 2) * 1.76
            row_y = py + (p_idx // 2) * 0.42
            add_pill(slide, col_x, row_y, pw, 0.32, p_txt, fill_color=bg, border_color=col, text_color=col, font_size=9.2)
        add_textbox(slide, x + 0.18, 3.30, 3.47, 1.10, desc, font_size=11.4, color=ICE, margin=0, font_name=BODY_FONT)
    tag_shapes(slide, n0, "anim|1|rise")

    n1 = len(slide.shapes)
    add_glass_card(slide, 0.65, 4.72, 12.03, 2.06, "System Requirements  (100% Open-Source — Rs. 0 Paid API Dependency)", accent=GOLD, title_size=13)
    tbl_shape = slide.shapes.add_table(3, 4, Inches(0.85), Inches(5.28), Inches(11.63), Inches(1.32))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(2.20)
    tbl.columns[1].width = Inches(3.20)
    tbl.columns[2].width = Inches(3.20)
    tbl.columns[3].width = Inches(3.03)
    for c, h in enumerate(["Environment", "CPU & RAM", "Storage & OS", "Notes"]):
        style_cell(tbl.cell(0, c), h, font_size=10.8, bold=True, color=BG_DARK, bg_color=GOLD, font_name=DISPLAY_FONT)
    rows_hw = [
        ("Runtime (Inference)", "Intel i5 / Ryzen 5, 8 GB RAM", "2 GB free disk, Windows/Linux", "Runs smoothly on CPU via ONNX INT8"),
        ("Training (Offline)", "Colab T4 GPU or 16 GB RAM CPU", "5 GB for datasets & checkpoints", "One-time training; < 180 MB artifacts"),
    ]
    for r_i, r_data in enumerate(rows_hw, start=1):
        bg = PANEL if r_i == 1 else PANEL_ALT
        for c_i, val in enumerate(r_data):
            style_cell(tbl.cell(r_i, c_i), val, font_size=10.8, bold=(c_i == 0), color=WHITE if c_i == 0 else ICE, bg_color=bg)
    tag_shapes(slide, n1, "anim|2|fade")


def slide_12_modules_api(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Implementation", "Core Modules & FastAPI JSON Contract", 12, accent=CYAN)

    modules = [
        ("M1. URL & TLS Extractor", "Canonicalizes URL, resolves shorteners, computes entropy, punycode & domain age.", CYAN),
        ("M2. Hybrid Inference Engine", "Executes XGBoost + DistilBERT ONNX concurrently and applies weighted fusion.", INDIGO),
        ("M3. Explainability & QR Guard", "Generates Top-3 SHAP reason codes and decodes QR payloads before navigation.", GOLD),
        ("M4. Audit & Allowlist Manager", "Logs SHA-256 telemetry to SQLite and powers the React analytics dashboard.", EMERALD),
    ]
    n0 = len(slide.shapes)
    y = 1.38
    for title, desc, col in modules:
        add_glass_card(slide, 0.65, y, 6.25, 1.24, title, accent=col, title_size=13, left_bar=True)
        add_textbox(slide, 0.88, y + 0.54, 5.88, 0.60, desc, font_size=11.4, color=ICE, margin=0, font_name=BODY_FONT)
        y += 1.38
    tag_shapes(slide, n0, "anim|1|rise")

    # Mac-style Terminal IDE Window on Right
    n1 = len(slide.shapes)
    add_rect(slide, 7.15, 1.38, 5.53, 5.38, fill_color=RGBColor(8, 12, 22), border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
    add_rect(slide, 7.15, 1.38, 5.53, 0.46, fill_color=PANEL_ALT)
    # Window dots
    add_circle(slide, 7.35, 1.54, 0.14, fill_color=ROSE)
    add_circle(slide, 7.56, 1.54, 0.14, fill_color=GOLD)
    add_circle(slide, 7.77, 1.54, 0.14, fill_color=EMERALD)
    add_textbox(slide, 8.05, 1.43, 4.45, 0.36, "POST /api/v1/analyze  —  JSON CONTRACT", font_size=10, bold=True, color=CYAN, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT)

    json_sample = (
        "// Request Payload\n"
        "{\n"
        '  "url": "https://sbi-kyc-verify.top/login",\n'
        '  "page_text": "Urgent: Update KYC within 2 hours",\n'
        '  "source": "chrome_extension"\n'
        "}\n\n"
        "// Response (HTTP 200 • 76 ms)\n"
        "{\n"
        '  "risk_score": 88,\n'
        '  "verdict": "PHISHING",\n'
        '  "confidence": 0.94,\n'
        '  "reasons": [\n'
        '    "Brand keyword in non-official .top TLD",\n'
        '    "Domain age < 14 days (WHOIS)",\n'
        '    "High-urgency credential lure detected"\n'
        "  ]\n"
        "}"
    )
    add_textbox(slide, 7.35, 1.98, 5.15, 4.65, json_sample, font_size=10.2, color=RGBColor(186, 230, 253), margin=0, font_name=CODE_FONT)
    tag_shapes(slide, n1, "anim|2|flyleft")


def slide_13_how_to_build(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "How To Do It", "Step-by-Step Implementation Workflow", 13, accent=CYAN)

    steps = [
        ("STEP 01", "Feature Extractor (features.py)", CYAN, CYAN_BG, [
            "Parse URL with urllib.parse & IP check.",
            "Compute Shannon entropy, punycode (xn--) & 24 signals.",
            "Emit human-readable risk reason strings + guardrail penalty.",
        ]),
        ("STEP 02", "Model Training (train_and_eval.py)", INDIGO, INDIGO_BG, [
            "Build stratified 80/20 Train/Test split (1,800 samples).",
            "Train XGBoost (24 URL features) + TF-IDF LogisticRegression.",
            "Export .joblib model artifacts & eval_metrics.json report.",
        ]),
        ("STEP 03", "FastAPI + SQLite (app.py, engine.py)", GOLD, GOLD_BG, [
            "Serve /api/v1/analyze with SHA-256 OrderedDict LRU cache.",
            "Fuse 0.60·P_URL + 0.30·P_Text + 0.10·S_Heur into 0–100 score.",
            "Log anonymized SHA-256 hashes & allowlists to SQLite DB.",
        ]),
        ("STEP 04", "Chrome MV3 & Android (extension/, android_app/)", EMERALD, EMERALD_BG, [
            "content.js flags HTTP / external password forms in Chrome.",
            "Installable Android PWA adds Share Target & QR Scanner.",
            "Native Kotlin app (android_app/) + offline guard fallback.",
        ]),
    ]
    coords = [(0.65, 1.38), (6.78, 1.38), (0.65, 4.16), (6.78, 4.16)]
    for idx, ((badge, title, col, bg, bullets), (x, y)) in enumerate(zip(steps, coords)):
        n = len(slide.shapes)
        add_rect(slide, x, y, 5.90, 2.58, fill_color=PANEL, border_color=col, border_pt=1.2, rounded=True, radius=0.05)
        add_pill(slide, x + 0.22, y + 0.20, 1.15, 0.30, badge, fill_color=bg, border_color=col, text_color=col, font_size=9.2)
        add_textbox(slide, x + 1.50, y + 0.18, 4.20, 0.36, title, font_size=13.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_rect(slide, x + 0.22, y + 0.62, 5.46, 0.015, fill_color=GRID_BORDER)
        add_bullets(slide, x + 0.20, y + 0.76, 5.48, 1.68, bullets, font_size=11.6, space_after=8)
        tag_shapes(slide, n, f"anim|{(idx // 2) + 1}|rise")


def slide_14_how_to_run(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Hands-On Setup", "How to Run, Test & Demo PhishGuard AI Locally", 14, accent=EMERALD)

    # Left Terminal: Backend Setup, Train & Run
    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.38, 6.20, 5.38, fill_color=RGBColor(8, 12, 22), border_color=CYAN, border_pt=1.2, rounded=True, radius=0.04)
    add_rect(slide, 0.65, 1.38, 6.20, 0.46, fill_color=PANEL_ALT)
    add_circle(slide, 0.85, 1.54, 0.14, fill_color=ROSE)
    add_circle(slide, 1.06, 1.54, 0.14, fill_color=GOLD)
    add_circle(slide, 1.27, 1.54, 0.14, fill_color=EMERALD)
    add_textbox(slide, 1.55, 1.43, 5.10, 0.36, "POWERSHELL  —  TRAIN, RUN & TEST", font_size=10, bold=True, color=CYAN, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT)

    cmds = (
        "# 1. Train XGBoost + NLP & run benchmarks\n"
        "cd phishguard_app\\backend\n"
        "..\\.venv\\Scripts\\python.exe train_and_eval.py\n\n"
        "# 2. Launch Desktop + Android PWA on LAN\n"
        "..\\run_lan.ps1   # 127.0.0.1:8000 + Wi-Fi IP\n\n"
        "# 3. Run automated Pytest QA suite (8/8 PASS)\n"
        "cd ..; .\\.venv\\Scripts\\pytest.exe -v"
    )
    add_textbox(slide, 0.88, 2.00, 5.75, 4.55, cmds, font_size=10.6, color=RGBColor(186, 230, 253), margin=0, font_name=CODE_FONT)
    tag_shapes(slide, n0, "anim|1|rise")

    # Right Stack: Chrome Extension + Android PWA + Drive Archive
    n1 = len(slide.shapes)
    add_glass_card(slide, 7.10, 1.38, 5.58, 2.65, "Desktop Chrome & Android Mobile Use", accent=INDIGO, title_size=13.5, left_bar=True)
    add_bullets(slide, 7.34, 1.94, 5.15, 1.95, [
        ("Chrome MV3", "chrome://extensions -> Developer Mode -> Load phishguard_app/extension/."),
        ("Android PWA", "Open Wi-Fi URL in Android Chrome -> Menu -> Install App."),
        ("Share & QR", "Share links from WhatsApp/SMS or tap Scan QR Image."),
        ("Native Kotlin", "android_app/ supports ACTION_SEND + LocalPhishGuard.kt."),
    ], font_size=11.0, space_after=5)
    tag_shapes(slide, n1, "anim|2|flyleft")

    n2 = len(slide.shapes)
    add_glass_card(slide, 7.10, 4.22, 5.58, 2.54, "Live Demo & Project Repository", accent=EMERALD, bg=EMERALD_BG, title_size=13.5, left_bar=True)
    add_bullets(slide, 7.34, 4.78, 5.15, 1.85, [
        ("Safe / Attack", "seacomskillsuniversity.org (4 SAFE) vs xn--pypal-4ve.com (85+)."),
        ("Git Repo", "Local main branch (ddade50) + PhishGuard_AI_Repo.zip."),
        ("Drive Folder", "drive.google.com/drive/folders/1Alim4TqCMI7mUH0L4XR0fcDuBHJNSDcx"),
    ], font_size=10.8, space_after=7)
    tag_shapes(slide, n2, "anim|3|flyleft")


def slide_15_ui_mockup(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "User Experience", "Extension Popup, Interstitial Guard & Analytics UI", 15, accent=INDIGO)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 4.65, fill_color=RGBColor(11, 18, 33), border_color=INDIGO, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, UI_IMG, 0.65, 1.32, 12.03, 4.65, pad=0.10)
    tag_shapes(slide, n0, "anim|1|zoom")

    n1 = len(slide.shapes)
    add_rect(slide, 0.65, 6.10, 12.03, 0.66, fill_color=INDIGO_BG, border_color=INDIGO, border_pt=1.1, rounded=True, radius=0.08)
    add_textbox(
        slide, 0.85, 6.16, 11.63, 0.54,
        "Usability Highlight: Every alert shows plain-English reason tags plus a 1-click 'Report Safe / Allowlist' action to build user trust.",
        font_size=11.8, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|fade")


def slide_16_evaluation(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Evaluation", "Measured Prototype Benchmarks & CPU Latency", 16, accent=EMERALD)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 4.30, fill_color=RGBColor(11, 18, 33), border_color=EMERALD, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, EVAL_IMG, 0.65, 1.32, 12.03, 4.30, pad=0.10)
    tag_shapes(slide, n0, "anim|1|zoom")

    kpis = [
        ("100.0%", "Hybrid Accuracy", "360-sample held-out test split", CYAN, CYAN_BG),
        ("100.0%", "Phishing Recall", "Catches stealth .com & QR lures", EMERALD, EMERALD_BG),
        ("1.79 ms", "p50 CPU Latency", "2.70 ms p95 on Python 3.14 CPU", INDIGO, INDIGO_BG),
        ("8 / 8", "Pytest Suite", "Unit, API & Android PWA tests (3.2s)", GOLD, GOLD_BG),
    ]
    xs = [0.65, 3.70, 6.75, 9.80]
    n1 = len(slide.shapes)
    for x, (big, lbl, desc, col, bg) in zip(xs, kpis):
        add_rect(slide, x, 5.74, 2.88, 1.10, fill_color=bg, border_color=col, border_pt=1.2, rounded=True, radius=0.06)
        add_textbox(slide, x + 0.16, 5.80, 2.56, 0.44, big, font_size=22, bold=True, color=col, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.16, 6.24, 2.56, 0.24, lbl, font_size=10.5, bold=True, color=WHITE, margin=0, font_name=DISPLAY_FONT)
        add_textbox(slide, x + 0.16, 6.48, 2.56, 0.28, desc, font_size=9.8, color=ICE, margin=0, font_name=BODY_FONT)
    tag_shapes(slide, n1, "anim|2|rise")


def slide_17_testing(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Verification & QA", "Automated Pytest Suite & Edge-Case Matrix", 17, accent=EMERALD)

    n0 = len(slide.shapes)
    rows, cols = 6, 5
    tbl_shape = slide.shapes.add_table(rows, cols, Inches(0.65), Inches(1.38), Inches(12.03), Inches(4.18))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(1.45)
    tbl.columns[1].width = Inches(2.45)
    tbl.columns[2].width = Inches(3.45)
    tbl.columns[3].width = Inches(3.38)
    tbl.columns[4].width = Inches(1.30)

    headers = ["Test ID", "Category", "Test Scenario / Input", "Verified System Behavior", "Status"]
    for c, h in enumerate(headers):
        style_cell(tbl.cell(0, c), h, font_size=11.5, bold=True, color=BG_DARK, bg_color=EMERALD if c == 4 else CYAN, font_name=DISPLAY_FONT, align=PP_ALIGN.CENTER if c in (0, 4) else PP_ALIGN.LEFT)

    tests = [
        ("TC-01", "Benign Portal", "https://seacomskillsuniversity.org / github.com", "Score <= 30 (SAFE); cached via SHA-256.", "PASS"),
        ("TC-02", "Homoglyph Attack", "https://xn--pypal-4ve.com/signin", "Punycode + lookalike flag; Score >= 85 (PHISHING).", "PASS"),
        ("TC-03", "Placement Lure", "Fake internship form + 'Pay Rs. 500 fee today'", "NLP urgency flag + external form warning.", "PASS"),
        ("TC-04", "IP & Shortener", "http://192.168.45.12:8080/sbi/kyc.php", "IP host + HTTP password form flagged (>= 85).", "PASS"),
        ("TC-05", "Load & Latency", "50 POST /api/v1/analyze calls via TestClient", "p95 < 150 ms; zero dropped requests.", "PASS"),
    ]
    for r_i, row in enumerate(tests, start=1):
        bg = PANEL if r_i % 2 == 1 else PANEL_ALT
        for c_i, val in enumerate(row):
            col_txt = EMERALD if c_i == 4 else (CYAN if c_i == 0 else ICE)
            style_cell(tbl.cell(r_i, c_i), val, font_size=11, bold=(c_i in (0, 4)), color=col_txt, bg_color=bg, align=PP_ALIGN.CENTER if c_i in (0, 4) else PP_ALIGN.LEFT)
    tag_shapes(slide, n0, "anim|1|fade")

    n1 = len(slide.shapes)
    add_glass_card(slide, 0.65, 5.74, 12.03, 1.02, "Verified QA Execution (test_phishguard.py — 8/8 Passed in 3.17 s)", accent=EMERALD, bg=EMERALD_BG, title_size=12.8, left_bar=True)
    add_textbox(
        slide, 0.88, 6.20, 11.55, 0.48,
        "Pytest validates the 24-feature extractor, FastAPI endpoints, SQLite allowlist, 50-call latency, and Android PWA manifest/Share Target.",
        font_size=11.6, color=WHITE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|rise")


def slide_18_timeline(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Execution Plan", "16-Week Project Timeline & Feasibility", 18, accent=GOLD)

    n0 = len(slide.shapes)
    add_rect(slide, 0.65, 1.32, 12.03, 3.92, fill_color=RGBColor(11, 18, 33), border_color=GOLD, border_pt=1.2, rounded=True, radius=0.04)
    add_picture_fit(slide, GANTT_IMG, 0.65, 1.32, 12.03, 3.92, pad=0.10)
    tag_shapes(slide, n0, "anim|1|wipe")

    feas = [
        ("Technical Feasibility", "Python, XGBoost, FastAPI & Chrome MV3 run on any standard laptop with zero GPU required.", CYAN),
        ("Economic Feasibility", "100% open-source stack & libraries — Rs. 0 recurring cloud LLM or commercial API fees.", EMERALD),
        ("Operational Feasibility", "1-click popup alerts & plain-English reason tags make adoption effortless for everyday users.", GOLD),
    ]
    xs = [0.65, 4.75, 8.85]
    n1 = len(slide.shapes)
    for x, (t, d, col) in zip(xs, feas):
        add_glass_card(slide, x, 5.38, 3.83, 1.44, t, accent=col, title_size=13, left_bar=True)
        add_textbox(slide, x + 0.22, 5.88, 3.44, 0.84, d, font_size=11.0, color=ICE, margin=0, font_name=BODY_FONT)
    tag_shapes(slide, n1, "anim|2|rise")


def slide_19_conclusion(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(slide, "Wrap-Up & References", "Limitations, Future Scope & Conclusion", 19, accent=CYAN)

    n0 = len(slide.shapes)
    add_glass_card(slide, 0.65, 1.36, 5.85, 2.55, "Current Limitations", accent=ROSE, title_size=14, left_bar=True)
    add_bullets(slide, 0.88, 1.92, 5.45, 1.88, [
        ("Cloaked / CAPTCHA Pages", "Pages hiding payloads behind bot-checks need headless rendering."),
        ("Image-Only Phishing", "Scam flyers without DOM text require OCR pre-processing."),
        ("Offline WHOIS Lookup", "External WHOIS checks degrade if rate-limited or offline."),
    ], font_size=11.4, space_after=6)
    tag_shapes(slide, n0, "anim|1|rise")

    n1 = len(slide.shapes)
    add_glass_card(slide, 6.83, 1.36, 5.85, 2.55, "Future Enhancements", accent=CYAN, title_size=14, left_bar=True)
    add_bullets(slide, 7.06, 1.92, 5.45, 1.88, [
        ("DistilBERT INT8 + WebGPU", "Upgrade TF-IDF branch to quantized transformer running client-side."),
        ("WhatsApp & Telegram Bot", "Forward suspicious links/QR images directly in chat for checks."),
        ("OCR + Brand Logo Matching", "Detect spoofed bank/university logos on login screenshots."),
    ], font_size=11.4, space_after=6)
    tag_shapes(slide, n1, "anim|2|rise")

    n2 = len(slide.shapes)
    add_glass_card(slide, 0.65, 4.10, 7.55, 2.66, "Conclusion & Key Takeaways", accent=EMERALD, bg=EMERALD_BG, title_size=14, left_bar=True)
    add_bullets(slide, 0.88, 4.66, 7.15, 1.96, [
        ("Practical Cyber Defense", "Addresses real campus & consumer threats (UPI, KYC, placement & QR scams)."),
        ("Fast CPU Execution", "Working XGBoost + TF-IDF prototype runs in 1.79 ms p50 with 8/8 tests passing."),
        ("Cross-Platform & Ready", "Includes FastAPI dashboard, Chrome MV3, Android PWA + Kotlin app & Drive archive."),
    ], font_size=11.5, space_after=6)

    add_glass_card(slide, 8.45, 4.10, 4.23, 2.66, "Key References", accent=INDIGO, title_size=13.5, left_bar=True)
    add_bullets(slide, 8.66, 4.64, 3.88, 1.98, [
        "Prasad & Chandra (2024), PhiUSIIL Dataset (UCI).",
        "Sanh et al. (2019), DistilBERT.",
        "Chen & Guestrin (2016), XGBoost.",
        "Lundberg & Lee (2017), SHAP Explanations.",
        "PhishTank & OpenPhish Threat Feeds.",
    ], font_size=10.4, space_after=4)
    tag_shapes(slide, n2, "anim|3|fade")


def slide_20_thank_you(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, BG_DARK)
    add_bg_image(slide, BG_HERO, tag="static_bg_20")

    add_rect(slide, 0, 0, 13.333, 0.09, fill_color=GOLD)
    add_rect(slide, 0, 7.41, 13.333, 0.09, fill_color=CYAN)

    n0 = len(slide.shapes)
    if os.path.exists(SSU_LOGO):
        slide.shapes.add_picture(SSU_LOGO, Inches(6.04), Inches(0.80), width=Inches(1.25), height=Inches(1.25))
    tag_shapes(slide, n0, "anim|1|zoom")

    n1 = len(slide.shapes)
    add_textbox(
        slide, 1.20, 2.22, 10.93, 1.15,
        "Thank You!",
        font_size=56, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=DISPLAY_FONT,
    )
    tag_shapes(slide, n1, "anim|2|zoom")

    n2 = len(slide.shapes)
    add_rect(slide, 5.26, 3.44, 2.80, 0.08, fill_color=GOLD, rounded=True, radius=0.5)
    tag_shapes(slide, n2, "anim|3|wipe")

    n3 = len(slide.shapes)
    add_textbox(
        slide, 1.40, 3.74, 10.53, 0.52,
        "We Appreciate Your Time, Guidance & Attention",
        font_size=19, color=ICE, align=PP_ALIGN.CENTER, margin=0, font_name=BODY_FONT,
    )
    add_pill(slide, 4.72, 4.46, 3.90, 0.48, "QUESTIONS & DISCUSSION WELCOME", fill_color=CYAN_BG, border_color=CYAN, text_color=CYAN, font_size=11)
    tag_shapes(slide, n3, "anim|4|rise")

    n4 = len(slide.shapes)
    add_rect(slide, 1.15, 5.42, 11.03, 1.15, fill_color=PANEL, border_color=GOLD, border_pt=1.2, rounded=True, radius=0.06)
    add_textbox(
        slide, 1.35, 5.54, 10.63, 0.90,
        "DEVAJYOTI GHOSH (1110300423006)  •  ARSIL AZIM SHAIKH (1110300423004)  •  SUMON GHOSH (1110300423021)\n"
        "Seacom Skills University  |  Department of Computer Science & Engineering  •  B.Tech 7th Semester",
        font_size=11.2, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE, margin=0, font_name=BODY_FONT,
    )
    tag_shapes(slide, n4, "anim|5|fade")


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide_01_title(prs)
    slide_02_agenda(prs)
    slide_03_problem(prs)
    slide_04_literature(prs)
    slide_05_objectives(prs)
    slide_06_proposed_overview(prs)
    slide_07_architecture(prs)
    slide_08_dataset_features(prs)
    slide_09_model_pipeline(prs)
    slide_10_sequence(prs)
    slide_11_tech_stack(prs)
    slide_12_modules_api(prs)
    slide_13_how_to_build(prs)
    slide_14_how_to_run(prs)
    slide_15_ui_mockup(prs)
    slide_16_evaluation(prs)
    slide_17_testing(prs)
    slide_18_timeline(prs)
    slide_19_conclusion(prs)
    slide_20_thank_you(prs)

    prs.save(OUT_PPT)
    print(f"Saved {len(prs.slides)}-slide Dark Cyber-Glass presentation to: {OUT_PPT}")


if __name__ == "__main__":
    main()
