"""
Generates Hugs and Giggles — Principal's Office Door Plaque (3 x 3 ft / 36 x 36 in @ 300 DPI).
Matching the exact family style of the 4 Classroom Door Plaques in this folder:
  - Office Name: The H&G Office
  - Role Pill:   PRINCIPAL'S OFFICE
  - Theme:       Prestige Royal Navy, Warm Gold & Ivory Crest (Laurel + Open Book + Rising Star + Shield)

Exports:
  - 05_The_HG_Office_Principals_Office_3x3ft_300DPI.jpg  (10,800 x 10,800 px @ 300 DPI RGB)
  - 05_The_HG_Office_Principals_Office_3x3ft_VECTOR.pdf  (Exact 36 x 36 in Print-Shop Vector PDF)
"""

import html
import subprocess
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

CANVAS = 1200
TARGET_IN = 36.0
DPI = 300
TARGET_PX = int(TARGET_IN * DPI)
PDF_SCALE = (TARGET_IN * 96.0) / CANVAS  # 2.88


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome or Edge executable not found.")


def sparkle_svg(cx: float, cy: float, r: float, fill: str = "#FFFFFF", stroke: str = "") -> str:
    s_attr = f' stroke="{stroke}" stroke-width="2"' if stroke else ""
    d = (
        f"M{cx},{cy - r} Q{cx + r*0.18},{cy - r*0.18} {cx + r},{cy} "
        f"Q{cx + r*0.18},{cy + r*0.18} {cx},{cy + r} "
        f"Q{cx - r*0.18},{cy + r*0.18} {cx - r},{cy} "
        f"Q{cx - r*0.18},{cy - r*0.18} {cx},{cy - r} Z"
    )
    return f'<path d="{d}" fill="{fill}"{s_attr}/>'


def build_office_svg() -> str:
    """Prestige, warm, welcoming Principal's Office crest matching the die-cut medallion family."""
    return """
    <svg viewBox="0 0 490 500" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <radialGradient id="ofMed" cx="48%" cy="38%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="68%" stop-color="#FFFBEB"/>
          <stop offset="100%" stop-color="#FDE68A"/>
        </radialGradient>
        <linearGradient id="shieldNavy" x1="0.1" y1="0" x2="0.9" y2="1">
          <stop offset="0%" stop-color="#2554B0"/>
          <stop offset="50%" stop-color="#0D2B6B"/>
          <stop offset="100%" stop-color="#071940"/>
        </linearGradient>
        <linearGradient id="goldRich" x1="0.1" y1="0" x2="0.9" y2="1">
          <stop offset="0%" stop-color="#FEF08A"/>
          <stop offset="35%" stop-color="#FACC15"/>
          <stop offset="76%" stop-color="#F59E0B"/>
          <stop offset="100%" stop-color="#B45309"/>
        </linearGradient>
        <linearGradient id="orangeRib" x1="0" y1="0" x2="1" y2="0.4">
          <stop offset="0%" stop-color="#FB923C"/>
          <stop offset="52%" stop-color="#F97316"/>
          <stop offset="100%" stop-color="#C2410C"/>
        </linearGradient>
        <linearGradient id="bookPage" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#FFFFFF"/>
          <stop offset="100%" stop-color="#FEF3C7"/>
        </linearGradient>
        <filter id="ofShadow" x="-15%" y="-15%" width="130%" height="140%">
          <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#071940" flood-opacity="0.28"/>
        </filter>
        <filter id="crestDrop" x="-20%" y="-20%" width="140%" height="140%">
          <feDropShadow dx="0" dy="8" stdDeviation="7" flood-color="#071940" flood-opacity="0.26"/>
        </filter>
      </defs>

      <!-- Die-Cut Medallion Base -->
      <g filter="url(#ofShadow)">
        <circle cx="245" cy="252" r="224" fill="#FFFFFF"/>
        <circle cx="245" cy="252" r="206" fill="url(#ofMed)" stroke="#D97706" stroke-width="6" stroke-dasharray="16 10"/>
        <circle cx="245" cy="252" r="184" fill="#FEF3C7" opacity="0.48"/>
      </g>

      <!-- Soft Golden Sunburst Rays inside medallion -->
      <g opacity="0.42" fill="#FDE68A">
        <path d="M245,252 L205,66 L285,66 Z"/>
        <path d="M245,252 L390,118 L430,192 Z"/>
        <path d="M245,252 L430,312 L386,390 Z"/>
        <path d="M245,252 L285,436 L205,436 Z"/>
        <path d="M245,252 L104,390 L60,312 Z"/>
        <path d="M245,252 L60,192 L100,118 Z"/>
      </g>

      <!-- Symmetrical Golden Laurel Wreath -->
      <g filter="url(#crestDrop)">
        <!-- Left stem -->
        <path d="M180,382 C98,354 66,274 88,186 C96,158 112,134 128,118" fill="none" stroke="#B45309" stroke-width="7" stroke-linecap="round"/>
        <!-- Left laurel leaves -->
        <g fill="url(#goldRich)" stroke="#92400E" stroke-width="2.2">
          <path d="M108,144 C82,138 68,116 74,104 C92,108 106,126 110,142 Z"/>
          <path d="M116,156 C132,136 142,116 134,104 C118,112 110,132 112,152 Z"/>
          <path d="M90,192 C60,190 42,172 46,158 C66,156 84,172 90,190 Z"/>
          <path d="M96,204 C114,186 122,164 114,152 C98,162 92,182 94,200 Z"/>
          <path d="M84,248 C54,254 36,240 36,226 C56,218 74,230 84,246 Z"/>
          <path d="M92,260 C110,244 118,224 108,212 C94,222 88,242 90,258 Z"/>
          <path d="M98,308 C68,318 48,310 46,294 C64,284 84,292 98,306 Z"/>
          <path d="M106,318 C122,302 128,280 116,270 C104,280 100,300 104,316 Z"/>
          <path d="M132,358 C108,376 86,374 80,358 C96,344 118,346 132,356 Z"/>
          <path d="M144,366 C158,348 160,326 148,318 C136,330 136,350 142,364 Z"/>
        </g>

        <!-- Right stem -->
        <path d="M310,382 C392,354 424,274 402,186 C394,158 378,134 362,118" fill="none" stroke="#B45309" stroke-width="7" stroke-linecap="round"/>
        <!-- Right laurel leaves (mirrored cleanly) -->
        <g transform="translate(490,0) scale(-1,1)" fill="url(#goldRich)" stroke="#92400E" stroke-width="2.2">
          <path d="M108,144 C82,138 68,116 74,104 C92,108 106,126 110,142 Z"/>
          <path d="M116,156 C132,136 142,116 134,104 C118,112 110,132 112,152 Z"/>
          <path d="M90,192 C60,190 42,172 46,158 C66,156 84,172 90,190 Z"/>
          <path d="M96,204 C114,186 122,164 114,152 C98,162 92,182 94,200 Z"/>
          <path d="M84,248 C54,254 36,240 36,226 C56,218 74,230 84,246 Z"/>
          <path d="M92,260 C110,244 118,224 108,212 C94,222 88,242 90,258 Z"/>
          <path d="M98,308 C68,318 48,310 46,294 C64,284 84,292 98,306 Z"/>
          <path d="M106,318 C122,302 128,280 116,270 C104,280 100,300 104,316 Z"/>
          <path d="M132,358 C108,376 86,374 80,358 C96,344 118,346 132,356 Z"/>
          <path d="M144,366 C158,348 160,326 148,318 C136,330 136,350 142,364 Z"/>
        </g>

        <!-- Prestige Royal Navy Shield Crest -->
        <path d="M245,94 C300,94 342,114 364,126 C366,242 338,348 245,398 C152,348 124,242 126,126 C148,114 190,94 245,94 Z"
              fill="url(#goldRich)" stroke="#FFFFFF" stroke-width="14" stroke-linejoin="round" paint-order="stroke"/>
        <path d="M245,112 C292,112 328,128 348,138 C350,238 324,332 245,378 C166,332 140,238 142,138 C162,128 198,112 245,112 Z"
              fill="url(#shieldNavy)" stroke="#92400E" stroke-width="4.5" stroke-linejoin="round"/>
        <!-- Gloss sheen on left shield face -->
        <path d="M156,152 C186,138 216,128 245,128 C216,184 180,238 156,258 C152,222 152,186 156,152 Z"
              fill="#FFFFFF" opacity="0.16"/>

        <!-- Rising Golden Sun / Guiding Star Rays inside Shield -->
        <g opacity="0.34" fill="#FDE047">
          <path d="M245,256 L190,148 L216,140 Z"/>
          <path d="M245,256 L232,132 L258,132 Z"/>
          <path d="M245,256 L274,140 L300,148 Z"/>
        </g>

        <!-- Glowing Guiding Star / Leadership Emblem -->
        <path d="M245,146 L256,174 L286,176 L263,195 L270,224 L245,208 L220,224 L227,195 L204,176 L234,174 Z"
              fill="url(#goldRich)" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round" paint-order="stroke"/>
        <path d="M245,146 L256,174 L286,176 L263,195 L270,224 L245,208 L220,224 L227,195 L204,176 L234,174 Z"
              fill="url(#goldRich)" stroke="#B45309" stroke-width="2.5" stroke-linejoin="round"/>
        <circle cx="245" cy="186" r="10" fill="#FFFBEB" opacity="0.65"/>

        <!-- Open Storybook of Wisdom & Warmth -->
        <g>
          <!-- Hardcover Orange backing -->
          <path d="M162,254 Q204,238 245,260 Q286,238 328,254 L334,306 Q288,292 245,314 Q202,292 156,306 Z"
                fill="url(#orangeRib)" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>
          <path d="M162,254 Q204,238 245,260 Q286,238 328,254 L334,306 Q288,292 245,314 Q202,292 156,306 Z"
                fill="url(#orangeRib)" stroke="#9A3412" stroke-width="3" stroke-linejoin="round"/>
          <!-- Left page -->
          <path d="M168,246 Q206,232 243,254 L243,300 Q206,280 165,294 Z"
                fill="url(#bookPage)" stroke="#B45309" stroke-width="2.8" stroke-linejoin="round"/>
          <!-- Right page -->
          <path d="M322,246 Q284,232 247,254 L247,300 Q284,280 325,294 Z"
                fill="url(#bookPage)" stroke="#B45309" stroke-width="2.8" stroke-linejoin="round"/>
          <!-- Subtle golden page lines -->
          <path d="M180,260 Q208,250 232,264" fill="none" stroke="#D97706" stroke-width="2.8" stroke-linecap="round" opacity="0.55"/>
          <path d="M180,274 Q208,264 232,278" fill="none" stroke="#D97706" stroke-width="2.8" stroke-linecap="round" opacity="0.45"/>
          <path d="M310,260 Q282,250 258,264" fill="none" stroke="#D97706" stroke-width="2.8" stroke-linecap="round" opacity="0.55"/>
          <path d="M310,274 Q282,264 258,278" fill="none" stroke="#D97706" stroke-width="2.8" stroke-linecap="round" opacity="0.45"/>
          <!-- Bookmark tassel ribbon -->
          <path d="M245,254 L245,322 L238,315 L231,322 L231,258 Z" fill="#0EA5E9" stroke="#0369A1" stroke-width="1.8" stroke-linejoin="round" opacity="0.92"/>
        </g>

        <!-- Small Crisp Crown Finial sitting cleanly on top of Shield -->
        <g>
          <path d="M206,102 L212,68 L229,82 L245,54 L261,82 L278,68 L284,102 Z"
                fill="url(#goldRich)" stroke="#FFFFFF" stroke-width="9" stroke-linejoin="round" paint-order="stroke"/>
          <path d="M206,102 L212,68 L229,82 L245,54 L261,82 L278,68 L284,102 Z"
                fill="url(#goldRich)" stroke="#B45309" stroke-width="3.2" stroke-linejoin="round"/>
          <circle cx="245" cy="52" r="8" fill="#F97316" stroke="#FFFFFF" stroke-width="3"/>
          <circle cx="211" cy="66" r="6" fill="#0EA5E9" stroke="#FFFFFF" stroke-width="2.5"/>
          <circle cx="279" cy="66" r="6" fill="#16A34A" stroke="#FFFFFF" stroke-width="2.5"/>
        </g>

        <!-- Bottom Curved Leadership Ribbon Bow -->
        <g>
          <path d="M138,376 L112,418 L156,406 L176,432 L198,386 Z" fill="#EA580C" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>
          <path d="M352,376 L378,418 L334,406 L314,432 L292,386 Z" fill="#EA580C" stroke="#FFFFFF" stroke-width="7" stroke-linejoin="round" paint-order="stroke"/>
          <path d="M134,370 Q245,408 356,370 L346,404 Q245,436 144,404 Z"
                fill="url(#orangeRib)" stroke="#FFFFFF" stroke-width="8" stroke-linejoin="round" paint-order="stroke"/>
          <path d="M134,370 Q245,408 356,370 L346,404 Q245,436 144,404 Z"
                fill="url(#orangeRib)" stroke="#9A3412" stroke-width="3" stroke-linejoin="round"/>
          <!-- Three neat golden stars centered on ribbon -->
          <path d="M245,386 L248.5,394.5 L258,395.5 L251,401.5 L253,411 L245,406 L237,411 L239,401.5 L232,395.5 L241.5,394.5 Z" fill="#FEF08A"/>
          <circle cx="206" cy="396" r="5" fill="#FEF08A"/>
          <circle cx="284" cy="396" r="5" fill="#FEF08A"/>
        </g>
      </g>

      <!-- Floating Elegant Sparkles -->
      """ + sparkle_svg(152, 82, 18, "#FACC15", "#FFFFFF") + """
      """ + sparkle_svg(342, 82, 18, "#FFFFFF", "#D97706") + """
      """ + sparkle_svg(66, 286, 15, "#FACC15", "#B45309") + """
      """ + sparkle_svg(424, 284, 15, "#FFFFFF", "#D97706") + """
      <circle cx="182" cy="64" r="6" fill="#0EA5E9"/>
      <circle cx="310" cy="64" r="6" fill="#F97316"/>
    </svg>
    """


def build_office_html() -> str:
    logo_uri = LOGO_PATH.as_uri()
    font_uri = INTER_FONT_PATH.as_uri()
    svg_art = build_office_svg()

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>The H&amp;G Office — Principal's Office (3x3 ft)</title>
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
    /* Prestige Warm Royal Navy + Cream-Gold radial world */
    background: radial-gradient(circle at 50% 42%, #FFFDF5 0%, #EEF2FF 36%, #93B4E8 68%, #1E3A8A 94%, #0D2B6B 100%);
  }}
  .inner-frame {{
    position: absolute;
    inset: 28px;
    border-radius: 56px;
    border: 7px dashed rgba(250, 204, 21, 0.72);
    box-shadow: inset 0 0 0 6px rgba(255,255,255,0.75);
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
    gap: 13px;
    padding: 15px 32px;
    border-radius: 999px;
    font-size: 31px;
    font-weight: 900;
    letter-spacing: 2px;
    text-transform: uppercase;
    background: #0D2B6B;
    color: #FDE047;
    border: 5px solid #FFFFFF;
    box-shadow: 0 9px 0 rgba(13, 43, 107, 0.25), 0 14px 28px rgba(13, 43, 107, 0.18);
  }}
  .logo-pill {{
    background: rgba(255, 255, 255, 0.96);
    border: 4px solid #FFFFFF;
    border-radius: 26px;
    padding: 12px 24px;
    box-shadow: 0 10px 24px rgba(13, 43, 107, 0.18);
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
    width: 604px;
    height: 604px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: -8px;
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
    margin-top: -20px;
  }}
  .word {{
    display: block;
    font-weight: 900;
    letter-spacing: -3.2px;
    -webkit-text-stroke: 18px #FFFFFF;
    paint-order: stroke fill;
    filter: drop-shadow(0 9px 0 rgba(13, 43, 107, 0.26)) drop-shadow(0 16px 26px rgba(13, 43, 107, 0.18));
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
    background: linear-gradient(90deg, #FACC15, #F97316, #0D2B6B);
  }}
  .flourish-line.rev {{
    background: linear-gradient(90deg, #0D2B6B, #F97316, #FACC15);
  }}
  .motto {{
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    white-space: nowrap;
    padding: 9px 26px;
    border-radius: 999px;
    background: rgba(255,255,255,0.92);
    color: #0D2B6B;
    border: 4px solid #F59E0B;
  }}
</style>
</head>
<body>
<div class="scaler">
  <div class="plaque">
    <!-- Refined Golden Heritage Diamond Trellis Pattern -->
    <svg style="position:absolute;inset:0;width:100%;height:100%;opacity:0.16;" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="pOff" width="76" height="76" patternUnits="userSpaceOnUse">
          <path d="M38 10 L54 38 L38 66 L22 38 Z" fill="none" stroke="#FACC15" stroke-width="2.5"/>
          <circle cx="38" cy="38" r="4.5" fill="#FFFFFF"/>
        </pattern>
      </defs>
      <rect width="1200" height="1200" fill="url(#pOff)"/>
    </svg>
    <!-- Soft bright center spotlight halo -->
    <div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%, rgba(255,253,245,0.68) 0%, rgba(255,255,255,0.18) 56%, rgba(13,43,107,0.10) 100%);"></div>

    <!-- Corner soft stars -->
    <svg style="position:absolute;left:42px;bottom:108px;width:72px;height:72px;opacity:0.38;" viewBox="0 0 100 100">{sparkle_svg(50,50,36,"#FDE047")}</svg>
    <svg style="position:absolute;right:42px;bottom:108px;width:72px;height:72px;opacity:0.38;" viewBox="0 0 100 100">{sparkle_svg(50,50,36,"#FDE047")}</svg>

    <div class="inner-frame"></div>

    <div class="layout">
      <div class="top-row">
        <div class="class-pill">
          <svg width="28" height="30" viewBox="0 0 28 32" fill="none">
            <path d="M14 2 L24 6.5 V15.5 C24 22.5 19.5 27.5 14 30 C8.5 27.5 4 22.5 4 15.5 V6.5 Z" fill="#FACC15" stroke="#FFFFFF" stroke-width="2" stroke-linejoin="round"/>
            <path d="M14 9 L15.8 13 L20 13.4 L16.8 16.2 L17.8 20.5 L14 18.2 L10.2 20.5 L11.2 16.2 L8 13.4 L12.2 13 Z" fill="#0D2B6B"/>
          </svg>
          PRINCIPAL&rsquo;S OFFICE
        </div>
        <div class="logo-pill"><img src="{logo_uri}" alt="Hugs and Giggles"/></div>
      </div>

      <div class="hero-badge">{svg_art}</div>

      <div class="hero-title">
        <span class="word" style="font-size:150px; color:#0D2B6B;">The H&amp;G</span>
        <span class="word" style="font-size:168px; color:#EA580C; margin-top:-4px;">Office</span>
      </div>

      <div class="bottom-row">
        <div class="flourish-line"></div>
        <div class="motto">Play &bull; Learn &bull; Explore &bull; Grow</div>
        <div class="flourish-line rev"></div>
      </div>
    </div>
  </div>
</div>
</body>
</html>"""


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
        raise RuntimeError(f"PDF render failed: {res.stderr}")


def main() -> None:
    browser = find_browser()
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    slug = "05_The_HG_Office_Principals_Office"
    out_pdf = BASE_DIR / f"{slug}_3x3ft_VECTOR.pdf"
    out_jpg = BASE_DIR / f"{slug}_3x3ft_300DPI.jpg"
    prev_jpg = PREVIEW_DIR / f"{slug}_VERIFY_1200x1200.jpg"

    with tempfile.TemporaryDirectory() as tmp:
        html_file = Path(tmp) / f"{slug}.html"
        html_file.write_text(build_office_html(), encoding="utf-8")
        render_pdf(browser, html_file, out_pdf)

    doc = pdfium.PdfDocument(str(out_pdf))
    page = doc[0]
    w_pt, _ = page.get_size()
    bitmap = page.render(scale=TARGET_PX / w_pt)
    pil_im = bitmap.to_pil().convert("RGB")
    if pil_im.size != (TARGET_PX, TARGET_PX):
        pil_im = pil_im.resize((TARGET_PX, TARGET_PX), Image.Resampling.LANCZOS)
    pil_im.save(out_jpg, "JPEG", quality=95, subsampling=0, dpi=(DPI, DPI))
    pil_im.resize((1200, 1200), Image.Resampling.LANCZOS).save(prev_jpg, "JPEG", quality=90)
    doc.close()

    print(f"[DONE] {slug}: JPG {pil_im.size[0]}x{pil_im.size[1]} @ {DPI} DPI ({out_jpg.stat().st_size/1024/1024:.2f} MB) | Vector PDF ({out_pdf.stat().st_size/1024/1024:.2f} MB)")


if __name__ == "__main__":
    main()
