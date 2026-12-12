"""Build the time-series slides (HCMUT style) as a PowerPoint deck.

Each content slide has a short title, one exhibit (figure or table) with the key point marked on it, the finding
in the bullets next to it (body text at least 20 pt), a source line for borrowed material; a References slide ends
the deck.

Figures come from latex/figures/timeseries/slides/ (scripts/export_slide_figures_timeseries.py), numbers from the last
notebook run,
so the deck matches the report. Output: latex/slides/timeseries-slides-hcmut.pptx

Run from CO5177:  python scripts/build_slides_timeseries.py  [output.pptx]
"""
import io
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "latex" / "figures" / "timeseries" / "slides"     # scripts/export_slide_figures_timeseries.py
LOGO = ROOT / "latex" / "figures" / "hcmut-logo.png"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "latex" / "slides" / "timeseries-slides-hcmut.pptx"

# HCMUT colours (from the logo)
NAVY = RGBColor(0x03, 0x2B, 0x91)
BLUE = RGBColor(0x14, 0x88, 0xDB)
LIGHT = RGBColor(0xE8, 0xF3, 0xFC)
INK = RGBColor(0x1F, 0x1F, 0x1F)
GREY = RGBColor(0x6B, 0x6B, 0x6B)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ROW_ALT = RGBColor(0xF3, 0xF6, 0xFB)
NOTE_BG = RGBColor(0xFF, 0xF2, 0xCC)       # call-out boxes on figures
NOTE_INK = RGBColor(0x7A, 0x52, 0x00)
MARK = RGBColor(0x00, 0xB0, 0x50)          # frame around the key area of a figure
FONT = "Arial"
MATH_FONT = "Cambria"     # serif, close to LaTeX; has Vietnamese glyphs
plt.rcParams["mathtext.fontset"] = "cm"   # Computer Modern, the LaTeX font

W, H = 13.333, 7.5
TOP = 1.6                         # body starts here (inches)
BODY = 20                         # body text size (pt)
LEFT_W, FIG_H = 8.3, 4.95          # figure column (full body height); interpretation goes on the right
RIGHT_X, RIGHT_W = 9.05, 3.8
FOOTER = "Trường Đại học Bách Khoa – ĐHQG-HCM  |  CO5177 – Nền tảng lập trình cho phân tích và trực quan dữ liệu"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb, s.line.width = line, Pt(4)
    s.shadow.inherit = False
    return s


def run(p, txt, size, color, bold=False, italic=False, font=FONT, baseline=None):
    r = p.add_run()
    r.text = txt
    r.font.name, r.font.size, r.font.color.rgb = font, Pt(size), color
    r.font.bold, r.font.italic = bold, italic
    if baseline:
        r.font._rPr.set("baseline", baseline)   # subscript / superscript


def math_runs(p, expr, size, color, bold=False):
    """Inline math like LaTeX: x_{t-1}, η^2; single letters italic, words upright, '-' as a real minus sign."""
    expr = expr.replace("-", "−")
    for m in re.finditer(r"([_^])\{([^}]*)\}|([_^])(.)|([^_^]+)", expr):
        if m.group(5):
            piece, base = m.group(5), None
        else:
            piece = m.group(2) if m.group(1) else m.group(4)
            base = "-25000" if (m.group(1) or m.group(3)) == "_" else "30000"
        for tok in re.findall(r"[^\W\d_]+|[^\w]+|\d+", piece):
            italic = tok.isalpha() and len(tok) == 1
            run(p, tok, size, color, bold, italic, MATH_FONT, base)


def add_runs(p, line, size, color, bold=False):
    """Runs of one paragraph: **bold** parts in bold, $...$ parts as inline math."""
    line = re.sub(r"(?<=\d) (?=\d{3}\b)", " ", line)   # keep "2 000" on one line
    for j, part in enumerate(re.split(r"\*\*", line)):
        for k, piece in enumerate(part.split("$")):
            if not piece:
                continue
            if k % 2:
                math_runs(p, piece, size, color, bold or j % 2 == 1)
            else:
                run(p, piece, size, color, bold or j % 2 == 1)


def write(tf, text, size, color=INK, bold=False, align=PP_ALIGN.LEFT, space=0):
    """Write `text` into a text frame; '\n' starts a new paragraph (see add_runs for the markup)."""
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        add_runs(p, line, size, color, bold)


def text(slide, x, y, w, h, s, size=BODY, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, space=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    write(tf, s, size, color, bold, align, space)
    return box


def bullets(slide, x, y, w, h, items, size=BODY):
    """Bullet list; each item may use **bold** and $math$.
    An item starting with "→" is a consequence line under the previous bullet (no marker of its own)."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(14)
        if item.startswith("→"):
            tf.paragraphs[i - 1].space_after = Pt(4)
            p.level = 0
            p._p.get_or_add_pPr().set("marL", str(Inches(0.35)))
            add_runs(p, item, size, BLUE)
        else:
            arrow_bullet(p)
            add_runs(p, item, size, INK)
    return box


def arrow_bullet(p, indent=0.35):
    """Paragraph bullet ➢ (Wingdings "Ø") in navy, with a hanging indent so wrapped lines align with the text."""
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(Inches(indent)))
    pPr.set("indent", str(-Inches(indent)))
    color = pPr.makeelement(qn("a:buClr"), {})
    color.append(color.makeelement(qn("a:srgbClr"), {"val": str(NAVY)}))
    pPr.append(color)
    pPr.append(pPr.makeelement(qn("a:buFont"), {"typeface": "Wingdings"}))
    pPr.append(pPr.makeelement(qn("a:buChar"), {"char": "Ø"}))


def formula(slide, tex, x, y, w, h, size=28, color="#032B91"):
    """Display formula rendered with matplotlib mathtext (Computer Modern), fitted in the box."""
    fig = plt.figure()
    fig.text(0, 0, f"${tex}$", fontsize=size, color=color)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    buf.seek(0)
    iw, ih = Image.open(buf).size
    scale = min(w / iw, h / ih)
    buf.seek(0)
    slide.shapes.add_picture(buf, Inches(x + (w - iw * scale) / 2), Inches(y + (h - ih * scale) / 2),
                             Inches(iw * scale), Inches(ih * scale))


def image(slide, name, x, y, w, h):
    """Picture fitted inside the box (x, y, w, h), aspect ratio kept, at the top of the box.
    Returns where it landed, so call-outs can be placed in figure coordinates."""
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px = x + (w - pw) / 2
    slide.shapes.add_picture(str(path), Inches(px), Inches(y), Inches(pw), Inches(ph))
    return px, y, pw, ph


def note(slide, fig, fx, fy, s, w=2.2, h=0.42):
    """Call-out box on a figure; (fx, fy) = its top-left corner as a fraction of the figure."""
    px, py, pw, ph = fig
    box = rect(slide, px + fx * pw, py + fy * ph, w, h, NOTE_BG, MSO_SHAPE.ROUNDED_RECTANGLE)
    box.line.color.rgb, box.line.width = RGBColor(0xE6, 0xC8, 0x00), Pt(1)
    text(slide, px + fx * pw, py + fy * ph, w, h, s, size=16, color=NOTE_INK, bold=True,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def frame(slide, fig, fx0, fy0, fx1, fy1):
    """Outline a region of a figure (fractions of the figure) to mark the key area."""
    px, py, pw, ph = fig
    rect(slide, px + fx0 * pw, py + fy0 * ph, (fx1 - fx0) * pw, (fy1 - fy0) * ph, None, line=MARK)


def table(slide, x, y, w, rows, widths, size=16, bold_rows=(), row_h=0.48, mark_rows=()):
    """Table with a navy header row; `bold_rows` / `mark_rows` are 1-based body rows set in bold / highlighted."""
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(widths):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, value in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            if i == 0:
                cell.fill.fore_color.rgb = NAVY
            elif i in mark_rows:
                cell.fill.fore_color.rgb = NOTE_BG
            else:
                cell.fill.fore_color.rgb = ROW_ALT if i % 2 == 0 else WHITE
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.text = ""
            write(tf, str(value), size, WHITE if i == 0 else INK, bold=(i == 0 or i in bold_rows),
                  align=PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    return tbl


def source(slide, s):
    """Source line at the bottom of the body, small and muted."""
    text(slide, 0.5, 6.62, 12.3, 0.35, s, size=12, color=GREY)


def new_slide(section, title, number):
    """Content slide: section label and action title on top, HCMUT logo top right, navy footer with the page number."""
    s = prs.slides.add_slide(BLANK)
    s.shapes.add_picture(str(LOGO), Inches(12.2), Inches(0.25), height=Inches(0.7))
    text(s, 0.5, 0.2, 11.0, 0.35, section.upper(), size=12, color=BLUE, bold=True)
    text(s, 0.5, 0.5, 11.5, 0.95, title, size=26, color=NAVY, bold=True)
    rect(s, 0, H - 0.4, W, 0.4, NAVY)
    text(s, 0.5, H - 0.4, 11.0, 0.4, FOOTER, size=11, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    text(s, W - 1.25, H - 0.4, 0.75, 0.4, str(number), size=12, color=WHITE, bold=True,
         align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    return s


DATA_SOURCE = "Nguồn dữ liệu: Hogue (2019), Metro Interstate Traffic Volume, UCI Machine Learning Repository, CC BY 4.0."

# ---------------------------------------------------------------- 1. title
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, 1.0, NAVY)
text(s, 0.6, 0, 12.1, 1.0, "TRƯỜNG ĐẠI HỌC BÁCH KHOA – ĐHQG-HCM\nKHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH",
     size=16, color=WHITE, bold=True, anchor=MSO_ANCHOR.MIDDLE)
s.shapes.add_picture(str(LOGO), Inches(0.9), Inches(2.0), height=Inches(2.3))
rect(s, 3.75, 2.0, 0.07, 2.3, BLUE)
text(s, 4.1, 1.7, 8.8, 1.4, "Dự báo lưu lượng xe theo giờ trên cao tốc I-94", size=32, color=NAVY, bold=True)
text(s, 4.1, 3.15, 8.8, 0.5, "Phân tích và dự báo chuỗi thời gian", size=20, color=INK)
text(s, 4.1, 3.75, 8.8, 0.8, "Môn học: Nền tảng lập trình cho phân tích và trực quan dữ liệu (CO5177)\nHọc kỳ 261, năm học 2026–2027",
     size=15, color=GREY)
text(s, 4.1, 4.55, 4.4, 1.6,
     "**Nhóm DataInsight**\nTô Anh Phát – 2580894\nTrần Lê Hoàng Long – 2570443\nTrương Thanh Minh – 2580893",
     size=15, color=INK)
text(s, 8.6, 4.55, 4.3, 1.6,
     "**Người trình bày**\nTrương Thanh Minh\n**Giảng viên**\nLê Thành Sách",
     size=15, color=INK)
rect(s, 0, H - 0.4, W, 0.4, BLUE)
text(s, 0.6, H - 0.4, 12.1, 0.4, "TP. Hồ Chí Minh, tháng 11 năm 2026", size=12, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 2. research question
s = new_slide("", "Bài toán", 2)
rect(s, 0.5, TOP + 0.3, 12.33, 1.0, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.8, TOP + 0.3, 11.7, 1.0,
     "Dự báo số xe $y_t$ qua trạm ATR 301 (I-94) trong **giờ tới**, chỉ từ thông tin có ở cuối giờ $t-1$.",
     size=BODY, color=NAVY, anchor=MSO_ANCHOR.MIDDLE, space=6)
for i, (label, sub) in enumerate([("Số xe đã qua", "các giờ trước $t$"),
                                  ("Lịch", "giờ, thứ, tháng, ngày lễ"),
                                  ("Thời tiết", "nhiệt độ, mưa, tuyết, mây")]):
    x = 0.5 + i * 3.05
    rect(s, x, TOP + 2.15, 2.8, 1.3, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
    text(s, x, TOP + 2.15, 2.8, 1.3, f"**{label}**\n{sub}", size=17, color=NAVY,
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=4)
rect(s, 9.75, TOP + 2.55, 0.65, 0.5, BLUE, MSO_SHAPE.RIGHT_ARROW)
rect(s, 10.6, TOP + 2.15, 2.23, 1.3, NAVY, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 10.6, TOP + 2.15, 2.23, 1.3, "Mô hình\n→ $ŷ_t$", size=20, color=WHITE, bold=True,
     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.5, TOP + 3.75, 12.3, 0.9, "Dữ liệu: 48 204 dòng theo giờ, 10/2012 – 09/2018. Dạng bài: hồi quy, dự báo **một bước**.",
     size=BODY, color=INK)
source(s, DATA_SOURCE)

# ---------------------------------------------------------------- 3. data quality
s = new_slide("Dữ liệu", "Độ đầy đủ của dữ liệu", 3)
fig = image(s, "ts_coverage_heatmap.png", 0.5, TOP, LEFT_W, FIG_H)
frame(s, fig, 0.075, 0.555, 0.84, 0.925)
note(s, fig, 0.42, 0.465, "giữ lại", w=1.3)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "Mỗi ô: % giờ có dữ liệu của một tháng.",
    "2014 – 2015: gần một năm gần như trống.",
    "Từ 2016: gần như đủ mọi giờ.",
    "→ Chỉ giữ **01/2016 – 09/2018** (24 096 giờ).",
])
source(s, DATA_SOURCE)

# ---------------------------------------------------------------- 4. split
s = new_slide("Dữ liệu", "Chia train / validation / test", 4)
fig = image(s, "ts_split.png", 0.5, TOP, LEFT_W, FIG_H)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "Train: 01/2016 – 11/2017.",
    "Validation: 12/2017 – 04/2018.",
    "Test: 05 – 09/2018.",
    "Chia theo thời gian, không xáo trộn.",
    "EDA chỉ nhìn train.",
])

# ---------------------------------------------------------------- 5. label distribution
s = new_slide("Khám phá dữ liệu", "Phân phối số xe", 5)
fig = image(s, "ts_target_hist.png", 0.5, TOP, LEFT_W, FIG_H)
note(s, fig, 0.27, 0.10, "giờ đêm ≈ 300", w=1.75)
note(s, fig, 0.71, 0.33, "giờ ngày ≈ 4 700", w=1.95)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "Hai đỉnh: **giờ đêm** và **giờ ngày**.",
    "**91%** giờ dưới 1 000 xe là giờ đêm.",
    "**93%** giờ từ 4 000 xe là giờ ngày.",
    "Gần đối xứng → không cần lấy log.",
])

# ---------------------------------------------------------------- 6. cycles
s = new_slide("Khám phá dữ liệu", "Chu kỳ ngày và chu kỳ tuần", 6)
fig = image(s, "ts_target_by_hour.png", 0.5, TOP, LEFT_W, FIG_H)
note(s, fig, 0.17, 0.12, "đỉnh 7h", w=1.1, h=0.4)
note(s, fig, 0.80, 0.12, "đỉnh 16h", w=1.15, h=0.4)
note(s, fig, 0.42, 0.47, "cuối tuần: 1 đỉnh trưa", w=2.55, h=0.4)
formula(s, r"\eta^2 = 1 - \frac{\sum_t \left(y_t - \bar{y}_{g(t)}\right)^2}{\sum_t \left(y_t - \bar{y}\right)^2}",
        RIGHT_X, TOP + 0.1, RIGHT_W, 1.2)
text(s, RIGHT_X, TOP + 1.4, RIGHT_W, 0.7, "$ȳ_{g(t)}$: trung bình các giờ cùng nhóm với $t$", size=16, color=GREY)
bullets(s, RIGHT_X, TOP + 2.2, RIGHT_W, 2.6, [
    "Giờ: $η^2$ = **78.7%**.",
    "Giờ × thứ: $η^2$ = **94.2%**.",
])

# ---------------------------------------------------------------- 7. dependence on the past
s = new_slide("Khám phá dữ liệu", "Phụ thuộc vào các giờ trước", 7)
fig = image(s, "ts_lag_scatter.png", 0.5, TOP, 12.33, 4.3)
for fx, r in [(0.245, "0.91"), (0.555, "0.86"), (0.855, "0.94")]:
    note(s, fig, fx, 0.66, f"$r$ = {r}", w=1.2, h=0.4)
frame(s, fig, 0.69, 0.09, 0.997, 0.985)
bullets(s, 1.2, TOP + 4.4, 11.6, 0.95, [
    "**Cùng giờ tuần trước** giống giờ hiện tại nhất ($r$ = 0.94).",
    "Kế đến: 1 giờ trước ($r$ = 0.91), cùng giờ hôm qua ($r$ = 0.86).",
])

# ---------------------------------------------------------------- 8. weather
s = new_slide("Khám phá dữ liệu", "Ảnh hưởng của thời tiết", 8)
table(s, 0.5, TOP + 0.2, LEFT_W, [
    ["Mô tả thời tiết", "Số xe so với giờ bình thường", "Số giờ"],
    ["snow (tuyết vừa)", "−21.0%", "46"],
    ["heavy intensity rain (mưa lớn)", "−9.3%", "106"],
    ["light snow (tuyết nhẹ)", "−5.0%", "434"],
    ["light rain (mưa nhẹ)", "−1.9%", "584"],
], [4.0, 2.6, 1.7], size=18, row_h=0.9, bold_rows=(1,), mark_rows=(1,))
bullets(s, RIGHT_X, TOP + 0.2, RIGHT_W, 4.6, [
    "Ví dụ: 8h thứ Hai có tuyết so với số xe **8h thứ Hai** thường gặp (trung vị).",
    "Chỉ xét 6h – 20h, ngày không lễ, tập train.",
    "Tuyết vừa: giảm **21%**; phần lớn loại khác lệch dưới 4%.",
    "**snow_1h** gần như luôn bằng 0 → dùng mô tả thời tiết.",
])

# ---------------------------------------------------------------- 9. holidays
s = new_slide("Khám phá dữ liệu", "Ảnh hưởng của ngày lễ", 9)
fig = image(s, "ts_holiday_each.png", 0.5, TOP, LEFT_W, FIG_H)
note(s, fig, 0.28, 0.57, "6 ngày lễ lớn", w=1.75, h=0.4)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "6 lễ lớn: giảm **33 – 48%**.",
    "Ngày lễ khác: giảm tối đa 14%.",
    "Trung bình mọi ngày lễ: giảm 23%, che mất khác biệt giữa hai nhóm.",
    "Hai cờ cho mô hình: **is_holiday**, **is_major_holiday**.",
])

# ---------------------------------------------------------------- 10. features
s = new_slide("Mô hình", "Đặc trưng", 10)
table(s, 0.5, TOP + 0.2, 12.33, [
    ["Nhóm", "Đặc trưng", "Phát hiện"],
    ["Quá khứ", "$y_{t-1}, y_{t-2}, y_{t-24}, y_{t-168}$", "bám sát giờ trước, ngày trước, tuần trước"],
    ["Rolling", "trung bình, độ lệch chuẩn 24 giờ qua", "hôm nay đông hay vắng hơn mọi ngày"],
    ["Lịch", "giờ, thứ, tháng (sin/cos), cuối tuần", "chu kỳ ngày và tuần"],
    ["Ngày lễ", "is_holiday, is_major_holiday", "hai nhóm ngày lễ"],
    ["Thời tiết", "7 biến của giờ $t-1$", "tuyết vừa, mưa lớn"],
], [2.0, 5.0, 5.33], size=19, row_h=0.78)

# ---------------------------------------------------------------- 11. metric
s = new_slide("Mô hình", "Metric đánh giá", 11)
rect(s, 0.5, TOP + 0.2, LEFT_W, 2.6, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
formula(s, r"\mathrm{MAE} = \frac{1}{n}\sum_t \left|\, y_t - \hat{y}_t \,\right|", 1.2, TOP + 0.55, LEFT_W - 1.4, 1.9)
text(s, 0.5, TOP + 3.1, LEFT_W, 1.5, "Sai trung bình bao nhiêu xe mỗi giờ: MAE = 130 nghĩa là mỗi giờ dự báo lệch khoảng 130 xe.",
     size=BODY, color=INK)
bullets(s, RIGHT_X, TOP + 0.2, RIGHT_W, 4.6, [
    "Cùng đơn vị với số xe, dễ hiểu.",
    "Mốc so sánh: lấy số xe **cùng giờ tuần trước** làm dự báo.",
])

# ---------------------------------------------------------------- 12. validation
s = new_slide("Kết quả", "So sánh mô hình trên validation", 12)
table(s, 0.5, TOP + 0.2, LEFT_W, [
    ["Mô hình", "MAE (xe/giờ)"],
    ["HistGradientBoosting", "185.7"],
    ["Random Forest", "185.7"],
    ["Ridge + one-hot giờ × thứ", "188.9"],
    ["Ridge + sin/cos", "329.1"],
    ["Mốc: cùng giờ tuần trước", "447.6"],
], [5.5, 2.8], size=18, row_h=0.6, bold_rows=(1,), mark_rows=(3, 4))
bullets(s, RIGHT_X, TOP + 0.2, RIGHT_W, 4.6, [
    "Top 3 chỉ chênh nhau dưới 4 xe/giờ.",
    "Cùng là Ridge: one-hot **188.9**, sin/cos **329.1**.",
    "→ One-hot giờ × thứ: sai số giảm 43%, ngang mô hình cây.",
    "Chọn **HistGradientBoosting**.",
])
source(s, "Pedregosa et al. (2011).")

# ---------------------------------------------------------------- 13. test
s = new_slide("Kết quả", "Kết quả trên tập test", 13)
fig = image(s, "ts_forecast_test.png", 0.5, TOP, LEFT_W, FIG_H)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "MAE **130.8** xe/giờ; mốc cùng giờ tuần trước: 257.2.",
    "Bắt đúng cao điểm; dự báo naive trễ một giờ.",
])

# ---------------------------------------------------------------- 14. importance
s = new_slide("Kết quả", "Mức độ quan trọng của đặc trưng", 14)
fig = image(s, "ts_importance.png", 0.5, TOP, LEFT_W, FIG_H)
frame(s, fig, 0.005, 0.08, 0.89, 0.24)
note(s, fig, 0.50, 0.42, "hai nhóm quan trọng nhất", w=3.0, h=0.4)
bullets(s, RIGHT_X, TOP + 0.1, RIGHT_W, FIG_H, [
    "Quan trọng nhất: **2 giờ gần nhất**, **giờ trong ngày**.",
    "Kế đến: cùng giờ tuần trước.",
    "Thời tiết và tháng gần như không đóng góp.",
])
source(s, "Permutation importance theo nhóm đặc trưng, scikit-learn (Pedregosa et al., 2011).")

# ---------------------------------------------------------------- 15. extension: forecasting further ahead
s = new_slide("Mở rộng", "Dự báo xa hơn một giờ", 15)
table(s, 0.5, TOP + 0.2, LEFT_W, [
    ["Dự báo trước", "MAE (xe/giờ)", "Giảm so với mốc tuần"],
    ["1 giờ", "130.8", "49%"],
    ["3 giờ", "159.6", "38%"],
    ["6 giờ", "165.2", "36%"],
    ["12 giờ", "168.9", "34%"],
    ["24 giờ", "173.8", "32%"],
], [2.4, 2.6, 3.3], size=18, row_h=0.6, bold_rows=(5,), mark_rows=(5,))
bullets(s, RIGHT_X, TOP + 0.2, RIGHT_W, 4.6, [
    "Cùng mô hình; dự báo trước $h$ giờ thì dùng $y_{t-h}, y_{t-h-1}$ thay cho 2 giờ gần nhất.",
    "Sai số tăng nhanh đến 3 giờ, sau đó gần như chững lại.",
    "Trước 24 giờ vẫn tốt hơn mốc **32%**.",
    "→ Dùng được để lập kế hoạch cho ngày hôm sau.",
])
text(s, 0.5, TOP + 4.0, LEFT_W, 0.5, "Mốc: cùng giờ tuần trước, MAE 257.2 ở mọi tầm (tập test).", size=15, color=GREY)

# ---------------------------------------------------------------- 15. conclusions (stays on screen during Q&A)
s = new_slide("", "Kết luận", 16)
text(s, 0.5, TOP + 0.1, 12.3, 3.2,
     "**1.**  Lịch giải thích 94% biến động; 1 – 2 giờ trước bổ sung phần còn lại.\n"
     "**2.**  HistGradientBoosting: MAE **130.8** xe/giờ, mốc tuần trước 257.2.\n"
     "**3.**  Mô tả tuần đúng cách quan trọng hơn chọn loại mô hình.",
     size=22, color=INK, space=18)
rect(s, 0.5, TOP + 3.25, 12.33, 0.85, LIGHT, MSO_SHAPE.ROUNDED_RECTANGLE)
text(s, 0.75, TOP + 3.25, 11.9, 0.85, "**Hạn chế:** một trạm, test chỉ có mùa hè, không có dữ liệu sự cố.",
     size=BODY, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
source(s, "Trương Thanh Minh  ·  Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa – ĐHQG-HCM")

# ---------------------------------------------------------------- 16. references
s = new_slide("", "Tài liệu tham khảo", 17)
text(s, 0.5, TOP - 0.05, 12.3, 4.9, "\n".join([
    "Hogue, J. (2019). Metro Interstate Traffic Volume [Dataset]. UCI Machine Learning Repository. CC BY 4.0.",
    "Pedregosa, F., et al. (2011). Scikit-learn: Machine learning in Python. "
    "Journal of Machine Learning Research, 12, 2825–2830.",
]), size=15, color=INK, space=12)

# ---------------------------------------------------------------- 17. thank you
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, NAVY)
rect(s, 0, H - 0.4, W, 0.4, BLUE)
rect(s, W / 2 - 0.95, 1.2, 1.9, 1.9, WHITE, MSO_SHAPE.OVAL)
s.shapes.add_picture(str(LOGO), Inches(W / 2 - 0.7), Inches(1.43), height=Inches(1.45))
text(s, 0.5, 3.4, W - 1.0, 1.0, "Cảm ơn thầy và các bạn đã lắng nghe!", size=36, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
text(s, 0.5, 4.45, W - 1.0, 0.6, "Hỏi & đáp", size=22, color=RGBColor(0xBF, 0xDB, 0xF5), align=PP_ALIGN.CENTER)
text(s, 0.5, H - 0.4, W - 1.0, 0.4, FOOTER, size=11, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

prs.save(OUT)
print("saved", OUT)
