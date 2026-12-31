"""
Generates Hugs and Giggles — 4 Classroom Door Plaques (3 x 3 ft / 36 x 36 in @ 300 DPI).
Finalized Creative Class Names (Locked 30 Dec 2026):
  1. Nanhe Nawab       (PLAYGROUP) — Royal Crown & Velvet Cushion
  2. Natkhat Ninjas    (NURSERY)   — Playful Little Ninja & Bamboo
  3. Jabardast Juniors (JR. KG)    — Mini Superhero Star Shield
  4. Super Seniors     (SR. KG)     — Proud Trophy & Graduation Cap

Exports per class:
  - Exact 36 x 36 in Print-Shop Vector PDF
  - True Native 10,800 x 10,800 px @ 300 DPI RGB JPG (rendered directly from Vector PDF via pypdfium2)
"""

import html
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image
import pypdfium2 as pdfium

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent
PREVIEW_DIR = BASE_DIR / "_verify_previews"

LOGO_PATH = PROJECT_ROOT / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
INTER_FONT_PATH = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

# Reuse exact approved bespoke SVG artwork from the 15x6in generator!
SRC_15X6 = BASE_DIR.parent / "Classroom_Door_Tags_15x6in"
sys.path.insert(0, str(SRC_15X6))
import generate_door_tags as prev_gen  # noqa: E402

import re

CANVAS = 1200           # Logical square design grid
TARGET_IN = 36.0        # 3 ft = 36 in
DPI = 300               # 36 * 300 = 10,800 px
TARGET_PX = int(TARGET_IN * DPI)
# Chrome PDF uses 96 CSS px per inch -> 36 in = 3456 px
PDF_SCALE = (TARGET_IN * 96.0) / CANVAS  # 2.88


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome or Edge executable not found.")


def extract_approved_svg(html_str: str) -> str:
    """Extracts the exact approved character SVG inside .badge-zone."""
    m = re.search(r'<div class="badge-zone">\s*(<svg.*?</svg>)\s*</div>', html_str, re.DOTALL)
    if not m:
        raise ValueError("Could not extract approved SVG from badge-zone.")
    svg = m.group(1)
    # Replace fixed pixel width/height so it scales smoothly inside square badge zone
    svg = re.sub(r'\bwidth="\d+"', 'width="100%"', svg, count=1)
    svg = re.sub(r'\bheight="\d+"', 'height="100%"', svg, count=1)
    return svg


def sparkle_svg(cx: float, cy: float, r: float, fill: str = "#FFFFFF") -> str:
    d = (
        f"M{cx},{cy - r} Q{cx + r*0.18},{cy - r*0.18} {cx + r},{cy} "
        f"Q{cx + r*0.18},{cy + r*0.18} {cx},{cy + r} "
        f"Q{cx - r*0.18},{cy + r*0.18} {cx - r},{cy} "
        f"Q{cx - r*0.18},{cy - r*0.18} {cx},{cy - r} Z"
    )
    return f'<path d="{d}" fill="{fill}"/>'


def build_square_html(cfg: dict) -> str:
    logo_uri = LOGO_PATH.as_uri()
    font_uri = INTER_FONT_PATH.as_uri()
    svg_art = extract_approved_svg(cfg["builder"]())

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{html.escape(cfg['line1'] + ' ' + cfg['line2'])} — {html.escape(cfg['cls'])} (3x3 ft)</title>
<style>
  @font-face {{
    font-family: 'InterLocal';
    src: url('{font_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
    font-display: block;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  @page {{ size: 36in 36in; margin: 0; }}
  html, body {{
    width: 36in;
    height: 36in;
    overflow: hidden;
    background: #FFFFFF;
    font-family: 'InterLocal', 'Inter', 'Segoe UI', Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .scaler {{
    width: {CANVAS}px;
    height: {CANVAS}px;
    transform: scale({PDF_SCALE});
    transform-origin: top left;
    overflow: hidden;
    position: relative;
  }}
  .plaque {{
    position: relative;
    width: {CANVAS}px;
    height: {CANVAS}px;
    overflow: hidden;
    background: {cfg['bg_gradient']};
  }}
  .inner-frame {{
    position: absolute;
    inset: 28px;
    border-radius: 56px;
    border: 7px dashed {cfg['dash_color']};
    box-shadow: inset 0 0 0 6px rgba(255,255,255,0.68);
    pointer-events: none;
  }}
  .layout {{
    position: absolute;
    inset: 56px 64px 52px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
  }}
  .top-row {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
  }}
  .class-pill {{
    display: inline-flex;
    align-items: center;
    gap: 14px;
    padding: 15px 34px;
    border-radius: 999px;
    font-size: 36px;
    font-weight: 900;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    background: {cfg['pill_bg']};
    color: {cfg['pill_fg']};
    border: 5px solid #FFFFFF;
    box-shadow: 0 9px 0 rgba(13, 43, 107, 0.22), 0 14px 28px rgba(13, 43, 107, 0.16);
  }}
  .logo-pill {{
    background: rgba(255, 255, 255, 0.95);
    border: 4px solid #FFFFFF;
    border-radius: 26px;
    padding: 12px 24px;
    box-shadow: 0 10px 24px rgba(13, 43, 107, 0.14);
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .logo-pill img {{
    height: 68px;
    width: auto;
    display: block;
  }}
  .hero-badge {{
    width: 600px;
    height: 600px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: -10px;
  }}
  .hero-badge svg {{
    width: 100%;
    height: 100%;
    display: block;
  }}
  .hero-title {{
    width: 100%;
    text-align: center;
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 0.93;
    margin-top: -18px;
  }}
  .word {{
    display: block;
    font-weight: 900;
    letter-spacing: -3.2px;
    -webkit-text-stroke: 18px #FFFFFF;
    paint-order: stroke fill;
    filter: drop-shadow(0 9px 0 rgba(13, 43, 107, 0.21)) drop-shadow(0 16px 26px rgba(13, 43, 107, 0.14));
  }}
  .bottom-row {{
    width: 100%;
    display: flex;
    align-items: center;
    gap: 20px;
    margin-top: 8px;
  }}
  .flourish-line {{
    flex: 1;
    height: 7px;
    border-radius: 999px;
    background: {cfg['line_grad']};
  }}
  .motto {{
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    white-space: nowrap;
    padding: 9px 26px;
    border-radius: 999px;
    background: rgba(255,255,255,0.88);
    color: {cfg['motto_fg']};
    border: 4px solid {cfg['motto_border']};
  }}
</style>
</head>
<body>
<div class="scaler">
  <div class="plaque">
    {cfg['pattern_svg']}
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%, rgba(255,255,255,0.56) 0%, rgba(255,255,255,0.16) 58%, rgba(255,255,255,0) 100%);"></div>

    <!-- Corner soft sparkle flourishes -->
    <svg style="position:absolute;left:42px;bottom:108px;width:72px;height:72px;opacity:0.32;" viewBox="0 0 100 100">{sparkle_svg(50,50,36,"#FFFFFF")}</svg>
    <svg style="position:absolute;right:42px;bottom:108px;width:72px;height:72px;opacity:0.32;" viewBox="0 0 100 100">{sparkle_svg(50,50,36,"#FFFFFF")}</svg>

    <div class="inner-frame"></div>

    <div class="layout">
      <div class="top-row">
        <div class="class-pill">{cfg['pill_icon']}{html.escape(cfg['cls'])}</div>
        <div class="logo-pill"><img src="{logo_uri}" alt="Hugs and Giggles"/></div>
      </div>

      <div class="hero-badge">{svg_art}</div>

      <div class="hero-title">
        <span class="word" style="font-size:{cfg['size1']}px; color:{cfg['color1']};">{html.escape(cfg['line1'])}</span>
        <span class="word" style="font-size:{cfg['size2']}px; color:{cfg['color2']}; margin-top:-4px;">{html.escape(cfg['line2'])}</span>
      </div>

      <div class="bottom-row">
        <div class="flourish-line"></div>
        <div class="motto">Play &bull; Learn &bull; Explore &bull; Grow</div>
        <div class="flourish-line"></div>
      </div>
    </div>
  </div>
</div>
</body>
</html>"""


CONFIGS = [
    {
        "slug": "01_Nanhe_Nawab_Playgroup",
        "cls": "PLAYGROUP",
        "line1": "Nanhe",
        "line2": "Nawab",
        "size1": 152,
        "size2": 168,
        "color1": "#0D2B6B",
        "color2": "#EA580C",
        "bg_gradient": "radial-gradient(circle at 50% 40%, #FEF9C3 0%, #FDE047 40%, #FACC15 76%, #F59E0B 100%)",
        "dash_color": "rgba(13,43,107,0.24)",
        "pill_bg": "#0D2B6B",
        "pill_fg": "#FDE047",
        "pill_icon": '<svg width="34" height="28" viewBox="0 0 36 28" fill="none"><path d="M3 22 L6 6 L13 13 L18 3 L23 13 L30 6 L33 22 Z" fill="#FACC15" stroke="#FFF" stroke-width="2" stroke-linejoin="round"/><rect x="4" y="22" width="28" height="4" rx="2" fill="#F97316"/></svg>',
        "line_grad": "linear-gradient(90deg, #0D2B6B, #F97316)",
        "motto_fg": "#0D2B6B",
        "motto_border": "#0D2B6B",
        "pattern_svg": '<svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.18;" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="p1" width="76" height="76" patternUnits="userSpaceOnUse"><path d="M38 10 L52 38 L38 66 L24 38 Z" fill="none" stroke="#92400E" stroke-width="2.5"/><circle cx="38" cy="38" r="4.5" fill="#B45309"/></pattern></defs><rect width="1200" height="1200" fill="url(#p1)"/></svg>',
        "builder": prev_gen.build_nanhe_nawab,
    },
    {
        "slug": "02_Natkhat_Ninjas_Nursery",
        "cls": "NURSERY",
        "line1": "Natkhat",
        "line2": "Ninjas",
        "size1": 148,
        "size2": 168,
        "color1": "#0D2B6B",
        "color2": "#15803D",
        "bg_gradient": "radial-gradient(circle at 50% 40%, #DCFCE7 0%, #86EFAC 40%, #22C55E 78%, #16A34A 100%)",
        "dash_color": "rgba(20,83,45,0.28)",
        "pill_bg": "#0D2B6B",
        "pill_fg": "#86EFAC",
        "pill_icon": '<svg width="30" height="30" viewBox="0 0 28 28" fill="none"><path d="M14 2 L17 10 L26 11 L19 17 L21 26 L14 21 L7 26 L9 17 L2 11 L11 10 Z" fill="#FACC15" stroke="#FFF" stroke-width="1.5"/></svg>',
        "line_grad": "linear-gradient(90deg, #0D2B6B, #16A34A, #FACC15)",
        "motto_fg": "#14532D",
        "motto_border": "#16A34A",
        "pattern_svg": '<svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.16;" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="p2" width="90" height="90" patternUnits="userSpaceOnUse"><path d="M22 45 C30 20 60 20 68 45 C60 70 30 70 22 45 Z" fill="#14532D" transform="rotate(-25 45 45)"/><circle cx="76" cy="16" r="5.5" fill="#FACC15"/></pattern></defs><rect width="1200" height="1200" fill="url(#p2)"/></svg>',
        "builder": prev_gen.build_natkhat_ninjas,
    },
    {
        "slug": "03_Jabardast_Juniors_JrKG",
        "cls": "JR. KG",
        "line1": "Jabardast",
        "line2": "Juniors",
        "size1": 144,
        "size2": 164,
        "color1": "#0D2B6B",
        "color2": "#F97316",
        "bg_gradient": "radial-gradient(circle at 50% 40%, #E0F2FE 0%, #7DD3FC 40%, #0EA5E9 78%, #0284C7 100%)",
        "dash_color": "rgba(13,43,107,0.26)",
        "pill_bg": "#F97316",
        "pill_fg": "#FFFFFF",
        "pill_icon": '<svg width="26" height="32" viewBox="0 0 24 30" fill="none"><path d="M14 2 L3 17 H12 L9 28 L21 12 H12 Z" fill="#FDE047" stroke="#FFF" stroke-width="1.5" stroke-linejoin="round"/></svg>',
        "line_grad": "linear-gradient(90deg, #0D2B6B, #0EA5E9, #FACC15)",
        "motto_fg": "#0D2B6B",
        "motto_border": "#0284C7",
        "pattern_svg": '<svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.17;" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="p3" width="42" height="42" patternUnits="userSpaceOnUse"><circle cx="21" cy="21" r="5.5" fill="#0D2B6B"/></pattern></defs><rect width="1200" height="1200" fill="url(#p3)"/></svg>',
        "builder": prev_gen.build_jabardast_juniors,
    },
    {
        "slug": "04_Super_Seniors_SrKG",
        "cls": "SR. KG",
        "line1": "Super",
        "line2": "Seniors",
        "size1": 158,
        "size2": 168,
        "color1": "#0D2B6B",
        "color2": "#EA580C",
        "bg_gradient": "radial-gradient(circle at 50% 40%, #FFEDD5 0%, #FDBA74 38%, #F97316 78%, #EA580C 100%)",
        "dash_color": "rgba(13,43,107,0.25)",
        "pill_bg": "#0D2B6B",
        "pill_fg": "#FDE047",
        "pill_icon": '<svg width="34" height="28" viewBox="0 0 36 28" fill="none"><polygon points="18,3 34,11 18,19 2,11" fill="#FACC15" stroke="#FFF" stroke-width="1.8" stroke-linejoin="round"/><path d="M9 15 V22 C14 25 22 25 27 22 V15" stroke="#FACC15" stroke-width="2.5" stroke-linecap="round"/></svg>',
        "line_grad": "linear-gradient(90deg, #0D2B6B, #F97316, #FACC15)",
        "motto_fg": "#0D2B6B",
        "motto_border": "#EA580C",
        "pattern_svg": '<svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.15;" xmlns="http://www.w3.org/2000/svg"><defs><pattern id="p4" width="66" height="66" patternUnits="userSpaceOnUse" patternTransform="rotate(32)"><rect width="18" height="66" fill="#FFFFFF"/><circle cx="46" cy="33" r="6.5" fill="#FDE047"/></pattern></defs><rect width="1200" height="1200" fill="url(#p4)"/></svg>',
        "builder": prev_gen.build_super_seniors,
    },
]


def render_pdf(browser: Path, html_path: Path, out_pdf: Path) -> None:
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={out_pdf}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out_pdf.exists():
        raise RuntimeError(f"PDF render failed for {out_pdf.name}: {res.stderr}")


def pdf_to_300dpi_jpg_and_verify(pdf_path: Path, out_jpg: Path, preview_jpg: Path) -> tuple[int, int, float]:
    doc = pdfium.PdfDocument(str(pdf_path))
    page = doc[0]
    w_pt, h_pt = page.get_size()
    scale = TARGET_PX / w_pt  # Exact 10,800 px square!
    bitmap = page.render(scale=scale)
    pil_im = bitmap.to_pil().convert("RGB")
    if pil_im.size != (TARGET_PX, TARGET_PX):
        pil_im = pil_im.resize((TARGET_PX, TARGET_PX), Image.Resampling.LANCZOS)
    pil_im.save(out_jpg, "JPEG", quality=95, subsampling=0, dpi=(DPI, DPI))

    # Small verification thumbnail
    thumb = pil_im.resize((1200, 1200), Image.Resampling.LANCZOS)
    thumb.save(preview_jpg, "JPEG", quality=90)
    doc.close()
    mb = out_jpg.stat().st_size / (1024 * 1024)
    return pil_im.size[0], pil_im.size[1], mb


def main() -> None:
    browser = find_browser()
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for cfg in CONFIGS:
            slug = cfg["slug"]
            html_file = tmp_dir / f"{slug}_3x3ft.html"
            html_file.write_text(build_square_html(cfg), encoding="utf-8")

            out_pdf = BASE_DIR / f"{slug}_3x3ft_VECTOR.pdf"
            out_jpg = BASE_DIR / f"{slug}_3x3ft_300DPI.jpg"
            prev_jpg = PREVIEW_DIR / f"{slug}_VERIFY_1200x1200.jpg"

            render_pdf(browser, html_file, out_pdf)
            w, h, mb = pdf_to_300dpi_jpg_and_verify(out_pdf, out_jpg, prev_jpg)
            pdf_mb = out_pdf.stat().st_size / (1024 * 1024)
            print(f"[DONE] {slug}: JPG {w}x{h} @ {DPI} DPI ({mb:.2f} MB) | Vector PDF ({pdf_mb:.2f} MB)")


if __name__ == "__main__":
    main()
