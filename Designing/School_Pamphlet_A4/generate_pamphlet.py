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


def build_qr_svg(url: str, size: int = 120) -> str:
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
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.28:.2f}" height="{cell + 0.28:.2f}" fill="#0D2B6B"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


PAMPHLET_CSS = """
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  .sheet-canvas {
    position: relative;
    width: 210mm;
    height: 297mm;
    background: #FFFDF7;
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
    color: #0F172A;
    overflow: hidden;
  }

  .sheet-canvas.with-bleed {
    width: 216mm;
    height: 303mm;
    padding: 3mm;
    background: #FFFDF7;
  }

  /* Full-bleed decorative edge extensions when with-bleed is active */
  .bleed-bg-top {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 92mm;
    background: linear-gradient(155deg, #FEFCE8 0%, #FFF7ED 52%, #E0F2FE 100%);
    z-index: 0;
  }
  .sheet-canvas.with-bleed .bleed-bg-top {
    height: 95mm;
  }

  .bleed-bg-footer {
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 41mm;
    background: #0D2B6B;
    z-index: 0;
  }
  .sheet-canvas.with-bleed .bleed-bg-footer {
    height: 44mm;
  }

  .top-rainbow {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3.5mm;
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    z-index: 4;
  }
  .sheet-canvas.with-bleed .top-rainbow {
    height: 6.5mm;
  }

  .footer-orange-bar {
    position: absolute;
    bottom: 41mm;
    left: 0;
    right: 0;
    height: 2.2mm;
    background: linear-gradient(90deg, #FACC15 0%, #F97316 50%, #0EA5E9 100%);
    z-index: 4;
  }
  .sheet-canvas.with-bleed .footer-orange-bar {
    bottom: 44mm;
  }

  .trim-area {
    position: relative;
    width: 210mm;
    height: 297mm;
    display: flex;
    flex-direction: column;
    z-index: 3;
    padding-top: 3.5mm;
  }

  /* 1. TOP BRAND BAR */
  .brand-header {
    padding: 4.5mm 11mm 2mm 11mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6mm;
  }

  .logo-card {
    background: transparent;
    border-radius: 0;
    padding: 0;
    box-shadow: none;
    border: none;
    display: inline-flex;
    flex-direction: column;
    align-items: center;
  }
  .logo-main {
    width: 64mm;
    height: auto;
    display: block;
  }
  .logo-subs {
    display: flex;
    align-items: center;
    gap: 2.5mm;
    margin-top: 1.4mm;
  }
  .logo-sub1 {
    height: 6.2mm;
    width: auto;
    display: block;
  }
  .logo-sub2 {
    height: 6.2mm;
    width: auto;
    display: block;
  }

  .header-right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 2.2mm;
  }

  .ay-pill {
    background: #0D2B6B;
    color: #FACC15;
    font-size: 9.5pt;
    font-weight: 800;
    letter-spacing: 0.9px;
    padding: 1.8mm 4.6mm;
    border-radius: 99px;
    text-transform: uppercase;
    box-shadow: 0 1.2mm 3mm rgba(13, 43, 107, 0.18);
  }

  .motto-pill {
    display: inline-flex;
    align-items: center;
    gap: 2mm;
    background: #FFFFFF;
    border: 0.4mm solid #FDE68A;
    padding: 1.4mm 4mm;
    border-radius: 99px;
    font-size: 8.8pt;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: 0.3px;
  }
  .motto-dot {
    width: 1.6mm;
    height: 1.6mm;
    border-radius: 50%;
    display: inline-block;
  }

  /* 2. HERO BANNER WITH MASCOTS + ADMISSION OPEN + OFFERS */
  .hero-section {
    position: relative;
    margin: 1mm 10mm 0 10mm;
    background: linear-gradient(125deg, #0D2B6B 0%, #153E90 62%, #0EA5E9 100%);
    border-radius: 6.5mm;
    padding: 5mm 6mm 5.8mm 6mm;
    color: #FFFFFF;
    display: grid;
    grid-template-columns: 34mm 1fr 34mm;
    align-items: center;
    gap: 2mm;
    box-shadow: 0 3.5mm 9mm rgba(13, 43, 107, 0.22);
    overflow: hidden;
  }

  .hero-bg-circle1 {
    position: absolute;
    width: 65mm;
    height: 65mm;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(250, 204, 21, 0.22) 0%, rgba(250, 204, 21, 0) 70%);
    top: -18mm;
    left: 50%;
    transform: translateX(-50%);
    pointer-events: none;
  }
  .hero-bg-circle2 {
    position: absolute;
    width: 45mm;
    height: 45mm;
    border-radius: 50%;
    background: rgba(255, 255, 255, 0.06);
    bottom: -15mm;
    right: -10mm;
    pointer-events: none;
  }

  .mascot-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 45mm;
    z-index: 2;
  }
  .mascot-img {
    max-height: 45mm;
    width: auto;
    object-fit: contain;
    filter: drop-shadow(0 2mm 3mm rgba(0, 0, 0, 0.25));
  }

  .hero-center {
    text-align: center;
    z-index: 2;
    display: flex;
    flex-direction: column;
    align-items: center;
  }

  .hero-kicker {
    font-size: 12pt;
    font-weight: 800;
    letter-spacing: 1.2px;
    text-transform: uppercase;
    color: #BAE6FD;
    margin-bottom: 1.4mm;
  }

  .hero-title {
    font-size: 30.5pt;
    font-weight: 900;
    line-height: 0.96;
    letter-spacing: -0.6px;
    color: #FFFFFF;
    text-transform: uppercase;
    text-shadow: 0 1mm 2.5mm rgba(0, 0, 0, 0.25);
  }
  .hero-title span {
    color: #FACC15;
  }

  .hero-sub {
    margin-top: 2mm;
    font-size: 9.5pt;
    font-weight: 600;
    color: #F1F5F9;
  }

  .offer-row {
    margin-top: 3.2mm;
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 2.8mm;
  }

  .offer-badge-eb {
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%);
    color: #FFFFFF;
    border: 0.5mm solid #FED7AA;
    font-size: 8.9pt;
    font-weight: 800;
    padding: 1.8mm 4.2mm;
    border-radius: 3mm;
    letter-spacing: 0.2px;
    box-shadow: 0 1.5mm 3mm rgba(0, 0, 0, 0.20);
    transform: rotate(-1deg);
  }

  .offer-badge-kit {
    background: #FACC15;
    color: #0D2B6B;
    border: 0.5mm solid #FEF08A;
    font-size: 8.9pt;
    font-weight: 900;
    padding: 1.8mm 4.2mm;
    border-radius: 3mm;
    letter-spacing: 0.2px;
    box-shadow: 0 1.5mm 3mm rgba(0, 0, 0, 0.18);
    transform: rotate(1deg);
  }

  /* 3. PROGRAMS & AGE BRACKETS */
  .section-block {
    margin: 4.5mm 10mm 0 10mm;
  }

  .section-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 2.5mm;
  }

  .section-title {
    font-size: 11.5pt;
    font-weight: 900;
    color: #0D2B6B;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    display: flex;
    align-items: center;
    gap: 2mm;
  }
  .section-accent {
    width: 2.2mm;
    height: 5.2mm;
    border-radius: 2mm;
    display: inline-block;
  }

  .timing-tag {
    background: #FFF7ED;
    border: 0.4mm solid #FDBA74;
    color: #C2410C;
    font-size: 8.4pt;
    font-weight: 800;
    padding: 1.1mm 3.2mm;
    border-radius: 99px;
  }

  .programs-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 3mm;
  }

  .prog-card {
    background: #FFFFFF;
    border-radius: 4mm;
    padding: 3.8mm 2.5mm 3.6mm 2.5mm;
    text-align: center;
    border: 0.45mm solid #E2E8F0;
    box-shadow: 0 1.5mm 4mm rgba(15, 23, 42, 0.05);
    position: relative;
    overflow: hidden;
  }
  .prog-top-bar {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 1.8mm;
  }
  .prog-name {
    margin-top: 1.2mm;
    font-size: 11.4pt;
    font-weight: 900;
    color: #0D2B6B;
  }
  .prog-age {
    margin-top: 1.4mm;
    display: inline-block;
    font-size: 8.8pt;
    font-weight: 800;
    padding: 1mm 3.2mm;
    border-radius: 99px;
  }

  /* 4. DAY CARE HIGHLIGHT STRIP */
  .daycare-banner {
    margin: 4mm 10mm 0 10mm;
    background: linear-gradient(95deg, #ECFDF5 0%, #F0FDF4 65%, #FEFCE8 100%);
    border: 0.55mm solid #86EFAC;
    border-left: 2.4mm solid #16A34A;
    border-radius: 4.5mm;
    padding: 3.8mm 5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4mm;
    box-shadow: 0 1.5mm 4mm rgba(22, 163, 74, 0.08);
  }

  .dc-left {
    display: flex;
    align-items: center;
    gap: 3.8mm;
  }
  .dc-icon-box {
    width: 11.5mm;
    height: 11.5mm;
    border-radius: 3.2mm;
    background: #16A34A;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .dc-title {
    font-size: 11.6pt;
    font-weight: 900;
    color: #14532D;
  }
  .dc-desc {
    font-size: 8.8pt;
    font-weight: 600;
    color: #166534;
    margin-top: 0.6mm;
    line-height: 1.35;
  }
  .dc-pills {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 1.4mm;
    flex-shrink: 0;
  }
  .dc-pill-age {
    background: #16A34A;
    color: #FFFFFF;
    font-size: 8.5pt;
    font-weight: 800;
    padding: 1mm 3.4mm;
    border-radius: 99px;
  }
  .dc-pill-time {
    background: #FFFFFF;
    border: 0.45mm solid #4ADE80;
    color: #14532D;
    font-size: 8.7pt;
    font-weight: 800;
    padding: 1mm 3.4mm;
    border-radius: 99px;
  }

  /* 5. TWO-COLUMN FEATURES: CAMPUS FACILITIES & LEARNING HIGHLIGHTS */
  .two-col-section {
    margin: 4.5mm 10mm 0 10mm;
    display: grid;
    grid-template-columns: 1.08fr 0.92fr;
    gap: 4.2mm;
    flex: 1;
  }

  .feature-box {
    background: #FFFFFF;
    border-radius: 5mm;
    padding: 4.5mm 5mm 5mm 5mm;
    border: 0.45mm solid #E2E8F0;
    box-shadow: 0 2mm 5mm rgba(15, 23, 42, 0.04);
    display: flex;
    flex-direction: column;
  }

  .feature-box.facilities {
    border-top: 1.6mm solid #0EA5E9;
  }
  .feature-box.learning {
    border-top: 1.6mm solid #F97316;
    background: linear-gradient(180deg, #FFFFFF 0%, #FFFBF5 100%);
  }

  .box-title {
    font-size: 11pt;
    font-weight: 900;
    color: #0D2B6B;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    margin-bottom: 3.5mm;
    display: flex;
    align-items: center;
    gap: 2mm;
  }

  .feat-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    flex: 1;
    gap: 2.8mm;
  }

  .feat-item {
    display: flex;
    align-items: flex-start;
    gap: 2.8mm;
  }

  .feat-icon {
    width: 7mm;
    height: 7mm;
    border-radius: 2mm;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 0.2mm;
  }

  .feat-text-main {
    font-size: 9.8pt;
    font-weight: 800;
    color: #0F172A;
    line-height: 1.25;
  }
  .feat-text-sub {
    font-size: 8.3pt;
    font-weight: 500;
    color: #475569;
    line-height: 1.35;
    margin-top: 0.6mm;
  }

  /* 6. PRE-FOOTER TRUST & CALLOUT STRIP */
  .visit-callout {
    margin: 4mm 10mm 3.8mm 10mm;
    background: #FEFCE8;
    border: 0.5mm dashed #F59E0B;
    border-radius: 4mm;
    padding: 2.6mm 4.5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 3mm;
  }
  .visit-left {
    font-size: 8.9pt;
    font-weight: 800;
    color: #0D2B6B;
  }
  .visit-left span {
    color: #EA580C;
  }
  .visit-right {
    font-size: 8.3pt;
    font-weight: 700;
    color: #92400E;
    background: #FEF3C7;
    padding: 1.1mm 3mm;
    border-radius: 99px;
    white-space: nowrap;
  }

  /* 7. FOOTER (41mm height) */
  .pamphlet-footer {
    height: 41mm;
    padding: 3.8mm 10mm 3.5mm 10mm;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 5mm;
    margin-top: auto;
  }

  .footer-info {
    display: flex;
    flex-direction: column;
    gap: 2mm;
    flex: 1;
  }

  .footer-phone-row {
    display: flex;
    align-items: center;
    gap: 3mm;
  }

  .phone-badge {
    background: #F97316;
    color: #FFFFFF;
    font-size: 13pt;
    font-weight: 900;
    padding: 1.5mm 4mm;
    border-radius: 2.5mm;
    display: inline-flex;
    align-items: center;
    gap: 2mm;
    letter-spacing: 0.3px;
    box-shadow: 0 1.2mm 3mm rgba(0, 0, 0, 0.22);
  }

  .call-label {
    font-size: 8.6pt;
    font-weight: 700;
    color: #FACC15;
    text-transform: uppercase;
    letter-spacing: 0.6px;
  }

  .footer-addr {
    font-size: 8.9pt;
    font-weight: 700;
    color: #F8FAFC;
    line-height: 1.38;
    display: flex;
    align-items: flex-start;
    gap: 2mm;
  }

  .footer-socials {
    display: flex;
    align-items: center;
    gap: 4.5mm;
    font-size: 8.1pt;
    font-weight: 600;
    color: #CBD5E1;
  }
  .footer-social-item {
    display: inline-flex;
    align-items: center;
    gap: 1.4mm;
  }

  .qr-card {
    background: #FFFFFF;
    border-radius: 3.5mm;
    padding: 2.2mm;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1mm;
    box-shadow: 0 1.5mm 4mm rgba(0, 0, 0, 0.25);
    flex-shrink: 0;
  }
  .qr-caption {
    font-size: 6.7pt;
    font-weight: 900;
    color: #0D2B6B;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }

  /* Bleed crop marks overlay */
  .crop-marks {
    position: absolute;
    inset: 0;
    width: 216mm;
    height: 303mm;
    pointer-events: none;
    z-index: 10;
  }
"""


def build_pamphlet_inner_html(
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    boy_uri: str,
    girl_uri: str,
    qr_svg: str,
    with_bleed: bool = False,
) -> str:
    bleed_cls = " with-bleed" if with_bleed else ""
    crop_svg = ""
    if with_bleed:
        # 216 x 303 mm canvas with 3 mm bleed -> trim at x=3, 213 and y=3, 300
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
      <div class="bleed-bg-top"></div>
      <div class="bleed-bg-footer"></div>

      <div class="top-rainbow">
        <div style="background:#0D2B6B;"></div>
        <div style="background:#0EA5E9;"></div>
        <div style="background:#16A34A;"></div>
        <div style="background:#FACC15;"></div>
        <div style="background:#F97316;"></div>
      </div>

      <div class="footer-orange-bar"></div>
      {crop_svg}

      <div class="trim-area">
        <!-- 1. TOP BRAND HEADER -->
        <header class="brand-header">
          <div class="logo-card">
            <img class="logo-main" src="{logo_top_uri}" alt="Hugs and Giggles"/>
            <div class="logo-subs">
              <img class="logo-sub1" src="{sub1_uri}" alt="Pre-Primary School"/>
              <img class="logo-sub2" src="{sub2_uri}" alt="Day Care Facility"/>
            </div>
          </div>

          <div class="header-right">
            <div class="ay-pill">Academic Year 2027–28</div>
            <div class="motto-pill">
              <span>Play</span><i class="motto-dot" style="background:#F97316;"></i>
              <span>Learn</span><i class="motto-dot" style="background:#16A34A;"></i>
              <span>Explore</span><i class="motto-dot" style="background:#0EA5E9;"></i>
              <span>Grow</span>
            </div>
          </div>
        </header>

        <!-- 2. HERO BANNER -->
        <section class="hero-section">
          <div class="hero-bg-circle1"></div>
          <div class="hero-bg-circle2"></div>

          <div class="mascot-wrap">
            <img class="mascot-img" src="{boy_uri}" alt="Hugs and Giggles Boy"/>
          </div>

          <div class="hero-center">
            <div class="hero-kicker">Pre-Primary School &amp; Day Care</div>
            <h1 class="hero-title">ADMISSION<br><span>OPEN</span></h1>
            <div class="hero-sub">Where Little Steps Grow Into Bright Futures!</div>

            <div class="offer-row">
              <div class="offer-badge-eb">★ Early-Bird Offer Available</div>
              <div class="offer-badge-kit">★ Free Admission Kit</div>
            </div>
          </div>

          <div class="mascot-wrap">
            <img class="mascot-img" src="{girl_uri}" alt="Hugs and Giggles Girl"/>
          </div>
        </section>

        <!-- 3. OUR PROGRAMS & AGE CRITERIA -->
        <section class="section-block">
          <div class="section-head">
            <h2 class="section-title">
              <span class="section-accent" style="background:#F97316;"></span>
              Our Pre-Primary Programs
            </h2>
            <div class="timing-tag">School Timings: 8:30 AM – 12:30 PM</div>
          </div>

          <div class="programs-grid">
            <div class="prog-card">
              <div class="prog-top-bar" style="background:#F97316;"></div>
              <div class="prog-name">Playgroup</div>
              <div class="prog-age" style="background:#FFF7ED; color:#C2410C;">2 – 3 Years</div>
            </div>

            <div class="prog-card">
              <div class="prog-top-bar" style="background:#0EA5E9;"></div>
              <div class="prog-name">Nursery</div>
              <div class="prog-age" style="background:#E0F2FE; color:#0369A1;">3 – 4 Years</div>
            </div>

            <div class="prog-card">
              <div class="prog-top-bar" style="background:#16A34A;"></div>
              <div class="prog-name">Junior KG</div>
              <div class="prog-age" style="background:#DCFCE7; color:#15803D;">4 – 5 Years</div>
            </div>

            <div class="prog-card">
              <div class="prog-top-bar" style="background:#0D2B6B;"></div>
              <div class="prog-name">Senior KG</div>
              <div class="prog-age" style="background:#EEF2FF; color:#0D2B6B;">5 – 6 Years</div>
            </div>
          </div>
        </section>

        <!-- 4. DAY CARE FACILITY -->
        <section class="daycare-banner">
          <div class="dc-left">
            <div class="dc-icon-box">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
              </svg>
            </div>
            <div>
              <div class="dc-title">Full-Day &amp; After-School Day Care Facility</div>
              <div class="dc-desc">Safe, warm &amp; supervised care designed for working parents — joyful rest, play &amp; guided engagement.</div>
            </div>
          </div>
          <div class="dc-pills">
            <div class="dc-pill-age">Age: 2+ Years</div>
            <div class="dc-pill-time">8:30 AM – 6:30 PM</div>
          </div>
        </section>

        <!-- 5. FACILITIES & LEARNING HIGHLIGHTS -->
        <section class="two-col-section">
          <!-- Left: Campus Facilities -->
          <div class="feature-box facilities">
            <h3 class="box-title">
              <span class="section-accent" style="background:#0EA5E9; height:4.4mm;"></span>
              Safe &amp; Modern Facilities
            </h3>
            <ul class="feat-list">
              <li class="feat-item">
                <span class="feat-icon" style="background:#E0F2FE; color:#0284C7;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">24×7 CCTV &amp; Child-Safe 2nd Floor Campus</div>
                  <div class="feat-text-sub">Secure entry, child-safe interiors &amp; hygienic washrooms.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#EEF2FF; color:#0D2B6B;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v20M2 12h20M4.93 4.93l14.14 14.14M19.07 4.93 4.93 19.07"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Fully AC Classrooms</div>
                  <div class="feat-text-sub">Bright, cheerful &amp; comfortable rooms for all seasons.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#DCFCE7; color:#16A34A;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Indoor Play Area &amp; Activity Zone</div>
                  <div class="feat-text-sub">Dedicated soft-play equipment &amp; creative corner.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#FFF7ED; color:#EA580C;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><rect x="1" y="3" width="15" height="13" rx="2"/><path d="M16 8h4l3 3v5h-7V8z"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Transport / Van Facility Available</div>
                  <div class="feat-text-sub">Convenient pick-up &amp; drop across nearby Kasindra areas.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#FEF9C3; color:#CA8A04;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Small Batch Size &amp; Personal Attention</div>
                  <div class="feat-text-sub">Caring educators nurturing every child's unique pace.</div>
                </div>
              </li>
            </ul>
          </div>

          <!-- Right: Learning Highlights -->
          <div class="feature-box learning">
            <h3 class="box-title">
              <span class="section-accent" style="background:#F97316; height:4.4mm;"></span>
              Learning Highlights
            </h3>
            <ul class="feat-list">
              <li class="feat-item">
                <span class="feat-icon" style="background:#FFF7ED; color:#F97316;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Play-Way Learning Method</div>
                  <div class="feat-text-sub">Joyful, stress-free discovery &amp; hands-on learning.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#EEF2FF; color:#0D2B6B;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Phonics &amp; Early Communication</div>
                  <div class="feat-text-sub">Strong reading, speaking &amp; English foundation.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#DCFCE7; color:#16A34A;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Storytelling, Rhymes &amp; Social Skills</div>
                  <div class="feat-text-sub">Building confidence, manners &amp; stage comfort.</div>
                </div>
              </li>

              <li class="feat-item">
                <span class="feat-icon" style="background:#E0F2FE; color:#0284C7;">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/></svg>
                </span>
                <div>
                  <div class="feat-text-main">Art, Craft &amp; Motor Development</div>
                  <div class="feat-text-sub">Creative activities that spark curiosity &amp; focus.</div>
                </div>
              </li>
            </ul>
          </div>
        </section>

        <!-- 6. CAMPUS VISIT CALLOUT -->
        <div class="visit-callout">
          <div class="visit-left">
            <span>Limited Seats!</span> Visit Campus for Early-Bird Offer &amp; Free Admission Kit
          </div>
          <div class="visit-right">Walk-ins Welcome • Opp. Kasindra Gate</div>
        </div>

        <!-- 7. FOOTER WITH CONTACT, ADDRESS & WHATSAPP QR -->
        <footer class="pamphlet-footer">
          <div class="footer-info">
            <div class="footer-phone-row">
              <div class="phone-badge">
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
                </svg>
                <span>+91 85117 41151</span>
              </div>
              <div class="call-label">Call or WhatsApp for Admissions</div>
            </div>

            <div class="footer-addr">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0; margin-top:1px;">
                <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>
              </svg>
              <span>Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</span>
            </div>

            <div class="footer-socials">
              <span class="footer-social-item">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
                hugsandgigglesahmd@gmail.com
              </span>
              <span class="footer-social-item">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#FACC15" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>
                @hugsandgiggleskasindra
              </span>
            </div>
          </div>

          <div class="qr-card">
            {qr_svg}
            <div class="qr-caption">WhatsApp Enquiry</div>
          </div>
        </footer>
      </div>
    </div>
    """


def build_html_doc(inner_html: str, page_w_mm: float, page_h_mm: float, title: str, for_png: bool = False) -> str:
    body_style = "margin:0;padding:0;background:#FFFDF7;" if for_png else "margin:0;padding:0;"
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
      {body_style}
      width: {page_w_mm}mm;
      height: {page_h_mm}mm;
      overflow: hidden;
    }}
    {PAMPHLET_CSS}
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


def render_png(driver, port: int, filename: str, png_out: Path, w: int, h: int, scale: int = 4) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": w, "height": h, "deviceScaleFactor": scale, "mobile": False},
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
    qr_svg = build_qr_svg(WA_URL, size=100)

    inner_exact = build_pamphlet_inner_html(
        logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, qr_svg, with_bleed=False
    )
    inner_bleed = build_pamphlet_inner_html(
        logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, qr_svg, with_bleed=True
    )

    tmp_files: list[Path] = []
    html_jobs = {
        "_tmp_png.html": build_html_doc(inner_exact, A4_W_MM, A4_H_MM, "H&G School Pamphlet A4 300DPI", for_png=True),
        "_tmp_pdf_exact.html": build_html_doc(inner_exact, A4_W_MM, A4_H_MM, "H&G School Pamphlet A4 Print"),
        "_tmp_pdf_bleed.html": build_html_doc(inner_bleed, BLEED_W_MM, BLEED_H_MM, "H&G School Pamphlet A4 Bleed"),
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
        png_out = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_A4_300DPI.png"
        print_pdf = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_A4_PRINT.pdf"
        bleed_pdf = BASE_DIR / "Hugs_and_Giggles_School_Pamphlet_A4_PRINT_With_Bleed_CropMarks.pdf"

        render_png(driver, port, "_tmp_png.html", png_out, PNG_VIEW_W, PNG_VIEW_H, scale=4)
        render_pdf(driver, port, "_tmp_pdf_exact.html", print_pdf, A4_W_IN, A4_H_IN)
        render_pdf(driver, port, "_tmp_pdf_bleed.html", bleed_pdf, BLEED_W_IN, BLEED_H_IN)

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
