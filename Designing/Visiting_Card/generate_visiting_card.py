import base64
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from PIL import Image
from pypdf import PdfWriter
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

# Trim canvas: 1050 x 600 px (3.5 x 2.0 inches @ 300 DPI)
CARD_W = 1050
CARD_H = 600
# Bleed canvas: 1125 x 675 px (3.75 x 2.25 inches @ 300 DPI -> 37.5 px = 0.125 in bleed on each side)
BLEED = 37.5
BLEED_W = 1125
BLEED_H = 675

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


def build_qr_svg(url: str, size: int = 172) -> str:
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
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.30:.2f}" height="{cell + 0.30:.2f}" fill="#0D2B6B"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def build_logo_lockup(logo_top_uri: str, sub1_uri: str, sub2_uri: str, width_px: int = 440) -> str:
    w_sub1 = int(width_px * 0.74)
    w_sub2 = int(width_px * 0.80)
    return f"""
    <div class="logo-lockup">
      <img src="{logo_top_uri}" alt="Hugs and Giggles" style="width:{width_px}px;height:auto;display:block;margin:0 auto;"/>
      <img src="{sub1_uri}" alt="Pre-Primary School" style="width:{w_sub1}px;height:auto;display:block;margin:6px auto 0 auto;"/>
      <img src="{sub2_uri}" alt="Day Care Facility" style="width:{w_sub2}px;height:auto;display:block;margin:4px auto 0 auto;"/>
    </div>
    """


def front_card_html(
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    boy_uri: str,
    girl_uri: str,
    with_bleed: bool = False,
) -> str:
    logo_html = build_logo_lockup(logo_top_uri, sub1_uri, sub2_uri, width_px=448)
    b = BLEED if with_bleed else 0
    total_w = BLEED_W if with_bleed else CARD_W
    total_h = BLEED_H if with_bleed else CARD_H

    crop_svg = ""
    if with_bleed:
        crop_svg = f"""
        <svg class="crop-marks" viewBox="0 0 {BLEED_W} {BLEED_H}" xmlns="http://www.w3.org/2000/svg">
          <g stroke="#000000" stroke-width="1.3">
            <line x1="37.5" y1="0" x2="37.5" y2="24"/><line x1="0" y1="37.5" x2="24" y2="37.5"/>
            <line x1="1087.5" y1="0" x2="1087.5" y2="24"/><line x1="1101" y1="37.5" x2="1125" y2="37.5"/>
            <line x1="37.5" y1="651" x2="37.5" y2="675"/><line x1="0" y1="637.5" x2="24" y2="637.5"/>
            <line x1="1087.5" y1="651" x2="1087.5" y2="675"/><line x1="1101" y1="637.5" x2="1125" y2="637.5"/>
          </g>
        </svg>
        """

    return f"""
    <div class="card card-front" style="width:{total_w}px;height:{total_h}px;">
      <div class="front-bg-glow"></div>

      <!-- Top multi-color accent bar extending seamlessly into bleed -->
      <div class="top-rainbow-bar" style="height:{11 + b}px;">
        <span style="background:#0D2B6B;flex:1.2;"></span>
        <span style="background:#F97316;flex:1;"></span>
        <span style="background:#FACC15;flex:1;"></span>
        <span style="background:#16A34A;flex:1;"></span>
        <span style="background:#0EA5E9;flex:1;"></span>
      </div>

      <!-- Bottom curved wave extending seamlessly into bottom & side bleed -->
      <svg class="front-bottom-wave" style="width:{total_w}px;height:{158 + b}px;" viewBox="0 0 {total_w} {158 + b}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M0,74 Q{total_w*0.25:.0f},14 {total_w*0.5:.0f},46 T{total_w},60 L{total_w},{158 + b} L0,{158 + b} Z" fill="#FACC15" opacity="0.28"/>
        <path d="M0,92 Q{total_w*0.28:.0f},46 {total_w*0.5:.0f},72 T{total_w},84 L{total_w},{158 + b} L0,{158 + b} Z" fill="#0D2B6B"/>
        <path d="M0,92 Q{total_w*0.28:.0f},46 {total_w*0.5:.0f},72 T{total_w},84 L{total_w},93 Q{total_w*0.74:.0f},80 {total_w*0.5:.0f},80 T0,100 Z" fill="#F97316"/>
      </svg>

      <!-- Safe Trim Area (1050 x 600) -->
      <div class="safe-trim" style="left:{b}px;top:{b}px;width:{CARD_W}px;height:{CARD_H}px;">
        <span class="dot" style="top:34px;left:54px;width:16px;height:16px;background:#FACC15;opacity:0.85;"></span>
        <span class="dot" style="top:72px;left:92px;width:10px;height:10px;background:#0EA5E9;opacity:0.65;"></span>
        <span class="dot" style="top:44px;left:192px;width:12px;height:12px;background:#F97316;opacity:0.55;"></span>
        <span class="dot" style="top:36px;right:58px;width:16px;height:16px;background:#16A34A;opacity:0.75;"></span>
        <span class="dot" style="top:76px;right:100px;width:10px;height:10px;background:#F97316;opacity:0.65;"></span>
        <span class="dot" style="top:48px;right:198px;width:12px;height:12px;background:#FACC15;opacity:0.85;"></span>

        <div class="front-center">
          {logo_html}
          <div class="motto-pill">
            <span>Play</span>
            <span class="m-dot" style="background:#F97316;"></span>
            <span>Learn</span>
            <span class="m-dot" style="background:#16A34A;"></span>
            <span>Explore</span>
            <span class="m-dot" style="background:#0EA5E9;"></span>
            <span>Grow</span>
          </div>
        </div>

        <img class="mascot mascot-boy" src="{boy_uri}" alt="Hugs and Giggles Boy"/>
        <img class="mascot mascot-girl" src="{girl_uri}" alt="Hugs and Giggles Girl"/>

        <div class="front-programs">
          PLAYGROUP &bull; NURSERY &bull; JR. KG &bull; SR. KG &bull; DAY CARE
        </div>
      </div>

      {crop_svg}
    </div>
    """


def back_card_html(
    logo_top_uri: str,
    qr_svg: str,
    with_bleed: bool = False,
) -> str:
    b = BLEED if with_bleed else 0
    total_w = BLEED_W if with_bleed else CARD_W
    total_h = BLEED_H if with_bleed else CARD_H

    crop_svg = ""
    if with_bleed:
        crop_svg = f"""
        <svg class="crop-marks" viewBox="0 0 {BLEED_W} {BLEED_H}" xmlns="http://www.w3.org/2000/svg">
          <g stroke="#000000" stroke-width="1.3">
            <line x1="37.5" y1="0" x2="37.5" y2="24"/><line x1="0" y1="37.5" x2="24" y2="37.5"/>
            <line x1="1087.5" y1="0" x2="1087.5" y2="24"/><line x1="1101" y1="37.5" x2="1125" y2="37.5"/>
            <line x1="37.5" y1="651" x2="37.5" y2="675"/><line x1="0" y1="637.5" x2="24" y2="637.5"/>
            <line x1="1087.5" y1="651" x2="1087.5" y2="675"/><line x1="1101" y1="637.5" x2="1125" y2="637.5"/>
          </g>
        </svg>
        """

    return f"""
    <div class="card card-back" style="width:{total_w}px;height:{total_h}px;">
      <!-- Full-bleed left vertical brand stripe -->
      <div class="back-left-stripe" style="width:{14 + b}px;">
        <span style="background:#0D2B6B;flex:2.2;"></span>
        <span style="background:#F97316;flex:1.2;"></span>
        <span style="background:#FACC15;flex:1;"></span>
        <span style="background:#16A34A;flex:1;"></span>
        <span style="background:#0EA5E9;flex:1;"></span>
      </div>

      <!-- Main Content Zone (with safe bleed padding) -->
      <div class="back-main" style="padding:{34 + b}px 30px {26 + b}px 30px;">
        <!-- Header: Founder Name + Mini Logo -->
        <div class="back-header">
          <div class="founder-block">
            <div class="founder-name">Harsha Lakhani</div>
            <div class="founder-role-row">
              <span class="role-badge">FOUNDER</span>
              <span class="qual-text">M.Com., B.Ed.</span>
            </div>
          </div>
          <div class="back-mini-logo">
            <img src="{logo_top_uri}" alt="Hugs and Giggles" style="width:182px;height:auto;display:block;"/>
          </div>
        </div>

        <!-- Timings Band -->
        <div class="timings-band">
          <div class="timing-chip">
            <span class="t-dot" style="background:#F97316;"></span>
            <span><strong>School:</strong> 8:30 AM – 12:30 PM</span>
          </div>
          <div class="timing-chip">
            <span class="t-dot" style="background:#16A34A;"></span>
            <span><strong>Day Care:</strong> 8:30 AM – 6:30 PM</span>
          </div>
        </div>

        <!-- Contact List -->
        <div class="contact-list">
          <div class="contact-item contact-phone">
            <span class="c-icon c-icon-orange">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
              </svg>
            </span>
            <span class="phone-text">+91 85117 41151</span>
            <span class="wa-tag">Call &amp; WhatsApp</span>
          </div>

          <div class="contact-row-two">
            <div class="contact-item">
              <span class="c-icon c-icon-navy">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="2" y="4" width="20" height="16" rx="3"/>
                  <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
                </svg>
              </span>
              <span>hugsandgigglesahmd@gmail.com</span>
            </div>

            <div class="contact-item">
              <span class="c-icon c-icon-pink">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="2" y="2" width="20" height="20" rx="5"/>
                  <circle cx="12" cy="12" r="4"/>
                  <circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>
                </svg>
              </span>
              <span>@hugsandgiggleskasindra</span>
            </div>
          </div>

          <div class="contact-item contact-address">
            <span class="c-icon c-icon-green">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 1 1 16 0Z"/>
                <circle cx="12" cy="10" r="3"/>
              </svg>
            </span>
            <span>Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</span>
          </div>
        </div>

        <div class="back-programs-footer">
          Playgroup &bull; Nursery &bull; Junior KG &bull; Senior KG &bull; Day Care (2+ Yrs)
        </div>
      </div>

      <!-- Full-bleed Right Navy QR Panel -->
      <div class="back-qr-panel" style="width:{252 + b}px;padding:{24 + b}px {20 + b}px {24 + b}px 20px;">
        <div class="qr-top-label">ADMISSIONS</div>
        <div class="qr-card">
          {qr_svg}
        </div>
        <div class="qr-caption">
          <strong>Scan to Enquire</strong>
          <span>on WhatsApp</span>
        </div>
      </div>

      {crop_svg}
    </div>
    """


CARD_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .card {
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #FFFFFF;
  }
  .safe-trim {
    position: absolute;
    z-index: 3;
  }
  .crop-marks {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 30;
  }

  /* ================= FRONT CARD ================= */
  .card-front {
    background:
      radial-gradient(circle at 50% 38%, #FFFFFF 0%, #FEFCE8 58%, #EFF6FF 100%);
  }
  .front-bg-glow {
    position: absolute;
    inset: 0;
    background:
      radial-gradient(circle at 14% 78%, rgba(250, 204, 21, 0.22) 0%, rgba(250, 204, 21, 0) 36%),
      radial-gradient(circle at 86% 78%, rgba(14, 165, 233, 0.16) 0%, rgba(14, 165, 233, 0) 36%);
    pointer-events: none;
  }
  .top-rainbow-bar {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    display: flex;
    z-index: 4;
  }
  .dot {
    position: absolute;
    border-radius: 999px;
    z-index: 1;
  }
  .front-center {
    position: absolute;
    top: 40px;
    left: 50%;
    transform: translateX(-50%);
    width: 560px;
    text-align: center;
    z-index: 3;
  }
  .motto-pill {
    display: inline-flex;
    align-items: center;
    gap: 11px;
    margin-top: 13px;
    padding: 8px 24px;
    background: #FFFFFF;
    border: 2px solid #E2E8F0;
    border-radius: 999px;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: #0D2B6B;
    box-shadow: 0 6px 16px rgba(13, 43, 107, 0.08);
  }
  .m-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
  }
  .front-bottom-wave {
    position: absolute;
    bottom: 0;
    left: 0;
    z-index: 2;
  }
  .mascot {
    position: absolute;
    bottom: 48px;
    width: auto;
    z-index: 4;
    filter: drop-shadow(0 8px 14px rgba(13, 43, 107, 0.18));
  }
  .mascot-boy {
    left: 20px;
    height: 294px;
  }
  .mascot-girl {
    right: 18px;
    height: 298px;
  }
  .front-programs {
    position: absolute;
    bottom: 18px;
    left: 50%;
    transform: translateX(-50%);
    z-index: 5;
    white-space: nowrap;
    font-size: 15.5px;
    font-weight: 800;
    letter-spacing: 1.1px;
    color: #FFFFFF;
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.25);
  }

  /* ================= BACK CARD ================= */
  .card-back {
    display: flex;
    background: linear-gradient(135deg, #FFFFFF 0%, #FFFDF5 62%, #FEFCE8 100%);
  }
  .back-left-stripe {
    height: 100%;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
  }
  .back-main {
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }
  .back-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 16px;
    padding-bottom: 14px;
    border-bottom: 2px solid #E2E8F0;
  }
  .founder-name {
    font-size: 40px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.6px;
    line-height: 1.05;
  }
  .founder-role-row {
    display: flex;
    align-items: center;
    gap: 11px;
    margin-top: 9px;
  }
  .role-badge {
    background: #F97316;
    color: #FFFFFF;
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 1.1px;
    padding: 4px 13px;
    border-radius: 999px;
  }
  .qual-text {
    font-size: 19px;
    font-weight: 700;
    color: #334155;
  }
  .back-mini-logo {
    padding-top: 2px;
    flex-shrink: 0;
  }
  .timings-band {
    display: flex;
    align-items: center;
    gap: 12px;
  }
  .timing-chip {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    border-radius: 10px;
    padding: 8px 14px;
    font-size: 16px;
    font-weight: 600;
    color: #1E293B;
  }
  .timing-chip strong {
    color: #0D2B6B;
    font-weight: 800;
  }
  .t-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    flex-shrink: 0;
  }
  .contact-list {
    display: flex;
    flex-direction: column;
    gap: 13px;
  }
  .contact-row-two {
    display: flex;
    align-items: center;
    gap: 20px;
    flex-wrap: nowrap;
  }
  .contact-item {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 16.8px;
    font-weight: 600;
    color: #1E293B;
    line-height: 1.32;
  }
  .contact-phone {
    gap: 11px;
  }
  .phone-text {
    font-size: 27px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: 0.3px;
  }
  .wa-tag {
    font-size: 13.5px;
    font-weight: 700;
    color: #15803D;
    background: #DCFCE7;
    padding: 4px 11px;
    border-radius: 999px;
  }
  .contact-address {
    align-items: flex-start;
    font-size: 16.2px;
    font-weight: 600;
    color: #334155;
    line-height: 1.36;
  }
  .c-icon {
    width: 30px;
    height: 30px;
    border-radius: 8px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .c-icon svg {
    width: 17px;
    height: 17px;
  }
  .c-icon-orange { background: #FFF7ED; color: #EA580C; }
  .c-icon-navy   { background: #EFF6FF; color: #0D2B6B; }
  .c-icon-pink   { background: #FDF2F8; color: #DB2777; }
  .c-icon-green  { background: #F0FDF4; color: #16A34A; margin-top: 2px; }

  .back-programs-footer {
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.4px;
    color: #F97316;
    padding-top: 10px;
    border-top: 1.5px dashed #CBD5E1;
  }

  /* Right QR Panel */
  .back-qr-panel {
    flex-shrink: 0;
    background: linear-gradient(180deg, #0D2B6B 0%, #091E4D 100%);
    color: #FFFFFF;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 14px;
    position: relative;
  }
  .back-qr-panel::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 6px;
    background: #F97316;
  }
  .qr-top-label {
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 2px;
    color: #FACC15;
  }
  .qr-card {
    background: #FFFFFF;
    padding: 12px;
    border-radius: 16px;
    box-shadow: 0 10px 24px rgba(0, 0, 0, 0.25);
    line-height: 0;
  }
  .qr-caption {
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }
  .qr-caption strong {
    font-size: 17px;
    font-weight: 800;
    color: #FFFFFF;
  }
  .qr-caption span {
    font-size: 14px;
    font-weight: 600;
    color: #BAE6FD;
  }
"""


def build_single_png_html(card_html: str, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
{FONTS_LINK}
<style>
  html, body {{ width: {CARD_W}px; height: {CARD_H}px; margin: 0; padding: 0; overflow: hidden; background: #FFFFFF; }}
  {CARD_CSS}
</style>
</head>
<body>
  {card_html}
</body>
</html>"""


def build_preview_sheet_html(front_html: str, back_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles Visiting Card — Front & Back Preview</title>
{FONTS_LINK}
<style>
  html, body {{
    width: 1240px;
    height: 1480px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #EEF2F7;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  }}
  {CARD_CSS}
  .sheet {{
    width: 1240px;
    height: 1480px;
    padding: 48px 95px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .sheet-head {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 2px solid #CBD5E1;
    padding-bottom: 14px;
  }}
  .sheet-head h1 {{
    font-size: 28px;
    font-weight: 900;
    color: #0D2B6B;
  }}
  .sheet-head span {{
    font-size: 16px;
    font-weight: 700;
    color: #F97316;
  }}
  .card-label {{
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #475569;
    margin-bottom: 10px;
    text-transform: uppercase;
  }}
  .card-wrap {{
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 22px 48px rgba(13, 43, 107, 0.16);
    border: 1px solid #CBD5E1;
    width: {CARD_W}px;
    height: {CARD_H}px;
  }}
  .sheet-foot {{
    text-align: center;
    font-size: 15px;
    font-weight: 600;
    color: #475569;
  }}
</style>
</head>
<body>
  <div class="sheet">
    <div class="sheet-head">
      <h1>Hugs and Giggles — Visiting Card Design</h1>
      <span>3.5 × 2 in • Double-Sided • Inter Font</span>
    </div>
    <div>
      <div class="card-label">Front Side (Main Logo + Boy &amp; Girl)</div>
      <div class="card-wrap">{front_html}</div>
    </div>
    <div>
      <div class="card-label">Back Side (Founder Details + Timings + Contact + WhatsApp QR)</div>
      <div class="card-wrap">{back_html}</div>
    </div>
    <div class="sheet-foot">Print-ready 3.5 × 2 in PDFs (exact trim &amp; with 0.125 in bleed/crop marks) included in Designing/Visiting_Card/</div>
  </div>
</body>
</html>"""


def build_pdf_html(card_html: str, width_in: float, height_in: float, px_w: int, px_h: int, title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
{FONTS_LINK}
<style>
  @page {{ size: {width_in}in {height_in}in; margin: 0; }}
  html, body {{
    width: {width_in}in;
    height: {height_in}in;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #FFFFFF;
  }}
  .scale-box {{
    width: {px_w}px;
    height: {px_h}px;
    transform: scale(0.32);
    transform-origin: top left;
  }}
  {CARD_CSS}
</style>
</head>
<body>
  <div class="scale-box">{card_html}</div>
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
    im.save(png_out, "PNG", optimize=True, dpi=(300 * scale, 300 * scale))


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


def merge_pdfs(page_paths: list[Path], out_pdf: Path) -> None:
    writer = PdfWriter()
    for p in page_paths:
        writer.append(str(p))
    with out_pdf.open("wb") as f:
        writer.write(f)


def main() -> None:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")

    qr_svg = build_qr_svg(WA_URL, size=172)

    front_trim = front_card_html(logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, with_bleed=False)
    back_trim = back_card_html(logo_top_uri, qr_svg, with_bleed=False)
    front_bleed = front_card_html(logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, with_bleed=True)
    back_bleed = back_card_html(logo_top_uri, qr_svg, with_bleed=True)

    tmp_files: list[Path] = []
    html_jobs = {
        "_tmp_front.html": build_single_png_html(front_trim, "H&G Visiting Card Front"),
        "_tmp_back.html": build_single_png_html(back_trim, "H&G Visiting Card Back"),
        "_tmp_sheet.html": build_preview_sheet_html(front_trim, back_trim),
        "_tmp_pdf_front_exact.html": build_pdf_html(front_trim, 3.5, 2.0, CARD_W, CARD_H, "H&G Front Exact"),
        "_tmp_pdf_back_exact.html": build_pdf_html(back_trim, 3.5, 2.0, CARD_W, CARD_H, "H&G Back Exact"),
        "_tmp_pdf_front_bleed.html": build_pdf_html(front_bleed, 3.75, 2.25, BLEED_W, BLEED_H, "H&G Front Bleed"),
        "_tmp_pdf_back_bleed.html": build_pdf_html(back_bleed, 3.75, 2.25, BLEED_W, BLEED_H, "H&G Back Bleed"),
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

    tmp_pdfs = [
        BASE_DIR / "_tmp_front_exact.pdf",
        BASE_DIR / "_tmp_back_exact.pdf",
        BASE_DIR / "_tmp_front_bleed.pdf",
        BASE_DIR / "_tmp_back_bleed.pdf",
    ]
    tmp_files.extend(tmp_pdfs)

    try:
        front_png = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Front.png"
        back_png = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Back.png"
        sheet_png = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Preview_Sheet.png"

        render_png(driver, port, "_tmp_front.html", front_png, CARD_W, CARD_H, scale=2)
        render_png(driver, port, "_tmp_back.html", back_png, CARD_W, CARD_H, scale=2)
        render_png(driver, port, "_tmp_sheet.html", sheet_png, 1240, 1480, scale=1)

        render_pdf(driver, port, "_tmp_pdf_front_exact.html", tmp_pdfs[0], 3.5, 2.0)
        render_pdf(driver, port, "_tmp_pdf_back_exact.html", tmp_pdfs[1], 3.5, 2.0)
        render_pdf(driver, port, "_tmp_pdf_front_bleed.html", tmp_pdfs[2], 3.75, 2.25)
        render_pdf(driver, port, "_tmp_pdf_back_bleed.html", tmp_pdfs[3], 3.75, 2.25)

        exact_pdf = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_PRINT_Exact_3.5x2in.pdf"
        bleed_pdf = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_PRINT_With_Bleed_CropMarks.pdf"
        merge_pdfs([tmp_pdfs[0], tmp_pdfs[1]], exact_pdf)
        merge_pdfs([tmp_pdfs[2], tmp_pdfs[3]], bleed_pdf)

        print("Saved:", front_png.name, Image.open(front_png).size)
        print("Saved:", back_png.name, Image.open(back_png).size)
        print("Saved:", sheet_png.name, Image.open(sheet_png).size)
        print("Saved:", exact_pdf.name, exact_pdf.stat().st_size, "bytes")
        print("Saved:", bleed_pdf.name, bleed_pdf.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
