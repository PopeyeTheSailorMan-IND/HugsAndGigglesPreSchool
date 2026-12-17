import base64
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
ASSETS_BANNER = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)
MAPS_URL = (
    "https://www.google.com/maps/search/?api=1&query="
    "Parthvi+Prime+Opp+Kasindra+Gate+Kasindra+Ahmedabad+382210"
)
IG_URL = "https://www.instagram.com/hugsandgiggleskasindra/"

# Exact A4 in mm and inches
A4_W_MM = 210.0
A4_H_MM = 297.0
BLEED_MM = 3.0
BLEED_W_MM = A4_W_MM + 2 * BLEED_MM  # 216 mm
BLEED_H_MM = A4_H_MM + 2 * BLEED_MM  # 303 mm

MM_TO_IN = 1.0 / 25.4
A4_W_IN = A4_W_MM * MM_TO_IN
A4_H_IN = A4_H_MM * MM_TO_IN
BLEED_W_IN = BLEED_W_MM * MM_TO_IN
BLEED_H_IN = BLEED_H_MM * MM_TO_IN

# 300 DPI A4: 2480 x 3508 px (210mm x 297mm = 793.70 x 1122.52 CSS px @ 96 DPI)
CSS_A4_W = 793.7008
CSS_A4_H = 1122.5197
PNG_VIEW_W = 794
PNG_VIEW_H = 1123
PNG_OUT_W = 2480
PNG_OUT_H = 3508

FONTS_LINK = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet">
"""


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size: int = 86, color: str = "#0D2B6B") -> str:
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


PAMPHLET_V2_CSS = """
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  a {
    color: inherit;
    text-decoration: none;
  }

  .sheet-canvas {
    position: relative;
    width: 210mm;
    height: 297mm;
    background: #F8FAFC;
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
    color: #0F172A;
    overflow: hidden;
  }

  .sheet-canvas.with-bleed {
    width: 216mm;
    height: 303mm;
    padding: 3mm;
  }

  /* Full-bleed sky hero backdrop */
  .sky-backdrop {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 118mm;
    background: linear-gradient(180deg, #DDF2FF 0%, #EFF9FF 55%, #FFFDF4 100%);
    z-index: 0;
  }
  .sheet-canvas.with-bleed .sky-backdrop {
    height: 121mm;
  }

  /* Decorative soft clouds & sun in sky */
  .sky-sun {
    position: absolute;
    top: 8mm;
    right: 14mm;
    width: 22mm;
    height: 22mm;
    border-radius: 50%;
    background: radial-gradient(circle, #FDE047 0%, #FACC15 62%, rgba(250, 204, 21, 0) 74%);
    z-index: 1;
  }
  .sheet-canvas.with-bleed .sky-sun {
    top: 11mm;
    right: 17mm;
  }

  .meadow-wave {
    position: absolute;
    top: 93mm;
    left: 0;
    right: 0;
    width: 100%;
    height: 30mm;
    z-index: 1;
  }
  .sheet-canvas.with-bleed .meadow-wave {
    top: 96mm;
  }

  .footer-navy-bg {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 52mm;
    background: linear-gradient(135deg, #091F4F 0%, #0D2B6B 55%, #163C8C 100%);
    z-index: 0;
  }
  .sheet-canvas.with-bleed .footer-navy-bg {
    height: 55mm;
  }

  .footer-ribbon {
    position: absolute;
    bottom: 52mm;
    left: 0;
    right: 0;
    height: 2.3mm;
    background: linear-gradient(90deg, #FACC15 0%, #F97316 38%, #16A34A 70%, #0EA5E9 100%);
    z-index: 4;
  }
  .sheet-canvas.with-bleed .footer-ribbon {
    bottom: 55mm;
  }

  .top-rainbow {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3.2mm;
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    z-index: 5;
  }
  .sheet-canvas.with-bleed .top-rainbow {
    height: 6.2mm;
  }

  .trim-area {
    position: relative;
    width: 210mm;
    height: 297mm;
    display: flex;
    flex-direction: column;
    z-index: 3;
    padding-top: 4mm;
  }

  /* 1. TRANSPARENT LOGO + BIG PRE-PRIMARY SCHOOL HEADER */
  .v2-header {
    padding: 2.5mm 10mm 0 10mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .v2-top-badges {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1mm;
  }

  .pill-ay {
    background: #0D2B6B;
    color: #FACC15;
    font-size: 8.6pt;
    font-weight: 800;
    letter-spacing: 0.7px;
    padding: 1.4mm 4mm;
    border-radius: 99px;
    text-transform: uppercase;
    box-shadow: 0 1mm 2.5mm rgba(13, 43, 107, 0.16);
  }

  .pill-motto {
    background: rgba(255, 255, 255, 0.88);
    border: 0.4mm solid #BAE6FD;
    color: #0D2B6B;
    font-size: 8.6pt;
    font-weight: 800;
    padding: 1.3mm 3.8mm;
    border-radius: 99px;
    display: inline-flex;
    align-items: center;
    gap: 1.8mm;
  }
  .m-dot {
    width: 1.5mm;
    height: 1.5mm;
    border-radius: 50%;
    display: inline-block;
  }

  /* Transparent logo lockup — ZERO border, ZERO white box */
  .v2-logo-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    margin-top: -0.5mm;
  }
  .v2-logo-img {
    width: 72mm;
    height: auto;
    display: block;
    filter: drop-shadow(0 1.2mm 2.4mm rgba(13, 43, 107, 0.10));
  }

  /* 2. BIG HIGHLIGHTED PRE-PRIMARY SCHOOL & DAY CARE + ADMISSION OPEN + SCENE */
  .v2-hero {
    position: relative;
    padding: 2mm 8mm 0 8mm;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .v2-preprimary-banner {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(95deg, #0D2B6B 0%, #163C8C 65%, #0D2B6B 100%);
    border: 0.75mm solid #FACC15;
    border-radius: 99px;
    padding: 1.8mm 7mm;
    margin-bottom: 2.2mm;
    box-shadow: 0 2mm 5mm rgba(13, 43, 107, 0.24), 0 0 0 0.8mm rgba(250, 204, 21, 0.25);
  }
  .v2-preprimary-callout {
    font-size: 18pt;
    font-weight: 900;
    letter-spacing: 0.9px;
    color: #FFFFFF;
    text-transform: uppercase;
    line-height: 1.05;
    white-space: nowrap;
  }
  .v2-preprimary-callout span {
    color: #FACC15;
  }

  .v2-admission-title {
    font-size: 35pt;
    font-weight: 900;
    line-height: 0.96;
    letter-spacing: -0.8px;
    color: #0D2B6B;
    text-transform: uppercase;
    text-shadow: 0 1mm 0 #FFFFFF, 0 2mm 4mm rgba(13, 43, 107, 0.14);
  }
  .v2-admission-title span {
    color: #F97316;
  }

  .v2-sticker-row {
    margin-top: 2mm;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3mm;
  }
  .sticker-eb {
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    font-size: 8.8pt;
    font-weight: 800;
    padding: 1.5mm 4.2mm;
    border-radius: 99px;
    border: 0.45mm solid #FFFFFF;
    box-shadow: 0 1.4mm 3mm rgba(234, 88, 12, 0.28);
    transform: rotate(-1.2deg);
  }
  .sticker-kit {
    background: #FACC15;
    color: #0D2B6B;
    font-size: 8.8pt;
    font-weight: 900;
    padding: 1.5mm 4.2mm;
    border-radius: 99px;
    border: 0.45mm solid #FFFFFF;
    box-shadow: 0 1.4mm 3mm rgba(202, 138, 4, 0.25);
    transform: rotate(1.2deg);
  }

  /* Mascots + Playhouse Scene */
  .scene-row {
    width: 100%;
    padding: 0 4mm;
    margin-top: 1.5mm;
    display: grid;
    grid-template-columns: 44mm 1fr 44mm;
    align-items: end;
    height: 41mm;
  }
  .scene-boy, .scene-girl {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    height: 40mm;
  }
  .scene-boy img, .scene-girl img {
    max-height: 40mm;
    width: auto;
    object-fit: contain;
    filter: drop-shadow(0 2mm 3mm rgba(0, 0, 0, 0.22));
  }
  .scene-house {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    height: 40mm;
  }
  .scene-house img {
    max-height: 39.5mm;
    width: auto;
    object-fit: contain;
    filter: drop-shadow(0 2mm 3mm rgba(0, 0, 0, 0.20));
  }

  /* 3. INTERACTIVE CLASS FINDER ("FIND YOUR CHILD'S CLASS") */
  .finder-band {
    background: linear-gradient(180deg, #16A34A 0%, #15803D 100%);
    padding: 2.2mm 9mm 3.8mm 9mm;
    margin-top: -1mm;
    position: relative;
    z-index: 4;
    box-shadow: 0 2mm 5mm rgba(21, 128, 61, 0.18);
  }

  .finder-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 2.5mm;
    margin-bottom: 2.2mm;
  }
  .finder-title {
    background: #0D2B6B;
    color: #FACC15;
    font-size: 8.8pt;
    font-weight: 900;
    letter-spacing: 0.5px;
    padding: 1.1mm 3.4mm;
    border-radius: 99px;
    text-transform: uppercase;
    white-space: nowrap;
  }
  .finder-timings {
    color: #FFFFFF;
    font-size: 7.9pt;
    font-weight: 700;
    background: rgba(255, 255, 255, 0.16);
    border: 0.35mm solid rgba(255, 255, 255, 0.35);
    padding: 1mm 3mm;
    border-radius: 99px;
    white-space: nowrap;
  }

  .finder-cards {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 2.5mm;
  }

  .f-card {
    border-radius: 3.8mm;
    padding: 2.5mm 1.8mm;
    text-align: center;
    color: #FFFFFF;
    border: 0.5mm solid rgba(255, 255, 255, 0.78);
    box-shadow: 0 1.4mm 3.2mm rgba(0, 0, 0, 0.16);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
  }
  .f-name {
    font-size: 10.4pt;
    font-weight: 900;
    line-height: 1.15;
  }
  .f-age {
    margin-top: 1.1mm;
    background: #FFFFFF;
    font-size: 8.2pt;
    font-weight: 900;
    padding: 0.7mm 2.5mm;
    border-radius: 99px;
  }
  .f-tag {
    margin-top: 1mm;
    font-size: 7.4pt;
    font-weight: 700;
    opacity: 0.96;
  }

  /* 4. INTERACTIVE PARENT QUICK-CHECKLIST GRID */
  .checklist-section {
    padding: 3.8mm 9mm 2.5mm 9mm;
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  .check-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 2.6mm;
  }
  .check-title {
    font-size: 11.4pt;
    font-weight: 900;
    color: #0D2B6B;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    display: flex;
    align-items: center;
    gap: 2mm;
  }
  .check-sub {
    font-size: 8.3pt;
    font-weight: 700;
    color: #EA580C;
    background: #FFF7ED;
    border: 0.4mm solid #FDBA74;
    padding: 0.9mm 3mm;
    border-radius: 99px;
  }

  .check-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.5mm 3.2mm;
    flex: 1;
  }

  .c-card {
    background: #FFFFFF;
    border-radius: 3.6mm;
    padding: 2.4mm 3.2mm;
    border: 0.45mm solid #E2E8F0;
    border-left: 1.6mm solid #0EA5E9;
    box-shadow: 0 1.2mm 3mm rgba(15, 23, 42, 0.04);
    display: flex;
    align-items: center;
    gap: 2.6mm;
  }

  .c-tick {
    width: 6.8mm;
    height: 6.8mm;
    border-radius: 2mm;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }

  .c-main {
    font-size: 9.2pt;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.2;
  }
  .c-desc {
    font-size: 7.8pt;
    font-weight: 500;
    color: #475569;
    line-height: 1.28;
    margin-top: 0.4mm;
  }

  /* 5. INTERACTIVE FOOTER (CALL + ADDRESS + 3 SCANNABLE/CLICKABLE QR CARDS) */
  .v2-footer {
    height: 52mm;
    padding: 3mm 8.5mm 2.8mm 8.5mm;
    color: #FFFFFF;
    display: grid;
    grid-template-columns: 0.96fr 1.04fr;
    align-items: center;
    gap: 3.5mm;
    margin-top: auto;
  }

  .v2-foot-left {
    display: flex;
    flex-direction: column;
    gap: 2mm;
  }

  .v2-call-row {
    display: flex;
    align-items: center;
    gap: 2.2mm;
    flex-wrap: nowrap;
  }

  .v2-phone-btn {
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    font-size: 11.4pt;
    font-weight: 900;
    padding: 1.4mm 3.2mm;
    border-radius: 2.6mm;
    display: inline-flex;
    align-items: center;
    gap: 1.5mm;
    white-space: nowrap;
    box-shadow: 0 1.4mm 3.5mm rgba(0, 0, 0, 0.25);
  }

  .v2-call-hint {
    font-size: 7.4pt;
    font-weight: 800;
    color: #FACC15;
    text-transform: uppercase;
    letter-spacing: 0.2px;
    white-space: nowrap;
  }

  .v2-addr {
    font-size: 8.3pt;
    font-weight: 700;
    color: #F1F5F9;
    line-height: 1.35;
    display: flex;
    align-items: flex-start;
    gap: 1.6mm;
  }

  .v2-meta {
    font-size: 7.6pt;
    font-weight: 600;
    color: #CBD5E1;
    display: flex;
    flex-wrap: wrap;
    gap: 2.5mm;
  }

  .v2-qr-strip {
    display: flex;
    flex-direction: column;
    gap: 1.4mm;
  }
  .qr-strip-title {
    text-align: center;
    font-size: 7.6pt;
    font-weight: 900;
    color: #FACC15;
    letter-spacing: 0.6px;
    text-transform: uppercase;
  }
  .qr-three {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2.4mm;
  }
  .qr-mini-card {
    background: #FFFFFF;
    border-radius: 3mm;
    padding: 1.7mm 1.5mm 1.5mm 1.5mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1.1mm;
    box-shadow: 0 1.4mm 3.5mm rgba(0, 0, 0, 0.28);
  }
  .qr-pill {
    width: 100%;
    text-align: center;
    font-size: 6.8pt;
    font-weight: 900;
    color: #FFFFFF;
    padding: 0.7mm 0.8mm;
    border-radius: 99px;
    text-transform: uppercase;
    letter-spacing: 0.2px;
  }
  .qr-sub {
    font-size: 6.2pt;
    font-weight: 700;
    color: #475569;
  }

  .crop-marks {
    position: absolute;
    inset: 0;
    width: 216mm;
    height: 303mm;
    pointer-events: none;
    z-index: 10;
  }
"""


def build_pamphlet_v2_html(
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    boy_uri: str,
    girl_uri: str,
    house_uri: str,
    qr_wa: str,
    qr_maps: str,
    qr_ig: str,
    with_bleed: bool = False,
) -> str:
    bleed_cls = " with-bleed" if with_bleed else ""
    crop_svg = ""
    if with_bleed:
        crop_svg = """
        <svg class="crop-marks" viewBox="0 0 216 303" xmlns="http://www.w3.org/2000/svg">
          <g stroke="#000000" stroke-width="0.25">
            <line x1="3" y1="0" x2="3" y2="2.2"/><line x1="0" y1="3" x2="2.2" y2="3"/>
            <line x1="213" y1="0" x2="213" y2="2.2"/><line x1="213.8" y1="3" x2="216" y2="3"/>
            <line x1="3" y1="300.8" x2="3" y2="303"/><line x1="0" y1="300" x2="2.2" y2="300"/>
            <line x1="213" y1="300.8" x2="213" y2="303"/><line x1="213.8" y1="300" x2="216" y2="300"/>
          </g>
        </svg>
        """

    return f"""
    <div class="sheet-canvas{bleed_cls}">
      <div class="sky-backdrop"></div>
      <div class="sky-sun"></div>

      <!-- Curved Grass Meadow Wave -->
      <svg class="meadow-wave" viewBox="0 0 1000 120" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M0,45 Q260,5 520,38 T1000,25 L1000,120 L0,120 Z" fill="#22C55E"/>
        <path d="M0,62 Q300,25 600,52 T1000,45 L1000,120 L0,120 Z" fill="#16A34A"/>
      </svg>

      <div class="footer-navy-bg"></div>
      <div class="footer-ribbon"></div>

      <div class="top-rainbow">
        <div style="background:#0D2B6B;"></div>
        <div style="background:#0EA5E9;"></div>
        <div style="background:#16A34A;"></div>
        <div style="background:#FACC15;"></div>
        <div style="background:#F97316;"></div>
      </div>

      {crop_svg}

      <div class="trim-area">
        <!-- 1. TOP BAR + TRANSPARENT LOGO (NO BORDER) -->
        <header class="v2-header">
          <div class="v2-top-badges">
            <div class="pill-ay">Academic Year 2027–28</div>
            <div class="pill-motto">
              <span>Play</span><i class="m-dot" style="background:#F97316;"></i>
              <span>Learn</span><i class="m-dot" style="background:#16A34A;"></i>
              <span>Explore</span><i class="m-dot" style="background:#0EA5E9;"></i>
              <span>Grow</span>
            </div>
          </div>

          <div class="v2-logo-wrap">
            <img class="v2-logo-img" src="{logo_top_uri}" alt="Hugs and Giggles"/>
          </div>
        </header>

        <!-- 2. HERO: BIG HIGHLIGHTED PRE-PRIMARY SCHOOL & DAY CARE + ADMISSION OPEN + SCENE -->
        <section class="v2-hero">
          <div class="v2-preprimary-banner">
            <div class="v2-preprimary-callout">PRE-PRIMARY SCHOOL <span>&amp; DAY CARE</span></div>
          </div>
          <h1 class="v2-admission-title">ADMISSION <span>OPEN</span></h1>

          <div class="v2-sticker-row">
            <div class="sticker-eb">★ Early-Bird Offer Available</div>
            <div class="sticker-kit">★ Free Admission Kit</div>
          </div>

          <div class="scene-row">
            <div class="scene-boy">
              <img src="{boy_uri}" alt="Hugs and Giggles Boy"/>
            </div>
            <div class="scene-house">
              <img src="{house_uri}" alt="Playhouse"/>
            </div>
            <div class="scene-girl">
              <img src="{girl_uri}" alt="Hugs and Giggles Girl"/>
            </div>
          </div>
        </section>

        <!-- 3. INTERACTIVE CLASS FINDER -->
        <section class="finder-band">
          <div class="finder-head">
            <div class="finder-title">Find Your Child's Class • Our Programmes</div>
            <div class="finder-timings">School: 8:30 AM – 12:30 PM &nbsp;|&nbsp; Day Care: 8:30 AM – 6:30 PM</div>
          </div>

          <div class="finder-cards">
            <div class="f-card" style="background:linear-gradient(155deg,#F59E0B,#D97706);">
              <div class="f-name">Playgroup</div>
              <div class="f-age" style="color:#B45309;">2 – 3 Yrs</div>
              <div class="f-tag">Sensory Play</div>
            </div>

            <div class="f-card" style="background:linear-gradient(155deg,#0EA5E9,#0284C7);">
              <div class="f-name">Nursery</div>
              <div class="f-age" style="color:#0369A1;">3 – 4 Yrs</div>
              <div class="f-tag">Phonics &amp; Joy</div>
            </div>

            <div class="f-card" style="background:linear-gradient(155deg,#22C55E,#15803D);">
              <div class="f-name">Junior KG</div>
              <div class="f-age" style="color:#15803D;">4 – 5 Yrs</div>
              <div class="f-tag">Explore &amp; Create</div>
            </div>

            <div class="f-card" style="background:linear-gradient(155deg,#1E40AF,#0D2B6B);">
              <div class="f-name">Senior KG</div>
              <div class="f-age" style="color:#0D2B6B;">5 – 6 Yrs</div>
              <div class="f-tag">School Ready</div>
            </div>

            <div class="f-card" style="background:linear-gradient(155deg,#F97316,#C2410C);">
              <div class="f-name">Day Care</div>
              <div class="f-age" style="color:#C2410C;">2+ Yrs</div>
              <div class="f-tag">Till 6:30 PM</div>
            </div>
          </div>
        </section>

        <!-- 4. INTERACTIVE PARENT CHECKLIST -->
        <section class="checklist-section">
          <div class="check-head">
            <h2 class="check-title">
              <span style="display:inline-block;width:2.2mm;height:5mm;border-radius:2mm;background:#F97316;"></span>
              Parent Quick-Checklist: Why Choose Us
            </h2>
            <div class="check-sub">Walk-ins Welcome • Opp. Kasindra Gate</div>
          </div>

          <div class="check-grid">
            <div class="c-card" style="border-left-color:#0EA5E9;">
              <div class="c-tick" style="background:#E0F2FE;color:#0284C7;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">24×7 CCTV &amp; Child-Safe 2nd Floor Campus</div>
                <div class="c-desc">Secure entry, child-safe interiors &amp; hygienic washrooms.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#F97316;">
              <div class="c-tick" style="background:#FFF7ED;color:#EA580C;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Play-Way Learning Method</div>
                <div class="c-desc">Joyful, stress-free discovery &amp; hands-on learning.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#0D2B6B;">
              <div class="c-tick" style="background:#EEF2FF;color:#0D2B6B;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Fully AC Classrooms</div>
                <div class="c-desc">Bright, cheerful &amp; comfortable rooms in all seasons.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#16A34A;">
              <div class="c-tick" style="background:#DCFCE7;color:#16A34A;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Phonics &amp; Early Communication</div>
                <div class="c-desc">Strong reading, speaking &amp; English foundation.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#16A34A;">
              <div class="c-tick" style="background:#DCFCE7;color:#16A34A;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Indoor Play Area &amp; Activity Zone</div>
                <div class="c-desc">Dedicated soft-play equipment &amp; creative corner.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#FACC15;">
              <div class="c-tick" style="background:#FEF9C3;color:#CA8A04;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Storytelling, Rhymes &amp; Social Skills</div>
                <div class="c-desc">Building confidence, manners &amp; stage comfort.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#F97316;">
              <div class="c-tick" style="background:#FFF7ED;color:#EA580C;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Transport / Van Facility Available</div>
                <div class="c-desc">Safe pick-up &amp; drop across nearby Kasindra areas.</div>
              </div>
            </div>

            <div class="c-card" style="border-left-color:#0EA5E9;">
              <div class="c-tick" style="background:#E0F2FE;color:#0284C7;">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
              </div>
              <div>
                <div class="c-main">Small Batch, Personal Attention &amp; Art</div>
                <div class="c-desc">Creative art, craft &amp; motor skills at every child's pace.</div>
              </div>
            </div>
          </div>
        </section>

        <!-- 5. FOOTER WITH 3 SCANNABLE + CLICKABLE QRs -->
        <footer class="v2-footer">
          <div class="v2-foot-left">
            <div class="v2-call-row">
              <a class="v2-phone-btn" href="tel:+918511741151">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
                </svg>
                <span>+91 85117 41151</span>
              </a>
              <div class="v2-call-hint">Enquire Now!</div>
            </div>

            <div class="v2-addr">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0;margin-top:1px;">
                <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>
              </svg>
              <span>Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</span>
            </div>

            <div class="v2-meta">
              <a href="mailto:hugsandgigglesahmd@gmail.com">✉ hugsandgigglesahmd@gmail.com</a>
              <a href="{IG_URL}">📷 @hugsandgiggleskasindra</a>
            </div>
          </div>

          <div class="v2-qr-strip">
            <div class="qr-strip-title">Scan or Tap Any QR to Connect</div>
            <div class="qr-three">
              <a class="qr-mini-card" href="{WA_URL}">
                {qr_wa}
                <div class="qr-pill" style="background:#16A34A;">WhatsApp</div>
                <div class="qr-sub">Chat Now</div>
              </a>

              <a class="qr-mini-card" href="{IG_URL}">
                {qr_ig}
                <div class="qr-pill" style="background:#F97316;">Instagram</div>
                <div class="qr-sub">Follow Us</div>
              </a>

              <a class="qr-mini-card" href="{MAPS_URL}">
                {qr_maps}
                <div class="qr-pill" style="background:#0EA5E9;">Google Map</div>
                <div class="qr-sub">Directions</div>
              </a>
            </div>
          </div>
        </footer>
      </div>
    </div>
    """


def build_html_doc(inner_html: str, page_w_mm: float, page_h_mm: float, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>{title}</title>
  {FONTS_LINK}
  <style>
    @page {{
      size: {page_w_mm}mm {page_h_mm}mm;
      margin: 0;
    }}
    html, body {{
      margin: 0;
      padding: 0;
      width: {page_w_mm}mm;
      height: {page_h_mm}mm;
      overflow: hidden;
      background: #F8FAFC;
    }}
    {PAMPHLET_V2_CSS}
  </style>
</head>
<body>
  {inner_html}
</body>
</html>"""


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 4000))
        ]).then(() => setTimeout(cb, 400));
        """
    )


def render_png(driver, port: int, filename: str, png_out: Path) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": PNG_VIEW_W, "height": PNG_VIEW_H, "deviceScaleFactor": 4, "mobile": False},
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
    png_out.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(png_out).convert("RGB").resize((PNG_OUT_W, PNG_OUT_H), Image.Resampling.LANCZOS)
    im.save(png_out, "PNG", optimize=True, dpi=(300, 300))


def render_pdf(driver, port: int, filename: str, pdf_out: Path, width_in: float, height_in: float) -> None:
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    wait_for_fonts(driver)
    res = driver.execute_cdp_cmd(
        "Page.printToPDF",
        {
            "printBackground": True,
            "paperWidth": width_in,
            "paperHeight": height_in,
            "marginTop": 0,
            "marginBottom": 0,
            "marginLeft": 0,
            "marginRight": 0,
            "preferCSSPageSize": True,
        },
    )
    pdf_out.write_bytes(base64.b64decode(res["data"]))


def main() -> None:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")
    house_uri = b64_uri(ASSETS_BOARD / "playhouse_slide.png")

    qr_wa = build_qr_svg(WA_URL, size=88, color="#0D2B6B")
    qr_maps = build_qr_svg(MAPS_URL, size=88, color="#0D2B6B")
    qr_ig = build_qr_svg(IG_URL, size=88, color="#0D2B6B")

    inner_exact = build_pamphlet_v2_html(
        logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, house_uri, qr_wa, qr_maps, qr_ig, with_bleed=False
    )
    inner_bleed = build_pamphlet_v2_html(
        logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, house_uri, qr_wa, qr_maps, qr_ig, with_bleed=True
    )

    tmp_files: list[Path] = []
    html_jobs = {
        "_tmp_v2_png.html": build_html_doc(inner_exact, A4_W_MM, A4_H_MM, "H&G School Pamphlet V2 300DPI"),
        "_tmp_v2_pdf_exact.html": build_html_doc(inner_exact, A4_W_MM, A4_H_MM, "H&G School Pamphlet V2 Print"),
        "_tmp_v2_pdf_bleed.html": build_html_doc(inner_bleed, BLEED_W_MM, BLEED_H_MM, "H&G School Pamphlet V2 Bleed"),
    }
    for fname, content in html_jobs.items():
        p = BASE_DIR / fname
        p.write_text(content, encoding="utf-8")
        tmp_files.append(p)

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
        png_out = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_V2_A4_300DPI.png"
        print_pdf = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_V2_A4_PRINT.pdf"
        bleed_pdf = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_V2_A4_PRINT_With_Bleed_CropMarks.pdf"

        render_png(driver, port, "_tmp_v2_png.html", png_out)
        render_pdf(driver, port, "_tmp_v2_pdf_exact.html", print_pdf, A4_W_IN, A4_H_IN)
        render_pdf(driver, port, "_tmp_v2_pdf_bleed.html", bleed_pdf, BLEED_W_IN, BLEED_H_IN)

        print("Saved:", png_out.name, Image.open(png_out).size)
        print("Saved:", print_pdf.name, print_pdf.stat().st_size, "bytes")
        print("Saved:", bleed_pdf.name, bleed_pdf.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
