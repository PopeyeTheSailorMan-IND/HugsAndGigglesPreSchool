"""Generate the official Hugs and Giggles Annual Fee Structure Poster pack.

Outputs in Designing/Annual_Fee_Structure_Poster/:
  - Hugs_and_Giggles_Annual_Fee_Structure_1080x1350.png   (WhatsApp / Instagram / FB HD)
  - Hugs_and_Giggles_Annual_Fee_Structure_A4_300DPI.png   (2480 x 3508 px @ 300 DPI)
  - Hugs_and_Giggles_Annual_Fee_Structure_A4_PRINT.pdf    (Exact A4 print-ready PDF)
"""

import base64
import shutil
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from PIL import Image
from reportlab.graphics.barcode import qr
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"
INTER_FONT_PATH = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions%20and%20Fees."
)

# Exact A4 in mm / inches / CSS px @ 96 DPI
A4_W_MM = 210.0
A4_H_MM = 297.0
MM_TO_IN = 1.0 / 25.4
A4_W_IN = A4_W_MM * MM_TO_IN
A4_H_IN = A4_H_MM * MM_TO_IN
CSS_A4_W = 793.7008
CSS_A4_H = 1122.5197


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size: int = 84, color: str = "#0D2B6B") -> str:
    widget = qr.QrCodeWidget(url)
    widget.draw()
    modules = widget.qr.modules
    n = len(modules)
    cell = size / n
    rects = []
    for r, row in enumerate(modules):
        for c, val in enumerate(row):
            if val:
                x = c * cell
                y = r * cell
                rects.append(
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.28:.2f}" height="{cell + 0.28:.2f}" fill="{color}"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


# ── Cute crisp custom SVG icons ─────────────────────────────────────────────
ICON_ID_CARD = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <rect x="33" y="6" width="14" height="14" rx="4" fill="#3B82F6" stroke="#0D2B6B" stroke-width="2.6"/>
  <rect x="37" y="10" width="6" height="4" rx="2" fill="#E0F2FE"/>
  <g transform="rotate(-8 40 46)">
    <rect x="10" y="21" width="60" height="46" rx="8" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="3"/>
    <rect x="10" y="21" width="60" height="10" rx="5" fill="#0EA5E9"/>
    <rect x="44" y="36" width="20" height="24" rx="4" fill="#FEF08A" stroke="#0D2B6B" stroke-width="2"/>
    <circle cx="54" cy="44.5" r="4.5" fill="#F97316"/>
    <path d="M47 58c0-4.2 3.2-6.8 7-6.8s7 2.6 7 6.8" fill="#0D2B6B"/>
    <rect x="16" y="39" width="22" height="4" rx="2" fill="#0D2B6B"/>
    <rect x="16" y="47" width="18" height="3.5" rx="1.7" fill="#64748B"/>
    <rect x="16" y="54" width="20" height="3.5" rx="1.7" fill="#94A3B8"/>
  </g>
</svg>
"""

ICON_GIFT_KIT = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <path d="M39 24 C29 6, 14 14, 24 25 C28 29, 36 27, 39 24 Z" fill="#F97316" stroke="#0D2B6B" stroke-width="2.6" stroke-linejoin="round"/>
  <path d="M41 24 C51 6, 66 14, 56 25 C52 29, 44 27, 41 24 Z" fill="#F97316" stroke="#0D2B6B" stroke-width="2.6" stroke-linejoin="round"/>
  <circle cx="40" cy="24.5" r="4.5" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.4"/>
  <rect x="16" y="35" width="48" height="34" rx="6" fill="#F9A8D4" stroke="#0D2B6B" stroke-width="3"/>
  <rect x="12" y="26" width="56" height="13" rx="4" fill="#F472B6" stroke="#0D2B6B" stroke-width="3"/>
  <rect x="35" y="26" width="10" height="43" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.6"/>
  <circle cx="24" cy="48" r="2.2" fill="#FFFFFF" opacity="0.9"/>
  <circle cx="56" cy="56" r="2.4" fill="#FFFFFF" opacity="0.9"/>
  <circle cx="26" cy="60" r="1.8" fill="#FFFFFF" opacity="0.9"/>
  <circle cx="54" cy="45" r="1.8" fill="#FFFFFF" opacity="0.9"/>
</svg>
"""

ICON_UNIFORM = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <!-- Orange polo tee (matching real H&G uniform!) -->
  <path d="M22 18 L34 13 L46 13 L58 18 L68 29 L58 37 L53 31 L53 56 L27 56 L27 31 L22 37 L12 29 Z"
        fill="#F97316" stroke="#0D2B6B" stroke-width="3" stroke-linejoin="round"/>
  <!-- Navy collar & cuffs -->
  <path d="M31 14 L40 24 L49 14 Z" fill="#0D2B6B"/>
  <path d="M32 14 L40 22 L48 14" fill="none" stroke="#FFFFFF" stroke-width="1.6"/>
  <rect x="38.5" y="22" width="3" height="9" rx="1.2" fill="#0D2B6B"/>
  <path d="M12 29 L16 33 L24 27 L20 22 Z" fill="#0D2B6B"/>
  <path d="M68 29 L64 33 L56 27 L60 22 Z" fill="#0D2B6B"/>
  <!-- Little H&G chest badge -->
  <circle cx="46" cy="31" r="4.2" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="1.2"/>
  <circle cx="46" cy="31" r="1.8" fill="#FACC15"/>
  <!-- Navy track shorts / jogger -->
  <path d="M27 53 L53 53 L59 71 L43 71 L40 62 L37 71 L21 71 Z"
        fill="#0D2B6B" stroke="#0D2B6B" stroke-width="2.6" stroke-linejoin="round"/>
  <line x1="27" y1="57.5" x2="53" y2="57.5" stroke="#FACC15" stroke-width="2.2" stroke-dasharray="3 2.5"/>
</svg>
"""

ICON_SCHOOL_BAG = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <!-- Handle & straps -->
  <path d="M31 17 C31 9, 49 9, 49 17" fill="none" stroke="#475569" stroke-width="4.5" stroke-linecap="round"/>
  <rect x="13" y="42" width="8" height="20" rx="4" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.4"/>
  <rect x="59" y="42" width="8" height="20" rx="4" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.4"/>
  <!-- Main sky blue bag body -->
  <rect x="18" y="17" width="44" height="52" rx="16" fill="#0EA5E9" stroke="#0D2B6B" stroke-width="3"/>
  <!-- Front sunny yellow pocket -->
  <rect x="24" y="41" width="32" height="23" rx="9" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.6"/>
  <path d="M27 47 L53 47" stroke="#0D2B6B" stroke-width="2" stroke-dasharray="3 2.5"/>
  <!-- Cute bear / smile patch -->
  <circle cx="34" cy="27" r="3" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="1.6"/>
  <circle cx="46" cy="27" r="3" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="1.6"/>
  <circle cx="40" cy="31" r="7.5" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="2"/>
  <text x="40" y="31.5" text-anchor="middle" dominant-baseline="central" font-family="InterLocal, Inter, Arial, sans-serif" font-size="5.8" font-weight="900" fill="#0D2B6B">H&amp;G</text>
  <!-- Cute accent zipper -->
  <circle cx="40" cy="54" r="3.2" fill="#F97316" stroke="#0D2B6B" stroke-width="1.6"/>
</svg>
"""

ICON_STATIONERY = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <!-- Pencils sticking out -->
  <g transform="rotate(-14 26 28)">
    <rect x="22" y="16" width="8" height="28" fill="#EF4444" stroke="#0D2B6B" stroke-width="2.2"/>
    <polygon points="22,16 30,16 26,8" fill="#FDE68A" stroke="#0D2B6B" stroke-width="2"/>
    <polygon points="24.5,11 27.5,11 26,8" fill="#0D2B6B"/>
  </g>
  <g transform="rotate(2 40 26)">
    <rect x="35.5" y="13" width="9" height="31" fill="#FACC15" stroke="#0D2B6B" stroke-width="2.2"/>
    <polygon points="35.5,13 44.5,13 40,5" fill="#FDE68A" stroke="#0D2B6B" stroke-width="2"/>
    <polygon points="38.5,8 41.5,8 40,5" fill="#0D2B6B"/>
  </g>
  <g transform="rotate(15 54 29)">
    <rect x="50" y="16" width="8" height="28" fill="#22C55E" stroke="#0D2B6B" stroke-width="2.2"/>
    <polygon points="50,16 58,16 54,8" fill="#FDE68A" stroke="#0D2B6B" stroke-width="2"/>
    <polygon points="52.5,11 55.5,11 54,8" fill="#0D2B6B"/>
  </g>
  <!-- Cup holder -->
  <path d="M18 36 L62 36 L57 68 C56.6 70.5, 54.5 72, 52 72 L28 72 C25.5 72, 23.4 70.5, 23 68 Z"
        fill="#38BDF8" stroke="#0D2B6B" stroke-width="3" stroke-linejoin="round"/>
  <ellipse cx="40" cy="36" rx="22" ry="4.5" fill="#0284C7" stroke="#0D2B6B" stroke-width="2.4"/>
  <path d="M23 51 L57 51" stroke="#FFFFFF" stroke-width="4" opacity="0.5"/>
  <circle cx="40" cy="59" r="3.5" fill="#FACC15"/>
</svg>
"""

ICON_SCHOOL_BUS = """
<svg viewBox="0 0 80 80" class="inc-svg" xmlns="http://www.w3.org/2000/svg">
  <rect x="8" y="21" width="64" height="36" rx="10" fill="#FACC15" stroke="#0D2B6B" stroke-width="3"/>
  <path d="M8 45 L72 45" stroke="#F97316" stroke-width="5"/>
  <rect x="14" y="27" width="11" height="12" rx="2.5" fill="#E0F2FE" stroke="#0D2B6B" stroke-width="2.2"/>
  <rect x="29" y="27" width="11" height="12" rx="2.5" fill="#E0F2FE" stroke="#0D2B6B" stroke-width="2.2"/>
  <rect x="44" y="27" width="11" height="12" rx="2.5" fill="#E0F2FE" stroke="#0D2B6B" stroke-width="2.2"/>
  <path d="M59 27 L67 27 C69 27, 70 29, 70 31 L70 39 L59 39 Z" fill="#BAE6FD" stroke="#0D2B6B" stroke-width="2.2"/>
  <!-- Cute headlights & bumpers -->
  <circle cx="71" cy="50" r="3" fill="#FFFBEB" stroke="#0D2B6B" stroke-width="1.8"/>
  <rect x="6" y="48" width="5" height="6" rx="2" fill="#EF4444"/>
  <!-- Roof sign -->
  <rect x="29" y="16" width="22" height="6" rx="3" fill="#F97316" stroke="#0D2B6B" stroke-width="2"/>
  <!-- Wheels -->
  <circle cx="24" cy="58" r="8.5" fill="#1E293B" stroke="#0D2B6B" stroke-width="2.2"/>
  <circle cx="24" cy="58" r="3.6" fill="#E2E8F0"/>
  <circle cx="56" cy="58" r="8.5" fill="#1E293B" stroke="#0D2B6B" stroke-width="2.2"/>
  <circle cx="56" cy="58" r="3.6" fill="#E2E8F0"/>
</svg>
"""

RAINBOW_SVG = """
<svg viewBox="0 0 110 74" xmlns="http://www.w3.org/2000/svg" class="deco-rainbow">
  <path d="M16 58 A39 39 0 0 1 94 58" fill="none" stroke="#EF4444" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M23.5 58 A31.5 31.5 0 0 1 86.5 58" fill="none" stroke="#F97316" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M31 58 A24 24 0 0 1 79 58" fill="none" stroke="#FACC15" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M38.5 58 A16.5 16.5 0 0 1 71.5 58" fill="none" stroke="#22C55E" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M46 58 A9 9 0 0 1 64 58" fill="none" stroke="#0EA5E9" stroke-width="7.5" stroke-linecap="round"/>
  <!-- Fluffy clouds at ends -->
  <g fill="#FFFFFF" stroke="#BAE6FD" stroke-width="1.6">
    <circle cx="16" cy="58" r="9"/><circle cx="26" cy="54" r="10"/><circle cx="34" cy="60" r="8"/>
    <circle cx="76" cy="60" r="8"/><circle cx="85" cy="54" r="10"/><circle cx="94" cy="58" r="9"/>
  </g>
</svg>
"""

PLANE_SVG = """
<svg viewBox="0 0 128 84" xmlns="http://www.w3.org/2000/svg" class="deco-plane">
  <path d="M6 72 C28 60, 48 80, 62 62 C72 50, 56 38, 46 48 C38 56, 52 72, 74 52 C84 42, 92 32, 98 25"
        fill="none" stroke="#0D2B6B" stroke-width="2.2" stroke-dasharray="5 5" opacity="0.65"/>
  <g transform="translate(86, 4) rotate(-18)">
    <polygon points="0,14 36,2 20,26 16,17" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="2.2" stroke-linejoin="round"/>
    <polygon points="36,2 16,17 18,24" fill="#BAE6FD" stroke="#0D2B6B" stroke-width="2" stroke-linejoin="round"/>
  </g>
</svg>
"""


def build_poster_html(
    logo_top_uri: str,
    boy_uri: str,
    girl_uri: str,
    qr_svg: str,
    mode: str = "social",  # "social" (1080x1350) or "a4" (793.7 x 1122.5 px CSS)
) -> str:
    is_a4 = mode == "a4"
    page_w_css = f"{A4_W_MM}mm" if is_a4 else "1080px"
    page_h_css = f"{A4_H_MM}mm" if is_a4 else "1350px"
    s = 0.785 if is_a4 else 1.0  # Proportional visual scale for A4 CSS px vs 1080px

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Annual Fee Structure (2027–28)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
<style>
  @font-face {{
    font-family: 'InterLocal';
    src: url('/_tmp_inter.ttf') format('truetype');
    font-weight: 100 900;
    font-style: normal;
    font-display: swap;
  }}

  @page {{
    size: {page_w_css} {page_h_css};
    margin: 0;
  }}

  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}

  html, body {{
    width: {page_w_css};
    height: {page_h_css};
    overflow: hidden;
    font-family: 'InterLocal', 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #BAE6FD;
    color: #0D2B6B;
  }}

  .poster {{
    position: relative;
    width: {page_w_css};
    height: {page_h_css};
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: {18*s:.1f}px {34*s:.1f}px {20*s:.1f}px {34*s:.1f}px;
    background:
      radial-gradient(circle at 50% 6%, rgba(255,255,255,0.92) 0%, rgba(255,255,255,0) 34%),
      radial-gradient(circle at 14% 18%, rgba(255,255,255,0.75) 0%, rgba(255,255,255,0) 24%),
      radial-gradient(circle at 86% 18%, rgba(255,255,255,0.75) 0%, rgba(255,255,255,0) 24%),
      linear-gradient(180deg, #9AD8FF 0%, #C7EAFF 28%, #E4F5FF 64%, #CBEBFF 100%);
  }}

  /* Soft clouds */
  .cloud {{
    position: absolute;
    background: #FFFFFF;
    border-radius: 999px;
    opacity: 0.72;
    pointer-events: none;
    z-index: 0;
  }}
  .cloud::before, .cloud::after {{
    content: '';
    position: absolute;
    background: #FFFFFF;
    border-radius: 50%;
  }}
  .c1 {{ width: {130*s:.1f}px; height: {38*s:.1f}px; top: {52*s:.1f}px; left: {-18*s:.1f}px; }}
  .c1::before {{ width: {56*s:.1f}px; height: {56*s:.1f}px; top: {-26*s:.1f}px; left: {22*s:.1f}px; }}
  .c1::after {{ width: {44*s:.1f}px; height: {44*s:.1f}px; top: {-18*s:.1f}px; left: {66*s:.1f}px; }}
  .c2 {{ width: {145*s:.1f}px; height: {42*s:.1f}px; top: {46*s:.1f}px; right: {-22*s:.1f}px; }}
  .c2::before {{ width: {58*s:.1f}px; height: {58*s:.1f}px; top: {-26*s:.1f}px; left: {28*s:.1f}px; }}
  .c2::after {{ width: {48*s:.1f}px; height: {48*s:.1f}px; top: {-20*s:.1f}px; left: {76*s:.1f}px; }}

  /* Rolling grass hills behind mascots & bottom corners */
  .hill-left {{
    position: absolute;
    top: {194*s:.1f}px;
    left: {-95*s:.1f}px;
    width: {360*s:.1f}px;
    height: {180*s:.1f}px;
    border-radius: 50%;
    background: linear-gradient(180deg, #84CC16 0%, #22C55E 100%);
    z-index: 1;
  }}
  .hill-right {{
    position: absolute;
    top: {194*s:.1f}px;
    right: {-95*s:.1f}px;
    width: {360*s:.1f}px;
    height: {180*s:.1f}px;
    border-radius: 50%;
    background: linear-gradient(180deg, #84CC16 0%, #22C55E 100%);
    z-index: 1;
  }}
  .white-arch {{
    position: absolute;
    top: {228*s:.1f}px;
    left: -10%;
    width: 120%;
    bottom: {-100*s:.1f}px;
    border-radius: 50% 50% 0 0 / {56*s:.1f}px {56*s:.1f}px 0 0;
    background: linear-gradient(180deg, #EAF7FF 0%, #D9F1FF 100%);
    border-top: {4*s:.1f}px solid #FFFFFF;
    z-index: 2;
  }}
  .bush-bl, .bush-br {{
    position: absolute;
    bottom: {-36*s:.1f}px;
    width: {205*s:.1f}px;
    height: {106*s:.1f}px;
    border-radius: 50%;
    background: linear-gradient(180deg, #65A30D 0%, #16A34A 100%);
    z-index: 3;
    pointer-events: none;
  }}
  .bush-bl {{ left: {-66*s:.1f}px; }}
  .bush-br {{ right: {-66*s:.1f}px; }}
  .bush-bl2, .bush-br2 {{
    position: absolute;
    bottom: {-44*s:.1f}px;
    width: {140*s:.1f}px;
    height: {86*s:.1f}px;
    border-radius: 50%;
    background: #84CC16;
    z-index: 3;
    opacity: 0.92;
  }}
  .bush-bl2 {{ left: {38*s:.1f}px; }}
  .bush-br2 {{ right: {38*s:.1f}px; }}

  /* Hero section */
  .hero {{
    position: relative;
    z-index: 5;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding-top: {6*s:.1f}px;
    height: {246*s:.1f}px;
  }}

  .ay-pill {{
    background: #0D2B6B;
    color: #FACC15;
    font-size: {14*s:.1f}px;
    font-weight: 800;
    letter-spacing: 0.10em;
    text-transform: uppercase;
    padding: {5*s:.1f}px {18*s:.1f}px;
    border-radius: 999px;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(13,43,107,0.18);
    margin-bottom: {6*s:.1f}px;
  }}

  .logo-glow {{
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: {4*s:.1f}px {24*s:.1f}px {2*s:.1f}px;
  }}
  .logo-glow::before {{
    content: '';
    position: absolute;
    inset: {-6*s:.1f}px {-18*s:.1f}px {2*s:.1f}px;
    background: radial-gradient(ellipse at center, rgba(255,255,255,0.96) 0%, rgba(255,255,255,0.78) 58%, rgba(255,255,255,0) 78%);
    z-index: -1;
    border-radius: 50%;
  }}
  .logo-img {{
    width: {415*s:.1f}px;
    height: auto;
    display: block;
    filter: drop-shadow(0 {3*s:.1f}px {6*s:.1f}px rgba(13,43,107,0.12));
  }}
  .brand-sub {{
    margin-top: {4*s:.1f}px;
    background: #0D2B6B;
    color: #FFFFFF;
    font-size: {16*s:.1f}px;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: {5*s:.1f}px {20*s:.1f}px;
    border-radius: 999px;
    border: {2*s:.1f}px solid #FFFFFF;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(13,43,107,0.16);
  }}
  .brand-sub span {{ color: #FACC15; }}

  /* Official Boy & Girl mascots flanking hero */
  .mascot-boy {{
    position: absolute;
    left: {4*s:.1f}px;
    bottom: {-8*s:.1f}px;
    width: {218*s:.1f}px;
    height: auto;
    z-index: 6;
    filter: drop-shadow(0 {8*s:.1f}px {12*s:.1f}px rgba(13,43,107,0.22));
  }}
  .mascot-girl {{
    position: absolute;
    right: {2*s:.1f}px;
    bottom: {-10*s:.1f}px;
    width: {222*s:.1f}px;
    height: auto;
    z-index: 6;
    filter: drop-shadow(0 {8*s:.1f}px {12*s:.1f}px rgba(13,43,107,0.22));
  }}

  /* Little sunburst sparkles near logo */
  .spark {{
    position: absolute;
    width: {6*s:.1f}px;
    height: {18*s:.1f}px;
    border-radius: 99px;
    background: #FACC15;
    z-index: 5;
  }}
  .sp1 {{ top: {56*s:.1f}px; left: {228*s:.1f}px; transform: rotate(-38deg); }}
  .sp2 {{ top: {84*s:.1f}px; left: {214*s:.1f}px; transform: rotate(-68deg); height: {14*s:.1f}px; background: #F97316; }}
  .sp3 {{ top: {56*s:.1f}px; right: {228*s:.1f}px; transform: rotate(38deg); }}
  .sp4 {{ top: {84*s:.1f}px; right: {214*s:.1f}px; transform: rotate(68deg); height: {14*s:.1f}px; background: #F97316; }}

  /* Main Banner: ANNUAL FEE STRUCTURE */
  .banner-wrap {{
    position: relative;
    z-index: 8;
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-top: {-16*s:.1f}px;
  }}
  .fee-banner {{
    position: relative;
    background: linear-gradient(180deg, #FFE047 0%, #FACC15 100%);
    border: {3.5*s:.1f}px solid #FFFFFF;
    border-radius: 999px;
    padding: {11*s:.1f}px {48*s:.1f}px;
    box-shadow:
      0 {8*s:.1f}px {18*s:.1f}px rgba(13,43,107,0.16),
      0 {4*s:.1f}px 0 #EAB308;
  }}
  .fee-banner::after {{
    content: '';
    position: absolute;
    inset: {5*s:.1f}px {8*s:.1f}px;
    border: {2*s:.1f}px dashed rgba(13,43,107,0.45);
    border-radius: 999px;
    pointer-events: none;
  }}
  .fee-banner h1 {{
    font-size: {44*s:.1f}px;
    font-weight: 900;
    letter-spacing: -0.015em;
    color: #0D2B6B;
    line-height: 1;
    white-space: nowrap;
  }}

  /* Requested ONE-LINE Free Kit Highlight Ribbon */
  .free-kit-line {{
    margin-top: {11*s:.1f}px;
    display: inline-flex;
    align-items: center;
    gap: {10*s:.1f}px;
    background: linear-gradient(90deg, #EA580C 0%, #F97316 50%, #EA580C 100%);
    color: #FFFFFF;
    font-size: {22.5*s:.1f}px;
    font-weight: 800;
    letter-spacing: -0.01em;
    padding: {9*s:.1f}px {28*s:.1f}px;
    border-radius: 999px;
    border: {2.8*s:.1f}px solid #FFFFFF;
    box-shadow: 0 {6*s:.1f}px {14*s:.1f}px rgba(234,88,12,0.28);
    white-space: nowrap;
  }}
  .free-kit-line .star {{
    color: #FEF08A;
    font-size: {22*s:.1f}px;
    line-height: 1;
  }}
  .free-kit-line .hl {{
    color: #FEF08A;
    font-weight: 900;
    text-decoration: underline;
    text-decoration-thickness: {2.5*s:.1f}px;
    text-underline-offset: {3*s:.1f}px;
  }}

  /* Decorative rainbow & paper plane */
  .deco-rainbow {{
    position: absolute;
    left: {8*s:.1f}px;
    top: {306*s:.1f}px;
    width: {108*s:.1f}px;
    height: auto;
    z-index: 9;
    filter: drop-shadow(0 {4*s:.1f}px {6*s:.1f}px rgba(13,43,107,0.10));
  }}
  .deco-plane {{
    position: absolute;
    right: {8*s:.1f}px;
    top: {300*s:.1f}px;
    width: {116*s:.1f}px;
    height: auto;
    z-index: 9;
  }}

  /* Main white card 1: Class-Wise Fees + Instalment Table */
  .card {{
    position: relative;
    z-index: 7;
    background: #FFFFFF;
    border-radius: {30*s:.1f}px;
    border: {3*s:.1f}px solid #BAE6FD;
    box-shadow: 0 {10*s:.1f}px {24*s:.1f}px rgba(13,43,107,0.10);
    padding: {16*s:.1f}px {24*s:.1f}px {20*s:.1f}px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}

  .section-pill-navy {{
    background: #0D2B6B;
    color: #FFFFFF;
    font-size: {22*s:.1f}px;
    font-weight: 900;
    letter-spacing: 0.04em;
    padding: {8*s:.1f}px {34*s:.1f}px;
    border-radius: 999px;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(13,43,107,0.18);
    margin-bottom: {14*s:.1f}px;
  }}

  .fee-grid {{
    width: 100%;
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: {14*s:.1f}px;
    margin-bottom: {18*s:.1f}px;
  }}
  .fee-card {{
    position: relative;
    border-radius: {22*s:.1f}px;
    padding: {14*s:.1f}px {10*s:.1f}px {12*s:.1f}px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: {9*s:.1f}px;
    box-shadow: 0 {5*s:.1f}px {12*s:.1f}px rgba(13,43,107,0.06);
  }}
  .fee-card.pg {{ background: linear-gradient(180deg, #FCE7F3 0%, #FBCFE8 100%); border: {2.5*s:.1f}px solid #F472B6; }}
  .fee-card.nur {{ background: linear-gradient(180deg, #FEF9C3 0%, #FDE047 100%); border: {2.5*s:.1f}px solid #EAB308; }}
  .fee-card.jr {{ background: linear-gradient(180deg, #DCFCE7 0%, #BBF7D0 100%); border: {2.5*s:.1f}px solid #22C55E; }}
  .fee-card.sr {{ background: linear-gradient(180deg, #E0F2FE 0%, #BAE6FD 100%); border: {2.5*s:.1f}px solid #0EA5E9; }}

  .fee-card .cls-name {{
    font-size: {23*s:.1f}px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.02em;
    line-height: 1.05;
  }}
  .fee-card .price-pill {{
    width: 100%;
    background: #FFFFFF;
    border-radius: 999px;
    padding: {7*s:.1f}px {6*s:.1f}px;
    text-align: center;
    font-size: {29*s:.1f}px;
    font-weight: 900;
    color: #0D2B6B;
    font-variant-numeric: tabular-nums;
    letter-spacing: -0.02em;
    box-shadow: 0 {3*s:.1f}px {6*s:.1f}px rgba(13,43,107,0.08);
  }}

  /* Orange ribbon header for 3 Instalments */
  .ribbon-orange {{
    position: relative;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(180deg, #FB923C 0%, #F97316 100%);
    color: #FFFFFF;
    font-size: {21.5*s:.1f}px;
    font-weight: 900;
    letter-spacing: 0.04em;
    padding: {8*s:.1f}px {42*s:.1f}px;
    border-radius: {10*s:.1f}px;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(249,115,22,0.28);
    margin-bottom: {12*s:.1f}px;
  }}
  .ribbon-orange::before, .ribbon-orange::after {{
    content: '';
    position: absolute;
    top: 50%;
    width: {16*s:.1f}px;
    height: {28*s:.1f}px;
    background: #EA580C;
    transform: translateY(-50%);
    z-index: -1;
  }}
  .ribbon-orange::before {{
    left: {-8*s:.1f}px;
    clip-path: polygon(0 0, 100% 0, 100% 100%, 0 100%, 38% 50%);
  }}
  .ribbon-orange::after {{
    right: {-8*s:.1f}px;
    clip-path: polygon(0 0, 100% 0, 62% 50%, 100% 100%, 0 100%);
  }}

  /* Instalment Table */
  .inst-table-wrap {{
    width: 100%;
    border-radius: {18*s:.1f}px;
    overflow: hidden;
    border: {2.6*s:.1f}px solid #0D2B6B;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(13,43,107,0.08);
  }}
  table.inst {{
    width: 100%;
    border-collapse: collapse;
    font-variant-numeric: tabular-nums;
  }}
  table.inst thead th {{
    background: #0D2B6B;
    color: #FFFFFF;
    font-size: {19.5*s:.1f}px;
    font-weight: 800;
    padding: {11*s:.1f}px {8*s:.1f}px;
    text-align: center;
    letter-spacing: -0.01em;
    border-right: 1px solid rgba(255,255,255,0.18);
  }}
  table.inst thead th:first-child {{
    text-align: left;
    padding-left: {22*s:.1f}px;
    width: 24%;
  }}
  table.inst thead th:last-child {{ border-right: none; }}

  table.inst tbody td {{
    padding: {11*s:.1f}px {8*s:.1f}px;
    font-size: {22*s:.1f}px;
    font-weight: 700;
    color: #0D2B6B;
    text-align: center;
    border-top: 1.5px solid #CBD5E1;
    border-right: 1.5px solid #CBD5E1;
  }}
  table.inst tbody td:first-child {{
    text-align: left;
    padding-left: {22*s:.1f}px;
    font-weight: 800;
    font-size: {20*s:.1f}px;
  }}
  table.inst tbody td:last-child {{ border-right: none; }}
  table.inst tbody tr:nth-child(odd) {{ background: #FEFCE8; }}
  table.inst tbody tr:nth-child(even) {{ background: #FFFFFF; }}

  table.inst tfoot td {{
    background: linear-gradient(180deg, #FFE047 0%, #FACC15 100%);
    color: #0D2B6B;
    font-size: {24*s:.1f}px;
    font-weight: 900;
    padding: {12*s:.1f}px {8*s:.1f}px;
    text-align: center;
    border-top: {2.4*s:.1f}px solid #0D2B6B;
    border-right: 1.5px solid rgba(13,43,107,0.35);
  }}
  table.inst tfoot td:first-child {{
    text-align: left;
    padding-left: {22*s:.1f}px;
    letter-spacing: 0.05em;
  }}
  table.inst tfoot td:last-child {{ border-right: none; }}

  /* Card 2: What's Included */
  .card-inc {{
    position: relative;
    z-index: 7;
    background: #FFFFFF;
    border-radius: {30*s:.1f}px;
    border: {3*s:.1f}px solid #BAE6FD;
    box-shadow: 0 {10*s:.1f}px {24*s:.1f}px rgba(13,43,107,0.10);
    padding: {16*s:.1f}px {20*s:.1f}px {16*s:.1f}px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .inc-heading {{
    background: #FEF9C3;
    border: {2*s:.1f}px solid #FDE047;
    color: #0D2B6B;
    font-size: {21*s:.1f}px;
    font-weight: 900;
    letter-spacing: 0.02em;
    padding: {7*s:.1f}px {30*s:.1f}px;
    border-radius: 999px;
    margin-bottom: {14*s:.1f}px;
  }}

  .inc-grid {{
    width: 100%;
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: {8*s:.1f}px;
    margin-bottom: {14*s:.1f}px;
  }}
  .inc-item {{
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: {8*s:.1f}px;
  }}
  .inc-circle {{
    position: relative;
    width: {104*s:.1f}px;
    height: {104*s:.1f}px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 {-3*s:.1f}px 0 rgba(13,43,107,0.06);
  }}
  .ic1 {{ background: #E0F2FE; }}
  .ic2 {{ background: #FCE7F3; }}
  .ic3 {{ background: #FEF9C3; }}
  .ic4 {{ background: #DCFCE7; }}
  .ic5 {{ background: #F3E8FF; }}
  .ic6 {{ background: #E0F2FE; }}

  .inc-svg {{
    width: {74*s:.1f}px;
    height: {74*s:.1f}px;
    display: block;
  }}
  .free-badge {{
    position: absolute;
    top: {-6*s:.1f}px;
    right: {-8*s:.1f}px;
    background: #F97316;
    color: #FFFFFF;
    font-size: {11.5*s:.1f}px;
    font-weight: 900;
    letter-spacing: 0.04em;
    padding: {3*s:.1f}px {8*s:.1f}px;
    border-radius: 999px;
    border: {2*s:.1f}px solid #FFFFFF;
    box-shadow: 0 {3*s:.1f}px {6*s:.1f}px rgba(249,115,22,0.35);
    transform: rotate(10deg);
  }}
  .inc-label {{
    font-size: {15.5*s:.1f}px;
    font-weight: 800;
    color: #0D2B6B;
    line-height: 1.22;
    letter-spacing: -0.01em;
  }}

  .daycare-pill {{
    background: #0D2B6B;
    color: #FFFFFF;
    font-size: {19*s:.1f}px;
    font-weight: 800;
    padding: {9*s:.1f}px {34*s:.1f}px;
    border-radius: 999px;
    letter-spacing: 0.01em;
    box-shadow: 0 {4*s:.1f}px {10*s:.1f}px rgba(13,43,107,0.18);
  }}
  .daycare-pill span {{
    color: #FACC15;
  }}

  /* Slim modern contact strip + WhatsApp QR (Brand Rule Compliant) */
  .footer-strip {{
    position: relative;
    z-index: 8;
    background: rgba(255,255,255,0.96);
    border: {2.5*s:.1f}px solid #0D2B6B;
    border-radius: {20*s:.1f}px;
    padding: {10*s:.1f}px {16*s:.1f}px {10*s:.1f}px {18*s:.1f}px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: {14*s:.1f}px;
    box-shadow: 0 {6*s:.1f}px {16*s:.1f}px rgba(13,43,107,0.12);
  }}
  .footer-left {{
    display: flex;
    flex-direction: column;
    gap: {4*s:.1f}px;
    flex: 1;
    min-width: 0;
  }}
  .footer-top-row {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: {12*s:.1f}px;
  }}
  .phone-pill {{
    display: inline-flex;
    align-items: center;
    gap: {7*s:.1f}px;
    background: #0D2B6B;
    color: #FACC15;
    font-size: {20*s:.1f}px;
    font-weight: 900;
    padding: {5*s:.1f}px {15*s:.1f}px;
    border-radius: 999px;
    letter-spacing: 0.01em;
    font-variant-numeric: tabular-nums;
  }}
  .timings {{
    font-size: {14.5*s:.1f}px;
    font-weight: 700;
    color: #EA580C;
  }}
  .address-line {{
    font-size: {14.5*s:.1f}px;
    font-weight: 700;
    color: #1E293B;
    line-height: 1.25;
  }}
  .motto-line {{
    font-size: {13*s:.1f}px;
    font-weight: 800;
    color: #0EA5E9;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }}
  .footer-qr {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: {2*s:.1f}px;
    background: #FFFFFF;
    padding: {4*s:.1f}px;
    border-radius: {10*s:.1f}px;
    border: {1.8*s:.1f}px solid #CBD5E1;
    flex-shrink: 0;
  }}
  .footer-qr svg {{
    width: {68*s:.1f}px;
    height: {68*s:.1f}px;
    display: block;
  }}
  .footer-qr span {{
    font-size: {9.5*s:.1f}px;
    font-weight: 900;
    color: #16A34A;
    letter-spacing: 0.06em;
  }}
</style>
</head>
<body>
<div class="poster">
  <!-- Background decorative layers -->
  <div class="cloud c1"></div>
  <div class="cloud c2"></div>
  <div class="hill-left"></div>
  <div class="hill-right"></div>
  <div class="white-arch"></div>
  <div class="bush-bl"></div>
  <div class="bush-bl2"></div>
  <div class="bush-br"></div>
  <div class="bush-br2"></div>

  <div class="spark sp1"></div>
  <div class="spark sp2"></div>
  <div class="spark sp3"></div>
  <div class="spark sp4"></div>

  {RAINBOW_SVG}
  {PLANE_SVG}

  <!-- HERO: Official Logo + Mascots -->
  <div class="hero">
    <div class="ay-pill">Academic Year 2027–28</div>
    <div class="logo-glow">
      <img src="{logo_top_uri}" alt="Hugs and Giggles" class="logo-img"/>
      <div class="brand-sub">Pre-Primary School <span>&amp;</span> Day Care</div>
    </div>
    <img src="{boy_uri}" alt="Hugs and Giggles Boy Mascot" class="mascot-boy"/>
    <img src="{girl_uri}" alt="Hugs and Giggles Girl Mascot" class="mascot-girl"/>
  </div>

  <!-- TITLE + FREE KIT ONE-LINE NOTE -->
  <div class="banner-wrap">
    <div class="fee-banner">
      <h1>ANNUAL FEE STRUCTURE</h1>
    </div>
    <div class="free-kit-line">
      <span class="star">&#9733;</span>
      <span>This year, the <span class="hl">Admission Kit is FREE</span> from us!</span>
      <span class="star">&#9733;</span>
    </div>
  </div>

  <!-- CARD 1: CLASS-WISE FEES + 3 INSTALMENTS -->
  <div class="card">
    <div class="section-pill-navy">CLASS-WISE ANNUAL FEES</div>

    <div class="fee-grid">
      <div class="fee-card pg">
        <div class="cls-name">Playgroup</div>
        <div class="price-pill">&#8377;25,000</div>
      </div>
      <div class="fee-card nur">
        <div class="cls-name">Nursery</div>
        <div class="price-pill">&#8377;27,000</div>
      </div>
      <div class="fee-card jr">
        <div class="cls-name">Junior KG</div>
        <div class="price-pill">&#8377;28,000</div>
      </div>
      <div class="fee-card sr">
        <div class="cls-name">Senior KG</div>
        <div class="price-pill">&#8377;30,000</div>
      </div>
    </div>

    <div class="ribbon-orange">PAYMENT IN 3 INSTALMENTS</div>

    <div class="inst-table-wrap">
      <table class="inst">
        <thead>
          <tr>
            <th>Instalment</th>
            <th>Playgroup</th>
            <th>Nursery</th>
            <th>Junior KG</th>
            <th>Senior KG</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>1st Instalment</td>
            <td>&#8377;10,000</td>
            <td>&#8377;10,000</td>
            <td>&#8377;10,000</td>
            <td>&#8377;10,000</td>
          </tr>
          <tr>
            <td>2nd Instalment</td>
            <td>&#8377;8,000</td>
            <td>&#8377;8,000</td>
            <td>&#8377;8,000</td>
            <td>&#8377;8,000</td>
          </tr>
          <tr>
            <td>3rd Instalment</td>
            <td>&#8377;7,000</td>
            <td>&#8377;9,000</td>
            <td>&#8377;10,000</td>
            <td>&#8377;12,000</td>
          </tr>
        </tbody>
        <tfoot>
          <tr>
            <td>TOTAL</td>
            <td>&#8377;25,000</td>
            <td>&#8377;27,000</td>
            <td>&#8377;28,000</td>
            <td>&#8377;30,000</td>
          </tr>
        </tfoot>
      </table>
    </div>
  </div>

  <!-- CARD 2: WHAT'S INCLUDED -->
  <div class="card-inc">
    <div class="inc-heading">WHAT&#8217;S INCLUDED IN THE ANNUAL FEES?</div>

    <div class="inc-grid">
      <div class="inc-item">
        <div class="inc-circle ic1">{ICON_ID_CARD}</div>
        <div class="inc-label">Admission<br/>Fees</div>
      </div>
      <div class="inc-item">
        <div class="inc-circle ic2">
          <div class="free-badge">FREE</div>
          {ICON_GIFT_KIT}
        </div>
        <div class="inc-label">Admission<br/>Kit</div>
      </div>
      <div class="inc-item">
        <div class="inc-circle ic3">{ICON_UNIFORM}</div>
        <div class="inc-label">School<br/>Uniform</div>
      </div>
      <div class="inc-item">
        <div class="inc-circle ic4">{ICON_SCHOOL_BAG}</div>
        <div class="inc-label">School<br/>Bag</div>
      </div>
      <div class="inc-item">
        <div class="inc-circle ic5">{ICON_STATIONERY}</div>
        <div class="inc-label">Stationery</div>
      </div>
      <div class="inc-item">
        <div class="inc-circle ic6">{ICON_SCHOOL_BUS}</div>
        <div class="inc-label">Educational<br/>Field Trips</div>
      </div>
    </div>

    <div class="daycare-pill"><span>Day Care</span> charges will be applicable separately.</div>
  </div>

  <!-- COMPACT CONTACT STRIP WITH SCANNABLE WHATSAPP QR -->
  <div class="footer-strip">
    <div class="footer-left">
      <div class="footer-top-row">
        <div class="phone-pill">&#9742;&nbsp;+91 85117 41151</div>
        <div class="timings">School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
      </div>
      <div class="address-line">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
      <div class="motto-line">Play &bull; Learn &bull; Explore &bull; Grow &nbsp;&bull;&nbsp; <span style="text-transform:none;letter-spacing:0.01em;color:#0D2B6B;font-weight:700;">hugsandgigglesahmd@gmail.com</span></div>
    </div>
    <div class="footer-qr">
      {qr_svg}
      <span>WHATSAPP</span>
    </div>
  </div>
</div>
</body>
</html>"""


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 4000))
        ]).then(() => setTimeout(cb, 450));
        """
    )


def render_social_png(driver, port: int, filename: str, out_path: Path, w: int = 1080, h: int = 1350) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": False},
    )
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd(
        "Page.captureScreenshot",
        {
            "format": "png",
            "fromSurface": True,
            "clip": {"x": 0, "y": 0, "width": w, "height": h, "scale": 1},
        },
    )
    tmp = out_path.with_suffix(".tmp.png")
    tmp.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(tmp).convert("RGB").resize((w, h), Image.Resampling.LANCZOS)
    im.save(out_path, "PNG", optimize=True)
    tmp.unlink(missing_ok=True)


def render_a4_png(driver, port: int, filename: str, out_path: Path) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": 794, "height": 1123, "deviceScaleFactor": 4, "mobile": False},
    )
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd(
        "Page.captureScreenshot",
        {
            "format": "png",
            "fromSurface": True,
            "clip": {"x": 0, "y": 0, "width": CSS_A4_W, "height": CSS_A4_H, "scale": 1},
        },
    )
    tmp = out_path.with_suffix(".tmp.png")
    tmp.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(tmp).convert("RGB").resize((2480, 3508), Image.Resampling.LANCZOS)
    im.save(out_path, "PNG", optimize=True, dpi=(300, 300))
    tmp.unlink(missing_ok=True)


def render_a4_pdf(driver, port: int, filename: str, out_path: Path) -> None:
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    wait_for_fonts(driver)
    res = driver.execute_cdp_cmd(
        "Page.printToPDF",
        {
            "printBackground": True,
            "paperWidth": A4_W_IN,
            "paperHeight": A4_H_IN,
            "marginTop": 0,
            "marginBottom": 0,
            "marginLeft": 0,
            "marginRight": 0,
            "preferCSSPageSize": True,
        },
    )
    out_path.write_bytes(base64.b64decode(res["data"]))


def main() -> None:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")
    qr_svg = build_qr_svg(WA_URL, size=88, color="#0D2B6B")

    tmp_font = BASE_DIR / "_tmp_inter.ttf"
    if INTER_FONT_PATH.exists():
        shutil.copy2(INTER_FONT_PATH, tmp_font)

    tmp_social = BASE_DIR / "_tmp_fee_social.html"
    tmp_a4 = BASE_DIR / "_tmp_fee_a4.html"
    tmp_social.write_text(build_poster_html(logo_top_uri, boy_uri, girl_uri, qr_svg, mode="social"), encoding="utf-8")
    tmp_a4.write_text(build_poster_html(logo_top_uri, boy_uri, girl_uri, qr_svg, mode="a4"), encoding="utf-8")

    handler = partial(SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    opts = Options()
    opts.page_load_strategy = "eager"
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--hide-scrollbars")
    opts.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    driver = webdriver.Chrome(options=opts)

    try:
        social_png = BASE_DIR / "Hugs_and_Giggles_Annual_Fee_Structure_1080x1350.png"
        a4_png = BASE_DIR / "Hugs_and_Giggles_Annual_Fee_Structure_A4_300DPI.png"
        a4_pdf = BASE_DIR / "Hugs_and_Giggles_Annual_Fee_Structure_A4_PRINT.pdf"

        render_social_png(driver, port, tmp_social.name, social_png)
        render_a4_png(driver, port, tmp_a4.name, a4_png)
        render_a4_pdf(driver, port, tmp_a4.name, a4_pdf)

        print("Saved:", social_png.name, Image.open(social_png).size)
        print("Saved:", a4_png.name, Image.open(a4_png).size)
        print("Saved:", a4_pdf.name, a4_pdf.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in (tmp_social, tmp_a4, tmp_font):
            p.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
