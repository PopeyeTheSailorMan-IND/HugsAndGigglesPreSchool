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

# 300 DPI A4 dimensions: 2480 x 3508 px (rendered at 1240 x 1754 with scale=2)
PNG_VIEW_W = 1240
PNG_VIEW_H = 1754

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


def build_logo_lockup(logo_top_uri: str, sub1_uri: str, sub2_uri: str) -> str:
    return f"""
    <div class="logo-lockup">
      <img class="logo-main" src="{logo_top_uri}" alt="Hugs and Giggles"/>
      <img class="logo-sub1" src="{sub1_uri}" alt="Pre-Primary School"/>
      <img class="logo-sub2" src="{sub2_uri}" alt="Day Care Facility"/>
    </div>
    """


LETTERPAD_CSS = """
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
    background: #FFFFFF;
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
    color: #0F172A;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }

  .sheet-canvas.with-bleed {
    width: 216mm;
    height: 303mm;
    padding: 3mm;
  }

  /* Seamless bleed extensions for full-bleed edge-to-edge printing */
  .sheet-canvas.with-bleed .top-rainbow {
    margin-top: -3mm;
    margin-left: -3mm;
    margin-right: -3mm;
    width: calc(100% + 6mm);
    height: 6.2mm;
  }
  .sheet-canvas.with-bleed .lp-header {
    margin-left: -3mm;
    margin-right: -3mm;
    width: calc(100% + 6mm);
    padding-left: 16mm;
    padding-right: 16mm;
  }
  .sheet-canvas.with-bleed .header-rule {
    margin-left: -3mm;
    margin-right: -3mm;
    width: calc(100% + 6mm);
  }
  .sheet-canvas.with-bleed .footer-orange-bar {
    margin-left: -3mm;
    margin-right: -3mm;
    width: calc(100% + 6mm);
  }
  .sheet-canvas.with-bleed .lp-footer {
    margin-left: -3mm;
    margin-right: -3mm;
    margin-bottom: -3mm;
    width: calc(100% + 6mm);
    padding-left: 16mm;
    padding-right: 16mm;
    padding-bottom: 6.3mm;
  }

  .trim-area {
    position: relative;
    width: 210mm;
    height: 297mm;
    display: flex;
    flex-direction: column;
    z-index: 3;
  }

  /* Top 5-Color Rainbow Accent Strip */
  .top-rainbow {
    height: 3.2mm;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    flex-shrink: 0;
  }
  .seg-navy   { background: #0D2B6B; }
  .seg-orange { background: #F97316; }
  .seg-yellow { background: #FACC15; }
  .seg-green  { background: #16A34A; }
  .seg-sky    { background: #0EA5E9; }

  /* Full-Color Header Band */
  .lp-header {
    position: relative;
    width: 100%;
    background: linear-gradient(180deg, #FFFDF5 0%, #FFF9EC 48%, #FFFFFF 100%);
    padding: 3.6mm 13mm 3.4mm 13mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6mm;
    flex-shrink: 0;
    overflow: hidden;
  }

  /* Subtle playful confetti accents in header corners */
  .h-dot {
    position: absolute;
    border-radius: 50%;
    pointer-events: none;
  }
  .h-dot.d1 { width: 3.4mm; height: 3.4mm; background: rgba(250, 204, 21, 0.45); top: 2.8mm; left: 6.5mm; }
  .h-dot.d2 { width: 2.0mm; height: 2.0mm; background: rgba(14, 165, 233, 0.35); top: 8.5mm; left: 4.5mm; }
  .h-dot.d3 { width: 2.6mm; height: 2.6mm; background: rgba(249, 115, 22, 0.35); top: 3.0mm; right: 7.5mm; }
  .h-dot.d4 { width: 2.2mm; height: 2.2mm; background: rgba(22, 163, 74, 0.35); bottom: 3.4mm; right: 5.2mm; }

  .logo-lockup {
    display: flex;
    flex-direction: column;
    align-items: center;
    flex-shrink: 0;
    position: relative;
    z-index: 2;
  }
  .logo-main {
    width: 52mm;
    height: auto;
    display: block;
  }
  .logo-sub1 {
    width: 38.5mm;
    height: auto;
    display: block;
    margin-top: 0.9mm;
  }
  .logo-sub2 {
    width: 41.5mm;
    height: auto;
    display: block;
    margin-top: 0.6mm;
  }

  .header-right {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    justify-content: center;
    gap: 2.1mm;
    text-align: right;
    position: relative;
    z-index: 2;
  }

  .motto-pill {
    display: inline-flex;
    align-items: center;
    gap: 1.8mm;
    background: #FFFFFF;
    border: 0.35mm solid #CBD5E1;
    box-shadow: 0 0.6mm 2mm rgba(13, 43, 107, 0.08);
    padding: 1.2mm 4mm;
    border-radius: 99px;
    font-size: 9pt;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: 0.2px;
  }
  .m-dot {
    width: 1.4mm;
    height: 1.4mm;
    border-radius: 50%;
    display: inline-block;
  }
  .m-dot.o { background: #F97316; }
  .m-dot.g { background: #16A34A; }
  .m-dot.s { background: #0EA5E9; }

  .programs-line {
    font-size: 8.2pt;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: 0.55px;
    text-transform: uppercase;
  }
  .programs-line .sep {
    color: #F97316;
    margin: 0 1.2mm;
    font-weight: 900;
  }

  .timings-row {
    display: inline-flex;
    align-items: center;
    gap: 3.2mm;
    background: #EEF4FF;
    border: 0.3mm solid #BFDBFE;
    padding: 1.1mm 3.4mm;
    border-radius: 1.8mm;
    font-size: 7.6pt;
    font-weight: 600;
    color: #1E293B;
  }
  .t-item {
    display: inline-flex;
    align-items: center;
    gap: 1.3mm;
  }
  .t-dot {
    width: 1.5mm;
    height: 1.5mm;
    border-radius: 50%;
  }
  .t-dot.sch { background: #F97316; }
  .t-dot.dc  { background: #16A34A; }
  .t-div {
    color: #94A3B8;
    font-weight: 400;
  }

  /* Header Bottom Brand Bar */
  .header-rule {
    width: 100%;
    flex-shrink: 0;
  }
  .rule-navy {
    height: 1.25mm;
    background: #0D2B6B;
    width: 100%;
  }
  .rule-orange {
    height: 0.65mm;
    background: #F97316;
    width: 100%;
  }

  /* Clean Writing Body with Soft Center Logo Watermark */
  .lp-body {
    position: relative;
    flex: 1 1 auto;
    width: 100%;
    background: #FFFFFF;
    padding: 10mm 15mm 8mm 15mm;
    overflow: hidden;
  }

  .watermark-wrap {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    pointer-events: none;
    z-index: 0;
  }
  .watermark-img {
    width: 112mm;
    height: auto;
    opacity: 0.055;
    filter: saturate(0.85);
    user-select: none;
  }

  .writing-area {
    position: relative;
    z-index: 1;
    width: 100%;
    height: 100%;
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: #0F172A;
    outline: none;
  }

  /* Full-Color Royal Navy + Orange Footer with WhatsApp QR & Instagram */
  .footer-orange-bar {
    height: 1.2mm;
    background: #F97316;
    width: 100%;
    flex-shrink: 0;
  }

  .lp-footer {
    width: 100%;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 3.1mm 13mm 3.3mm 13mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 5mm;
    flex-shrink: 0;
  }

  .footer-left {
    display: flex;
    flex-direction: column;
    gap: 2.1mm;
    flex: 1 1 auto;
  }

  .contact-row {
    display: flex;
    align-items: center;
    flex-wrap: nowrap;
    gap: 4.5mm;
  }

  .c-pill {
    display: inline-flex;
    align-items: center;
    gap: 1.8mm;
    white-space: nowrap;
  }

  .c-ico {
    width: 5.2mm;
    height: 5.2mm;
    border-radius: 1.3mm;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .c-ico.phone { background: #F97316; }
  .c-ico.mail  { background: #0EA5E9; }
  .c-ico.ig    { background: linear-gradient(135deg, #F58529 0%, #DD2A7B 55%, #8134AF 100%); }
  .c-ico.pin   { background: #16A34A; }

  .c-ico svg {
    width: 3.1mm;
    height: 3.1mm;
    display: block;
  }

  .c-phone-txt {
    font-size: 9.6pt;
    font-weight: 800;
    color: #FFFFFF;
    letter-spacing: 0.25px;
  }
  .c-txt {
    font-size: 8.4pt;
    font-weight: 600;
    color: #F1F5F9;
  }
  .c-ig-txt {
    font-size: 8.4pt;
    font-weight: 700;
    color: #FDE68A;
  }

  .address-row {
    display: flex;
    align-items: center;
    gap: 1.8mm;
  }
  .addr-txt {
    font-size: 8.2pt;
    font-weight: 500;
    color: #E2E8F0;
    letter-spacing: 0.1px;
  }

  .footer-qr-box {
    display: flex;
    align-items: center;
    gap: 2.4mm;
    flex-shrink: 0;
    background: rgba(255, 255, 255, 0.08);
    border: 0.3mm solid rgba(255, 255, 255, 0.22);
    border-radius: 2.4mm;
    padding: 1.3mm 1.5mm 1.3mm 2.5mm;
  }
  .qr-caption {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    text-align: right;
    line-height: 1.2;
  }
  .qr-cap-top {
    font-size: 6.4pt;
    font-weight: 800;
    color: #FACC15;
    letter-spacing: 0.6px;
    text-transform: uppercase;
  }
  .qr-cap-main {
    font-size: 7.4pt;
    font-weight: 700;
    color: #FFFFFF;
  }
  .qr-cap-sub {
    font-size: 6.2pt;
    font-weight: 500;
    color: #CBD5E1;
  }
  .qr-card {
    width: 15.2mm;
    height: 15.2mm;
    background: #FFFFFF;
    border-radius: 1.6mm;
    padding: 1.0mm;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .qr-card svg {
    width: 100%;
    height: 100%;
    display: block;
  }

  /* Crop marks SVG overlay for bleed sheet */
  .crop-marks {
    position: absolute;
    inset: 0;
    width: 216mm;
    height: 303mm;
    pointer-events: none;
    z-index: 10;
  }
"""

ICON_PHONE = """<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>"""
ICON_MAIL = """<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/></svg>"""
ICON_IG = """<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="2" width="20" height="20" rx="5" ry="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><line x1="17.5" y1="6.5" x2="17.51" y2="6.5"/></svg>"""
ICON_PIN = """<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>"""


def build_letterpad_inner_html(
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    qr_svg: str,
    with_bleed: bool = False,
    editable: bool = False,
) -> str:
    logo_html = build_logo_lockup(logo_top_uri, sub1_uri, sub2_uri)

    bleed_layers = ""
    crop_svg = ""
    sheet_cls = "sheet-canvas"
    if with_bleed:
        sheet_cls = "sheet-canvas with-bleed"
        crop_svg = """
        <svg class="crop-marks" viewBox="0 0 216 303" xmlns="http://www.w3.org/2000/svg">
          <g stroke="#000000" stroke-width="0.28">
            <line x1="3" y1="0" x2="3" y2="2.2"/><line x1="0" y1="3" x2="2.2" y2="3"/>
            <line x1="213" y1="0" x2="213" y2="2.2"/><line x1="213.8" y1="3" x2="216" y2="3"/>
            <line x1="3" y1="300.8" x2="3" y2="303"/><line x1="0" y1="300" x2="2.2" y2="300"/>
            <line x1="213" y1="300.8" x2="213" y2="303"/><line x1="213.8" y1="300" x2="216" y2="300"/>
          </g>
        </svg>
        """

    writing_div = (
        '<div id="writingArea" class="writing-area" contenteditable="true" spellcheck="true" '
        'data-placeholder="Click here and start typing your letter, circular, or notice..."></div>'
        if editable
        else '<div class="writing-area"></div>'
    )

    return f"""
    <div class="{sheet_cls}">
      {bleed_layers}
      <div class="trim-area">
        <div class="top-rainbow">
          <div class="seg-navy"></div>
          <div class="seg-orange"></div>
          <div class="seg-yellow"></div>
          <div class="seg-green"></div>
          <div class="seg-sky"></div>
        </div>

        <header class="lp-header">
          <span class="h-dot d1"></span>
          <span class="h-dot d2"></span>
          <span class="h-dot d3"></span>
          <span class="h-dot d4"></span>
          {logo_html}
          <div class="header-right">
            <div class="motto-pill">
              <span>Play</span><span class="m-dot o"></span>
              <span>Learn</span><span class="m-dot g"></span>
              <span>Explore</span><span class="m-dot s"></span>
              <span>Grow</span>
            </div>
            <div class="programs-line">
              Playgroup<span class="sep">&bull;</span>Nursery<span class="sep">&bull;</span>Junior KG<span class="sep">&bull;</span>Senior KG<span class="sep">&bull;</span>Day Care
            </div>
            <div class="timings-row">
              <span class="t-item"><span class="t-dot sch"></span><strong>School:</strong> 8:30 AM &ndash; 12:30 PM</span>
              <span class="t-div">|</span>
              <span class="t-item"><span class="t-dot dc"></span><strong>Day Care:</strong> 8:30 AM &ndash; 6:30 PM</span>
            </div>
          </div>
        </header>

        <div class="header-rule">
          <div class="rule-navy"></div>
          <div class="rule-orange"></div>
        </div>

        <main class="lp-body">
          <div class="watermark-wrap">
            <img class="watermark-img" src="{logo_top_uri}" alt=""/>
          </div>
          {writing_div}
        </main>

        <div class="footer-orange-bar"></div>
        <footer class="lp-footer">
          <div class="footer-left">
            <div class="contact-row">
              <div class="c-pill">
                <span class="c-ico phone">{ICON_PHONE}</span>
                <span class="c-phone-txt">+91 85117 41151</span>
              </div>
              <div class="c-pill">
                <span class="c-ico mail">{ICON_MAIL}</span>
                <span class="c-txt">hugsandgigglesahmd@gmail.com</span>
              </div>
              <div class="c-pill">
                <span class="c-ico ig">{ICON_IG}</span>
                <span class="c-ig-txt">@hugsandgiggleskasindra</span>
              </div>
            </div>
            <div class="address-row">
              <span class="c-ico pin">{ICON_PIN}</span>
              <span class="addr-txt">Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad &ndash; 382210</span>
            </div>
          </div>

          <div class="footer-qr-box">
            <div class="qr-caption">
              <span class="qr-cap-top">WhatsApp</span>
              <span class="qr-cap-main">Scan to Chat</span>
              <span class="qr-cap-sub">Admissions &amp; Info</span>
            </div>
            <div class="qr-card">{qr_svg}</div>
          </div>
        </footer>
      </div>
      {crop_svg}
    </div>
    """


def build_static_pdf_html(inner_html: str, w_mm: float, h_mm: float, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
{FONTS_LINK}
<style>
  @page {{ size: {w_mm}mm {h_mm}mm; margin: 0; }}
  html, body {{
    width: {w_mm}mm;
    height: {h_mm}mm;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #FFFFFF;
  }}
  {LETTERPAD_CSS}
</style>
</head>
<body>
  {inner_html}
</body>
</html>"""


def build_png_render_html(inner_html: str, title: str) -> str:
    # 210mm = 793.700787 px at 96dpi; scale to 1240px width so scale=2 -> 2480x3508 px (300 DPI)
    scale_factor = PNG_VIEW_W / (A4_W_IN * 96.0)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
{FONTS_LINK}
<style>
  html, body {{
    width: {PNG_VIEW_W}px;
    height: {PNG_VIEW_H}px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #FFFFFF;
  }}
  .png-scale-wrap {{
    width: 210mm;
    height: 297mm;
    transform: scale({scale_factor:.8f});
    transform-origin: top left;
  }}
  {LETTERPAD_CSS}
</style>
</head>
<body>
  <div class="png-scale-wrap">{inner_html}</div>
</body>
</html>"""


def build_digital_writer_html(inner_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Hugs and Giggles — Digital A4 Letterpad Writer</title>
{FONTS_LINK}
<style>
  @page {{
    size: 210mm 297mm;
    margin: 0;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    background: #E2E8F0;
    font-family: 'Inter', 'Segoe UI', Roboto, Arial, sans-serif;
    color: #0F172A;
  }}

  /* Floating Top Toolbar (Hidden when printing/saving PDF) */
  .toolbar-bar {{
    position: sticky;
    top: 0;
    z-index: 100;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 10px 18px;
    box-shadow: 0 4px 16px rgba(13, 43, 107, 0.25);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }}
  .tb-brand {{
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .tb-badge {{
    background: #F97316;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 6px;
    letter-spacing: 0.4px;
    text-transform: uppercase;
  }}
  .tb-title {{
    font-size: 14px;
    font-weight: 700;
  }}
  .tb-controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
  }}
  .tb-group {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: rgba(255, 255, 255, 0.1);
    padding: 4px 6px;
    border-radius: 8px;
  }}
  .tb-btn {{
    border: none;
    background: transparent;
    color: #FFFFFF;
    font-family: inherit;
    font-size: 12.5px;
    font-weight: 600;
    padding: 5px 8px;
    border-radius: 6px;
    cursor: pointer;
    transition: background 0.15s;
  }}
  .tb-btn:hover {{
    background: rgba(255, 255, 255, 0.2);
  }}
  .tb-select {{
    background: #1E3A8A;
    color: #FFFFFF;
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 6px;
    padding: 5px 8px;
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
  }}
  .tb-print-btn {{
    background: #F97316;
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 8px 15px;
    font-family: inherit;
    font-size: 13px;
    font-weight: 800;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(249, 115, 22, 0.35);
  }}
  .tb-print-btn:hover {{
    background: #EA580C;
  }}
  .tb-clear-btn {{
    background: rgba(239, 68, 68, 0.2);
    color: #FECACA;
    border: 1px solid rgba(254, 202, 202, 0.35);
    border-radius: 8px;
    padding: 7px 11px;
    font-family: inherit;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
  }}
  .tb-clear-btn:hover {{
    background: rgba(239, 68, 68, 0.35);
  }}

  .helper-tip {{
    text-align: center;
    font-size: 12px;
    color: #475569;
    padding: 10px 12px 4px;
    font-weight: 500;
  }}

  .page-stage {{
    padding: 12px 0 36px;
    display: flex;
    justify-content: center;
  }}

  .page-shadow {{
    box-shadow: 0 12px 38px rgba(15, 23, 42, 0.18);
    background: #FFFFFF;
  }}

  {LETTERPAD_CSS}

  .writing-area:empty::before {{
    content: attr(data-placeholder);
    color: #94A3B8;
    font-style: italic;
    pointer-events: none;
  }}

  .writing-area p {{
    margin-bottom: 3.2mm;
  }}
  .writing-area ul, .writing-area ol {{
    margin: 2mm 0 3.2mm 6.5mm;
  }}
  .writing-area li {{
    margin-bottom: 1.4mm;
  }}

  @media print {{
    html, body {{
      background: #FFFFFF !important;
      width: 210mm;
      height: 297mm;
    }}
    .toolbar-bar, .helper-tip {{
      display: none !important;
    }}
    .page-stage {{
      padding: 0 !important;
      margin: 0 !important;
    }}
    .page-shadow {{
      box-shadow: none !important;
    }}
    .writing-area:empty::before {{
      content: "" !important;
    }}
  }}
</style>
</head>
<body>
  <div class="toolbar-bar">
    <div class="tb-brand">
      <span class="tb-badge">Digital Letterpad</span>
      <span class="tb-title">Hugs and Giggles &mdash; A4 Letter Writer</span>
    </div>

    <div class="tb-controls">
      <div class="tb-group">
        <button class="tb-btn" type="button" onclick="fmt('bold')" title="Bold"><b>B</b></button>
        <button class="tb-btn" type="button" onclick="fmt('italic')" title="Italic"><i>I</i></button>
        <button class="tb-btn" type="button" onclick="fmt('underline')" title="Underline"><u>U</u></button>
      </div>

      <div class="tb-group">
        <button class="tb-btn" type="button" onclick="fmt('justifyLeft')" title="Align Left">Left</button>
        <button class="tb-btn" type="button" onclick="fmt('justifyCenter')" title="Align Center">Center</button>
        <button class="tb-btn" type="button" onclick="fmt('justifyFull')" title="Justify">Justify</button>
      </div>

      <div class="tb-group">
        <button class="tb-btn" type="button" onclick="fmt('insertUnorderedList')" title="Bullets">&bull; List</button>
        <button class="tb-btn" type="button" onclick="fmt('insertOrderedList')" title="Numbered">1. List</button>
      </div>

      <select id="fontSizeSel" class="tb-select" onchange="changeFontSize(this.value)" title="Text Size">
        <option value="10pt">Text: 10pt</option>
        <option value="11pt" selected>Text: 11pt</option>
        <option value="12pt">Text: 12pt</option>
        <option value="13pt">Text: 13pt</option>
      </select>

      <select id="templateSel" class="tb-select" onchange="loadTemplate(this.value)" title="Quick Starter Templates">
        <option value="">Quick Template...</option>
        <option value="blank">Blank Clean Page</option>
        <option value="notice">Parent Circular / Notice</option>
        <option value="bonafide">Bonafide / Admission Confirmation</option>
        <option value="fee">Fee Instalment Reminder</option>
      </select>

      <button class="tb-clear-btn" type="button" onclick="clearPage()">Clear</button>
      <button class="tb-print-btn" type="button" onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>

  <div class="helper-tip">
    Click anywhere inside the white page below and type. When clicking <strong>Print / Save PDF</strong>, select <strong>Paper size: A4</strong>, <strong>Margins: None</strong>, and enable <strong>Background graphics</strong>.
  </div>

  <div class="page-stage">
    <div class="page-shadow">
      {inner_html}
    </div>
  </div>

  <script>
    const DRAFT_KEY = 'hg_digital_letterpad_draft_v1';
    const SIZE_KEY  = 'hg_digital_letterpad_size_v1';
    const editor = document.getElementById('writingArea');
    const sizeSel = document.getElementById('fontSizeSel');

    const TEMPLATES = {{
      blank: '',
      notice: `
        <p><strong>Date:</strong> 16 December 2026</p>
        <p style="text-align:center;"><strong><u>PARENT CIRCULAR / NOTICE</u></strong></p>
        <p>Dear Parents,</p>
        <p>Greetings from <strong>Hugs and Giggles</strong>!</p>
        <p>We are pleased to inform you that...</p>
        <ul>
          <li>Point 1: Details here</li>
          <li>Point 2: Timing / Dress code / Requirements</li>
        </ul>
        <p>For any queries, please call or WhatsApp us on <strong>+91 85117 41151</strong>.</p>
        <p><br/>Warm regards,<br/><strong>Hugs and Giggles</strong></p>
      `,
      bonafide: `
        <p><strong>Date:</strong> 16 December 2026</p>
        <p style="text-align:center;"><strong><u>TO WHOMSOEVER IT MAY CONCERN</u></strong></p>
        <p>This is to certify that <strong>Master / Miss [Student Full Name]</strong>, son/daughter of <strong>Mr. [Father's Name]</strong> and <strong>Mrs. [Mother's Name]</strong>, residing at [Address], is a bonafide student of <strong>Hugs and Giggles</strong> enrolled in <strong>[Playgroup / Nursery / Junior KG / Senior KG]</strong> for the Academic Year <strong>2027&ndash;28</strong>.</p>
        <p>His / Her date of birth as per school admission records is <strong>[DD/MM/YYYY]</strong>.</p>
        <p>This certificate is issued upon the request of the parent for official purposes.</p>
        <p><br/><br/><strong>For Hugs and Giggles</strong><br/>Authorized Signatory</p>
      `,
      fee: `
        <p><strong>Date:</strong> 16 December 2026</p>
        <p><strong>To,</strong><br/>Mr. / Mrs. [Parent Name]<br/>Parent of: <strong>[Child Name]</strong> ([Program])</p>
        <p><strong>Subject:</strong> Friendly Reminder &ndash; School Fee Instalment (AY 2027&ndash;28)</p>
        <p>Dear Parent,</p>
        <p>This is a gentle reminder that the upcoming fee instalment of <strong>&#8377;[Amount]/-</strong> is due on or before <strong>[Due Date]</strong>.</p>
        <p>You may pay via Cash, UPI, or Bank Transfer at the school office between <strong>8:30 AM and 12:30 PM</strong>. Kindly share the payment screenshot on WhatsApp (<strong>+91 85117 41151</strong>) for your official receipt.</p>
        <p><br/>Thank you,<br/><strong>Hugs and Giggles</strong></p>
      `
    }};

    function fmt(cmd) {{
      editor.focus();
      document.execCommand(cmd, false, null);
      saveDraft();
    }}

    function changeFontSize(val) {{
      editor.style.fontSize = val;
      localStorage.setItem(SIZE_KEY, val);
    }}

    function loadTemplate(key) {{
      if (!key) return;
      if (editor.innerText.trim() !== '' && key !== 'blank') {{
        if (!confirm('Replace your current text with this template?')) {{
          document.getElementById('templateSel').value = '';
          return;
        }}
      }}
      editor.innerHTML = TEMPLATES[key] || '';
      saveDraft();
      document.getElementById('templateSel').value = '';
      editor.focus();
    }}

    function clearPage() {{
      if (editor.innerText.trim() === '' || confirm('Clear all typed text on this letterpad?')) {{
        editor.innerHTML = '';
        saveDraft();
        editor.focus();
      }}
    }}

    function saveDraft() {{
      localStorage.setItem(DRAFT_KEY, editor.innerHTML);
    }}

    editor.addEventListener('input', saveDraft);

    // Restore previous draft if present
    const saved = localStorage.getItem(DRAFT_KEY);
    if (saved !== null) editor.innerHTML = saved;
    const savedSize = localStorage.getItem(SIZE_KEY);
    if (savedSize) {{
      editor.style.fontSize = savedSize;
      sizeSel.value = savedSize;
    }}
  </script>
</body>
</html>"""


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 4000))
        ]).then(() => setTimeout(cb, 350));
        """
    )


def render_png(driver, port: int, filename: str, png_out: Path, w: int, h: int, scale: int = 2) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": w, "height": h, "deviceScaleFactor": scale, "mobile": False},
    )
    driver.get(f"http://127.0.0.1:{port}/{filename}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    png_out.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(png_out).convert("RGB")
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
    qr_svg = build_qr_svg(WA_URL, size=140)

    inner_exact = build_letterpad_inner_html(
        logo_top_uri, sub1_uri, sub2_uri, qr_svg, with_bleed=False, editable=False
    )
    inner_bleed = build_letterpad_inner_html(
        logo_top_uri, sub1_uri, sub2_uri, qr_svg, with_bleed=True, editable=False
    )
    inner_editable = build_letterpad_inner_html(
        logo_top_uri, sub1_uri, sub2_uri, qr_svg, with_bleed=False, editable=True
    )

    # Save standalone interactive digital writer
    digital_html_path = BASE_DIR / "H&G_Digital_Letterpad.html"
    digital_html_path.write_text(build_digital_writer_html(inner_editable), encoding="utf-8")

    tmp_files: list[Path] = []
    html_jobs = {
        "_tmp_png.html": build_png_render_html(inner_exact, "H&G Letterpad A4 300DPI"),
        "_tmp_pdf_exact.html": build_static_pdf_html(inner_exact, A4_W_MM, A4_H_MM, "H&G Letterpad A4 Print"),
        "_tmp_pdf_bleed.html": build_static_pdf_html(
            inner_bleed, BLEED_W_MM, BLEED_H_MM, "H&G Letterpad A4 Print With Bleed"
        ),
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
        png_out = BASE_DIR / "Hugs_and_Giggles_Letterpad_A4_300DPI.png"
        print_pdf = BASE_DIR / "Hugs_and_Giggles_Letterpad_A4_PRINT.pdf"
        bleed_pdf = BASE_DIR / "Hugs_and_Giggles_Letterpad_A4_PRINT_With_Bleed_CropMarks.pdf"
        digital_pdf = BASE_DIR / "Hugs_and_Giggles_Letterpad_A4_DIGITAL.pdf"

        render_png(driver, port, "_tmp_png.html", png_out, PNG_VIEW_W, PNG_VIEW_H, scale=2)
        render_pdf(driver, port, "_tmp_pdf_exact.html", print_pdf, A4_W_IN, A4_H_IN)
        render_pdf(driver, port, "_tmp_pdf_bleed.html", bleed_pdf, BLEED_W_IN, BLEED_H_IN)
        digital_pdf.write_bytes(print_pdf.read_bytes())

        print("Saved:", digital_html_path.name, digital_html_path.stat().st_size, "bytes")
        print("Saved:", png_out.name, Image.open(png_out).size)
        print("Saved:", print_pdf.name, print_pdf.stat().st_size, "bytes")
        print("Saved:", bleed_pdf.name, bleed_pdf.stat().st_size, "bytes")
        print("Saved:", digital_pdf.name, digital_pdf.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
