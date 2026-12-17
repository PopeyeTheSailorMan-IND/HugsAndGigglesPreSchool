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

# Vertical Trim canvas: 600 x 1050 px (2.0 x 3.5 inches @ 300 DPI)
CARD_W = 600
CARD_H = 1050
# Bleed canvas: 675 x 1125 px (2.25 x 3.75 inches @ 300 DPI -> 37.5 px = 0.125 in bleed per side)
BLEED = 37.5
BLEED_W = 675
BLEED_H = 1125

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


def build_qr_svg(url: str, size: int = 118) -> str:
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


def build_logo_lockup(logo_top_uri: str, sub1_uri: str, sub2_uri: str, width_px: int = 385) -> str:
    w_sub1 = int(width_px * 0.74)
    w_sub2 = int(width_px * 0.80)
    return f"""
    <div class="logo-lockup">
      <img src="{logo_top_uri}" alt="Hugs and Giggles" style="width:{width_px}px;height:auto;display:block;margin:0 auto;"/>
      <img src="{sub1_uri}" alt="Pre-Primary School" style="width:{w_sub1}px;height:auto;display:block;margin:5px auto 0 auto;"/>
      <img src="{sub2_uri}" alt="Day Care Facility" style="width:{w_sub2}px;height:auto;display:block;margin:3px auto 0 auto;"/>
    </div>
    """


def vertical_card_html(
    logo_top_uri: str,
    sub1_uri: str,
    sub2_uri: str,
    boy_uri: str,
    girl_uri: str,
    qr_svg: str,
    with_bleed: bool = False,
) -> str:
    b = BLEED if with_bleed else 0
    total_w = BLEED_W if with_bleed else CARD_W
    total_h = BLEED_H if with_bleed else CARD_H

    logo_html = build_logo_lockup(logo_top_uri, sub1_uri, sub2_uri, width_px=384)

    crop_svg = ""
    if with_bleed:
        crop_svg = f"""
        <svg class="crop-marks" viewBox="0 0 {BLEED_W} {BLEED_H}" xmlns="http://www.w3.org/2000/svg">
          <g stroke="#000000" stroke-width="1.3">
            <line x1="37.5" y1="0" x2="37.5" y2="24"/><line x1="0" y1="37.5" x2="24" y2="37.5"/>
            <line x1="637.5" y1="0" x2="637.5" y2="24"/><line x1="651" y1="37.5" x2="675" y2="37.5"/>
            <line x1="37.5" y1="1101" x2="37.5" y2="1125"/><line x1="0" y1="1087.5" x2="24" y2="1087.5"/>
            <line x1="637.5" y1="1101" x2="637.5" y2="1125"/><line x1="651" y1="1087.5" x2="675" y2="1087.5"/>
          </g>
        </svg>
        """

    top_wave_h = 84 + b
    bot_wave_h = 278 + b

    return f"""
    <div class="v-card" style="width:{total_w}px;height:{total_h}px;">
      <!-- Full-bleed Top Curved Wave (inspired by reference card) -->
      <svg class="v-top-wave" style="width:{total_w}px;height:{top_wave_h}px;" viewBox="0 0 {total_w} {top_wave_h}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M0,0 L{total_w},0 L{total_w},{46 + b} Q{total_w*0.5:.0f},{14 + b} 0,{54 + b} Z" fill="#FACC15"/>
        <path d="M0,0 L{total_w},0 L{total_w},{38 + b} Q{total_w*0.5:.0f},{6 + b} 0,{46 + b} Z" fill="#0D2B6B"/>
        <path d="M0,0 L{total_w},0 L{total_w},{26 + b} Q{total_w*0.5:.0f},{0 + b*0.4} 0,{32 + b} Z" fill="#0EA5E9" opacity="0.28"/>
      </svg>

      <!-- Full-bleed Bottom Diagonal Curved Wave (inspired by reference card) -->
      <svg class="v-bot-wave" style="width:{total_w}px;height:{bot_wave_h}px;" viewBox="0 0 {total_w} {bot_wave_h}" preserveAspectRatio="none" xmlns="http://www.w3.org/2000/svg">
        <!-- Sunny Yellow / Orange ribbon edge -->
        <path d="M0,18 Q{total_w*0.44:.0f},68 {total_w},78 L{total_w},{bot_wave_h} L0,{bot_wave_h} Z" fill="#FACC15"/>
        <path d="M0,29 Q{total_w*0.44:.0f},78 {total_w},88 L{total_w},{bot_wave_h} L0,{bot_wave_h} Z" fill="#F97316"/>
        <!-- Main Royal Navy Footer -->
        <path d="M0,36 Q{total_w*0.44:.0f},85 {total_w},95 L{total_w},{bot_wave_h} L0,{bot_wave_h} Z" fill="#0D2B6B"/>
      </svg>

      <!-- Safe Trim Area (600 x 1050) -->
      <div class="safe-trim" style="left:{b}px;top:{b}px;width:{CARD_W}px;height:{CARD_H}px;">
        <!-- 1. Top Founder Identity Block (matching SS top layout) -->
        <div class="v-top-info">
          <div class="v-founder-row">
            <div class="v-founder-left">
              <div class="v-founder-name">HARSHA LAKHANI</div>
              <div class="v-founder-sub">
                <span class="v-role-pill">FOUNDER</span>
                <span class="v-qual">M.Com., B.Ed.</span>
              </div>
            </div>
            <div class="v-phone-pill">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
                <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/>
              </svg>
              <span>+91 85117 41151</span>
            </div>
          </div>

          <div class="v-timings-row">
            <span class="v-time-chip"><i style="background:#F97316;"></i><b>School:</b> 8:30 AM – 12:30 PM</span>
            <span class="v-time-chip"><i style="background:#16A34A;"></i><b>Day Care:</b> 8:30 AM – 6:30 PM</span>
          </div>
        </div>

        <!-- 2. Center Brand Hero (Main Logo + Motto) -->
        <div class="v-logo-hero">
          {logo_html}
          <div class="v-motto-pill">
            <span>Play</span><em style="background:#F97316;"></em>
            <span>Learn</span><em style="background:#16A34A;"></em>
            <span>Explore</span><em style="background:#0EA5E9;"></em>
            <span>Grow</span>
          </div>
        </div>

        <!-- 3. Boy & Girl Mascots + Programs Pill -->
        <div class="v-kids-stage">
          <img class="v-boy" src="{boy_uri}" alt="Hugs and Giggles Boy"/>
          <img class="v-girl" src="{girl_uri}" alt="Hugs and Giggles Girl"/>
          <div class="v-prog-pill">
            Playgroup &bull; Nursery &bull; Jr. KG &bull; Sr. KG &bull; Day Care
          </div>
        </div>

        <!-- 4. Bottom Navy Wave Content: Contact + WhatsApp QR -->
        <div class="v-footer">
          <div class="v-footer-left">
            <div class="v-foot-row">
              <span class="v-f-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                  <path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 1 1 16 0Z"/>
                  <circle cx="12" cy="10" r="3"/>
                </svg>
              </span>
              <span>Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</span>
            </div>
            <div class="v-foot-row">
              <span class="v-f-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="2" y="4" width="20" height="16" rx="3"/>
                  <path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>
                </svg>
              </span>
              <span>hugsandgigglesahmd@gmail.com</span>
            </div>
            <div class="v-foot-row">
              <span class="v-f-icon">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="2" y="2" width="20" height="20" rx="5"/>
                  <circle cx="12" cy="12" r="4"/>
                  <circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/>
                </svg>
              </span>
              <span>@hugsandgiggleskasindra</span>
            </div>
          </div>

          <div class="v-footer-qr">
            <div class="v-qr-box">{qr_svg}</div>
            <div class="v-qr-label">WhatsApp Us</div>
          </div>
        </div>
      </div>

      {crop_svg}
    </div>
    """


CARD_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .v-card {
    position: relative;
    overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: radial-gradient(circle at 50% 42%, #FFFFFF 0%, #FEFCE8 68%, #F0F9FF 100%);
  }
  .v-top-wave {
    position: absolute;
    top: 0;
    left: 0;
    z-index: 2;
  }
  .v-bot-wave {
    position: absolute;
    bottom: 0;
    left: 0;
    z-index: 2;
  }
  .safe-trim {
    position: absolute;
    z-index: 4;
  }
  .crop-marks {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 30;
  }

  /* 1. Top Founder Header */
  .v-top-info {
    position: absolute;
    top: 56px;
    left: 26px;
    right: 26px;
  }
  .v-founder-row {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 10px;
  }
  .v-founder-name {
    font-size: 25px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.4px;
    line-height: 1.08;
  }
  .v-founder-sub {
    display: flex;
    align-items: center;
    gap: 7px;
    margin-top: 6px;
  }
  .v-role-pill {
    background: #F97316;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.9px;
    padding: 3px 9px;
    border-radius: 999px;
  }
  .v-qual {
    font-size: 13.5px;
    font-weight: 700;
    color: #334155;
  }
  .v-phone-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 7px 12px;
    border-radius: 10px;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 0.2px;
    white-space: nowrap;
    box-shadow: 0 5px 12px rgba(13, 43, 107, 0.16);
  }
  .v-phone-pill svg {
    width: 14px;
    height: 14px;
    color: #FACC15;
    flex-shrink: 0;
  }
  .v-timings-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-top: 12px;
  }
  .v-time-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 8px;
    padding: 5px 10px;
    font-size: 12.2px;
    font-weight: 600;
    color: #1E293B;
    white-space: nowrap;
  }
  .v-time-chip b {
    color: #0D2B6B;
    font-weight: 800;
  }
  .v-time-chip i {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
  }

  /* 2. Center Logo Hero */
  .v-logo-hero {
    position: absolute;
    top: 184px;
    left: 24px;
    right: 24px;
    text-align: center;
  }
  .v-motto-pill {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    margin-top: 14px;
    padding: 6px 18px;
    background: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 999px;
    font-size: 15.5px;
    font-weight: 800;
    color: #0D2B6B;
    box-shadow: 0 5px 14px rgba(13, 43, 107, 0.08);
  }
  .v-motto-pill em {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    display: inline-block;
  }

  /* 3. Boy & Girl + Programs */
  .v-kids-stage {
    position: absolute;
    top: 472px;
    left: 0;
    right: 0;
    height: 318px;
    pointer-events: none;
  }
  .v-boy, .v-girl {
    position: absolute;
    bottom: 28px;
    width: auto;
    filter: drop-shadow(0 6px 12px rgba(13, 43, 107, 0.16));
  }
  .v-boy {
    left: 20px;
    height: 256px;
  }
  .v-girl {
    right: 18px;
    height: 260px;
  }
  .v-prog-pill {
    position: absolute;
    bottom: 0;
    left: 50%;
    transform: translateX(-50%);
    white-space: nowrap;
    background: #FFF7ED;
    border: 1.5px solid #FDBA74;
    color: #C2410C;
    font-size: 12.8px;
    font-weight: 800;
    padding: 5px 16px;
    border-radius: 999px;
    box-shadow: 0 4px 10px rgba(13, 43, 107, 0.10);
  }

  /* 4. Bottom Footer Wave */
  .v-footer {
    position: absolute;
    bottom: 18px;
    left: 24px;
    right: 22px;
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 14px;
    color: #FFFFFF;
  }
  .v-footer-left {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 9px;
    padding-bottom: 4px;
  }
  .v-foot-row {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    font-size: 13.5px;
    font-weight: 600;
    line-height: 1.32;
    color: #F8FAFC;
  }
  .v-f-icon {
    width: 20px;
    height: 20px;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.14);
    color: #FACC15;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
  }
  .v-f-icon svg {
    width: 12px;
    height: 12px;
  }
  .v-footer-qr {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 5px;
    flex-shrink: 0;
  }
  .v-qr-box {
    background: #FFFFFF;
    padding: 7px;
    border-radius: 11px;
    line-height: 0;
    box-shadow: 0 6px 16px rgba(0, 0, 0, 0.25);
  }
  .v-qr-label {
    font-size: 11.5px;
    font-weight: 800;
    color: #FACC15;
    letter-spacing: 0.3px;
  }
"""


def build_single_png_html(card_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>H&G Vertical Visiting Card (2 x 3.5 in)</title>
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


def build_preview_html(card_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Single-Sided Vertical Visiting Card Preview</title>
{FONTS_LINK}
<style>
  html, body {{
    width: 900px;
    height: 1260px;
    margin: 0;
    padding: 0;
    overflow: hidden;
    background: #EEF2F7;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  }}
  {CARD_CSS}
  .sheet {{
    width: 900px;
    height: 1260px;
    padding: 36px 60px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
  }}
  .sheet-head {{
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 2px solid #CBD5E1;
    padding-bottom: 12px;
  }}
  .sheet-head h1 {{ font-size: 24px; font-weight: 900; color: #0D2B6B; }}
  .sheet-head span {{ font-size: 14px; font-weight: 700; color: #F97316; }}
  .card-wrap {{
    width: {CARD_W}px;
    height: {CARD_H}px;
    border-radius: 18px;
    overflow: hidden;
    box-shadow: 0 24px 52px rgba(13, 43, 107, 0.18);
    border: 1px solid #CBD5E1;
  }}
  .sheet-foot {{
    font-size: 14px;
    font-weight: 600;
    color: #475569;
    text-align: center;
  }}
</style>
</head>
<body>
  <div class="sheet">
    <div class="sheet-head">
      <h1>Hugs and Giggles — Vertical Card</h1>
      <span>2 × 3.5 in • Single-Sided • Inter Font</span>
    </div>
    <div class="card-wrap">{card_html}</div>
    <div class="sheet-foot">Print-ready 2 × 3.5 in PDFs (exact trim &amp; with 0.125 in bleed/crop marks) included in Designing/Visiting_Card/</div>
  </div>
</body>
</html>"""


def build_pdf_html(card_html: str, width_in: float, height_in: float, px_w: int, px_h: int) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>H&G Vertical Visiting Card PDF</title>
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


def main() -> None:
    logo_top_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1_uri = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2_uri = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")

    qr_svg = build_qr_svg(WA_URL, size=116)

    card_trim = vertical_card_html(logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, qr_svg, with_bleed=False)
    card_bleed = vertical_card_html(logo_top_uri, sub1_uri, sub2_uri, boy_uri, girl_uri, qr_svg, with_bleed=True)

    tmp_files: list[Path] = []
    html_jobs = {
        "_tmp_v_card.html": build_single_png_html(card_trim),
        "_tmp_v_preview.html": build_preview_html(card_trim),
        "_tmp_v_pdf_exact.html": build_pdf_html(card_trim, 2.0, 3.5, CARD_W, CARD_H),
        "_tmp_v_pdf_bleed.html": build_pdf_html(card_bleed, 2.25, 3.75, BLEED_W, BLEED_H),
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
        card_png = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Vertical_SingleSide.png"
        prev_png = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Vertical_Preview.png"
        exact_pdf = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Vertical_PRINT_Exact_2x3.5in.pdf"
        bleed_pdf = BASE_DIR / "Hugs_and_Giggles_Visiting_Card_Vertical_PRINT_With_Bleed_CropMarks.pdf"

        render_png(driver, port, "_tmp_v_card.html", card_png, CARD_W, CARD_H, scale=2)
        render_png(driver, port, "_tmp_v_preview.html", prev_png, 900, 1260, scale=1)
        render_pdf(driver, port, "_tmp_v_pdf_exact.html", exact_pdf, 2.0, 3.5)
        render_pdf(driver, port, "_tmp_v_pdf_bleed.html", bleed_pdf, 2.25, 3.75)

        print("Saved:", card_png.name, Image.open(card_png).size)
        print("Saved:", prev_png.name, Image.open(prev_png).size)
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
