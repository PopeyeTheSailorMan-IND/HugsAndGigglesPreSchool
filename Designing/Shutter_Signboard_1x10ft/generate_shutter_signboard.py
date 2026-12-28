"""Generate Hugs and Giggles 1 ft x 10 ft Shutter Box Vinyl Signboard previews.

Current mode: normal lightweight JPG previews (4000 x 400 px, exact 1:10 ratio).
Later, after user approval, run with `--300dpi` (or `--option A --300dpi`) to export
print-ready 300 DPI JPGs (36,000 x 3,600 px) — tiled seamlessly via Chrome CDP.
"""

from __future__ import annotations

import argparse
import base64
import shutil
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.graphics.barcode import qr
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"
INTER_FONT_PATH = Path(
    r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf"
)

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)

# Design canvas coordinates (exact 1:10 aspect ratio for 1 ft x 10 ft shutter box)
CANVAS_W = 4000
CANVAS_H = 400

# Colors
NAVY = "#0D2B6B"
ORANGE = "#F97316"
ORANGE_DARK = "#EA580C"
ORANGE_LIGHT = "#FB923C"
YELLOW = "#FACC15"
YELLOW_SOFT = "#FEF08A"
GREEN = "#16A34A"
CREAM = "#FEFCE8"
SKY = "#0EA5E9"
SKY_DARK = "#0284C7"
SKY_LIGHT = "#38BDF8"


def b64_uri(path: Path) -> str:
    data = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def build_qr_svg(url: str, size: int = 240, color: str = NAVY) -> str:
    widget = qr.QrCodeWidget(url, barLevel="M")
    widget.draw()
    modules = widget.qr.modules
    n = len(modules)
    quiet = 2  # crisp quiet zone inside SVG
    total = n + quiet * 2
    cell = size / total
    rects = []
    for r, row in enumerate(modules):
        for c, val in enumerate(row):
            if val:
                x = (c + quiet) * cell
                y = (r + quiet) * cell
                rects.append(
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.35:.2f}" height="{cell + 0.35:.2f}" fill="{color}"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def build_qr_svg_with_logo(url: str, size: int = 240, color: str = NAVY) -> str:
    """Clean high-contrast scannable QR with H&G corner safety — pure standard for max scan reliability."""
    return build_qr_svg(url, size=size, color=color)


# ── Inline crisp SVG icons ──────────────────────────────────────────────────
ICON_PHONE = """<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M6.62 10.79a15.053 15.053 0 006.59 6.59l2.2-2.2a1 1 0 011.01-.24c1.12.37 2.33.57 3.58.57a1 1 0 011 1V20a1 1 0 01-1 1C10.61 21 3 13.39 3 4a1 1 0 011-1h3.5a1 1 0 011 1c0 1.25.2 2.46.57 3.58a1 1 0 01-.24 1.01l-2.21 2.2z" fill="currentColor"/>
</svg>"""

ICON_WHATSAPP = """<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2 22l5.25-1.38a9.9 9.9 0 004.79 1.22h.01c5.46 0 9.91-4.45 9.91-9.91 0-2.65-1.03-5.14-2.9-7.01A9.85 9.85 0 0012.04 2zm5.8 14.01c-.24.68-1.42 1.3-1.95 1.38-.5.08-1.13.11-1.82-.11-.42-.13-.96-.31-1.65-.61-2.9-1.25-4.79-4.18-4.94-4.38-.14-.2-1.18-1.57-1.18-3s.75-2.13 1.02-2.42c.27-.29.59-.36.79-.36h.57c.18 0 .43-.07.67.51.24.59.84 2.04.91 2.19.07.15.12.32.02.52-.1.2-.15.32-.29.49-.15.17-.31.38-.44.51-.15.15-.3.3-.13.6.17.29.76 1.26 1.64 2.04 1.13 1 2.08 1.31 2.37 1.46.29.15.46.12.63-.07.17-.2.73-.85.93-1.14.2-.29.39-.24.66-.15.27.1 1.71.81 2 .95.29.15.49.22.56.34.07.12.07.71-.17 1.39z" fill="currentColor"/>
</svg>"""

ICON_MAIL = """<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M22 6l-10 7L2 6" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

ICON_PIN = """<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5a2.5 2.5 0 110-5 2.5 2.5 0 010 5z" fill="currentColor"/>
</svg>"""

ICON_STAR = """<svg viewBox="0 0 24 24" fill="currentColor" xmlns="http://www.w3.org/2000/svg">
  <path d="M12 2l2.6 5.9 6.4.6-4.8 4.2 1.4 6.3L12 15.8 6.4 19l1.4-6.3L3 8.5l6.4-.6L12 2z"/>
</svg>"""

ICON_HOME_HEART = """<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M3 11.5L12 4l9 7.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M5 10.5V20h14v-9.5" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M12 16.5s-3-1.8-3-3.8a1.65 1.65 0 013-.95 1.65 1.65 0 013 .95c0 2-3 3.8-3 3.8z" fill="#EF4444"/>
</svg>"""

ADDRESS_TEXT = "Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210"
PHONE_TEXT = "+91 85117 41151"
EMAIL_TEXT = "hugsandgigglesahmd@gmail.com"
MOTTO_TEXT = "Play • Learn • Explore • Grow"


def shared_css(scale: float = 1.0) -> str:
    return f"""
@font-face {{
  font-family: 'Inter';
  src: url('_tmp_inter.ttf') format('truetype');
  font-weight: 100 900;
  font-style: normal;
  font-display: block;
}}
* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}
html, body {{
  width: {CANVAS_W}px;
  height: {CANVAS_H}px;
  overflow: hidden;
  font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  background: #FFFFFF;
  -webkit-font-smoothing: antialiased;
  text-rendering: geometricPrecision;
}}
.board {{
  position: relative;
  width: {CANVAS_W}px;
  height: {CANVAS_H}px;
  overflow: hidden;
}}
.mascot {{
  object-fit: contain;
  user-select: none;
  filter: drop-shadow(0 6px 10px rgba(13, 43, 107, 0.22));
}}
.mascot-sticker {{
  filter:
    drop-shadow(0 0 2px #FFFFFF)
    drop-shadow(0 0 3px #FFFFFF)
    drop-shadow(0 8px 14px rgba(13, 43, 107, 0.25));
}}
.logo-img {{
  object-fit: contain;
  display: block;
}}
.qr-card {{
  background: #FFFFFF;
  border-radius: 22px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 26px rgba(13, 43, 107, 0.26);
  position: relative;
  z-index: 20;
}}
.qr-svg-wrap {{
  display: flex;
  align-items: center;
  justify-content: center;
  line-height: 0;
}}
.qr-svg-wrap svg {{
  display: block;
}}
.star-deco {{
  position: absolute;
  pointer-events: none;
}}
"""


def option_a_html(logo_uri: str, boy_uri: str, girl_uri: str, qr_svg: str) -> str:
    """Option A — Smooth Wave Split: White Logo Island + Sky Blue Programmes + Orange Contact & QR."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Option A — Wave Split</title>
<style>
{shared_css()}
.board {{
  background: linear-gradient(120deg, #0284C7 0%, #0EA5E9 45%, #38BDF8 100%);
}}
/* Subtle playful dots on sky area */
.dots-sky {{
  position: absolute;
  left: 1120px; top: 0; width: 1700px; height: 400px;
  background-image: radial-gradient(rgba(255,255,255,0.20) 2.2px, transparent 2.2px);
  background-size: 38px 38px;
  pointer-events: none;
}}
/* Full-height decorative SVG background waves */
.bg-waves {{
  position: absolute;
  inset: 0;
  width: 4000px;
  height: 400px;
  z-index: 2;
  pointer-events: none;
}}
/* Top & bottom ultra-thin sunny accent trim */
.trim-top {{
  position: absolute; left: 0; right: 0; top: 0; height: 8px;
  background: linear-gradient(90deg, {ORANGE} 0%, {YELLOW} 35%, #FFFFFF 55%, {YELLOW} 78%, {NAVY} 100%);
  z-index: 30;
}}
.trim-bot {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 8px;
  background: linear-gradient(90deg, {NAVY} 0%, {GREEN} 28%, {YELLOW} 60%, {NAVY} 100%);
  z-index: 30;
}}
/* LEFT: White Brand Island with Logo + Mascots */
.brand-zone {{
  position: absolute;
  left: 28px; top: 22px; width: 1120px; height: 356px;
  z-index: 12;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.boy-a {{
  width: 248px; height: 318px;
  margin-left: 8px;
  margin-top: 12px;
  transform: rotate(-3deg);
}}
.girl-a {{
  width: 248px; height: 320px;
  margin-right: -12px;
  margin-top: 10px;
  transform: rotate(3deg);
}}
.logo-stack-a {{
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  padding: 0 8px;
}}
.logo-stack-a .logo-img {{
  width: 600px;
  height: auto;
  max-height: 228px;
}}
.motto-pill-a {{
  margin-top: 14px;
  background: {NAVY};
  color: #FFFFFF;
  font-size: 21px;
  font-weight: 800;
  letter-spacing: 2.2px;
  text-transform: uppercase;
  padding: 8px 26px;
  border-radius: 999px;
  box-shadow: 0 4px 10px rgba(13,43,107,0.18);
  white-space: nowrap;
}}
.motto-pill-a span {{
  color: {YELLOW};
  margin: 0 4px;
}}

/* CENTER: Sky Blue Programmes & Address Zone */
.center-zone {{
  position: absolute;
  left: 1255px; top: 24px; width: 1470px; height: 352px;
  z-index: 14;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 22px;
}}
.eyebrow-row {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 20px;
}}
.eyebrow-main {{
  color: #FFFFFF;
  font-size: 46px;
  font-weight: 900;
  letter-spacing: 2px;
  text-transform: uppercase;
  text-shadow: 0 3px 0 rgba(13,43,107,0.30);
  white-space: nowrap;
}}
.eyebrow-badge {{
  display: inline-flex;
  align-items: center;
  gap: 9px;
  background: {YELLOW};
  color: {NAVY};
  font-size: 28px;
  font-weight: 900;
  letter-spacing: 1px;
  text-transform: uppercase;
  padding: 8px 24px;
  border-radius: 999px;
  box-shadow: 0 4px 0 rgba(13,43,107,0.22);
  white-space: nowrap;
}}
.eyebrow-badge svg {{
  width: 28px; height: 28px; color: {NAVY};
}}
.prog-row {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  flex-wrap: nowrap;
}}
.prog-pill {{
  background: #FFFFFF;
  color: {NAVY};
  font-size: 36px;
  font-weight: 900;
  padding: 15px 30px;
  border-radius: 20px;
  box-shadow: 0 6px 0 rgba(13,43,107,0.22);
  letter-spacing: 0.2px;
  white-space: nowrap;
}}
.prog-pill.p-green {{ border-bottom: 6px solid {GREEN}; }}
.prog-pill.p-orange {{ border-bottom: 6px solid {ORANGE}; }}
.prog-pill.p-sky {{ border-bottom: 6px solid {NAVY}; }}
.prog-pill.p-pink {{ border-bottom: 6px solid #EC4899; }}
.prog-pill.p-daycare {{
  background: {NAVY};
  color: {YELLOW};
  border-bottom: 6px solid {ORANGE};
  box-shadow: 0 6px 0 rgba(234,88,12,0.55);
  display: inline-flex;
  align-items: center;
  gap: 11px;
}}
.prog-pill.p-daycare .dc-dot {{
  width: 14px; height: 14px; border-radius: 50%; background: {ORANGE};
}}
.addr-bar {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 13px;
  background: rgba(13, 43, 107, 0.90);
  color: #FFFFFF;
  padding: 12px 30px;
  border-radius: 16px;
  font-size: 29px;
  font-weight: 700;
  letter-spacing: 0.1px;
  white-space: nowrap;
  width: fit-content;
  box-shadow: 0 5px 14px rgba(13,43,107,0.24);
}}
.addr-bar svg {{
  width: 30px; height: 30px; color: {YELLOW}; flex-shrink: 0;
}}

/* RIGHT: Orange Contact + Large QR Zone */
.right-zone {{
  position: absolute;
  left: 2825px; top: 20px; width: 1135px; height: 360px;
  z-index: 15;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
}}
.contact-col {{
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;
  flex: 1;
}}
.call-label {{
  display: inline-flex;
  align-items: center;
  gap: 10px;
  background: rgba(255,255,255,0.22);
  border: 2px solid rgba(255,255,255,0.70);
  color: #FFFFFF;
  font-size: 24px;
  font-weight: 800;
  letter-spacing: 1.8px;
  text-transform: uppercase;
  padding: 7px 22px;
  border-radius: 999px;
  width: fit-content;
}}
.call-label svg {{ width: 24px; height: 24px; }}
.phone-big {{
  display: flex;
  align-items: center;
  gap: 18px;
  background: #FFFFFF;
  color: {NAVY};
  padding: 15px 34px 15px 18px;
  border-radius: 22px;
  font-size: 64px;
  font-weight: 900;
  letter-spacing: -0.6px;
  box-shadow: 0 7px 0 rgba(13,43,107,0.26);
  white-space: nowrap;
  width: fit-content;
}}
.phone-icon-circle {{
  width: 66px; height: 66px;
  border-radius: 50%;
  background: {GREEN};
  color: #FFFFFF;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}}
.phone-icon-circle svg {{ width: 38px; height: 38px; }}
.email-pill {{
  display: inline-flex;
  align-items: center;
  gap: 14px;
  background: {NAVY};
  color: #FFFFFF;
  padding: 13px 28px;
  border-radius: 16px;
  font-size: 32px;
  font-weight: 700;
  white-space: nowrap;
  width: fit-content;
  box-shadow: 0 5px 0 rgba(13,43,107,0.28);
}}
.email-pill svg {{ width: 32px; height: 32px; color: {YELLOW}; flex-shrink: 0; }}
.qr-card-a {{
  width: 284px;
  height: 326px;
  padding: 12px 12px 10px 12px;
  border: 5px solid {NAVY};
  flex-shrink: 0;
}}
.qr-caption {{
  margin-top: 7px;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  background: {GREEN};
  color: #FFFFFF;
  font-size: 19px;
  font-weight: 900;
  letter-spacing: 0.9px;
  text-transform: uppercase;
  padding: 5px 16px;
  border-radius: 999px;
  white-space: nowrap;
}}
.qr-caption svg {{ width: 19px; height: 19px; }}
</style>
</head>
<body>
<div class="board">
  <div class="dots-sky"></div>

  <!-- Crisp Vector S-Wave Splits -->
  <svg class="bg-waves" viewBox="0 0 4000 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
    <defs>
      <linearGradient id="orangeGradA" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#EA580C"/>
        <stop offset="55%" stop-color="#F97316"/>
        <stop offset="100%" stop-color="#FB923C"/>
      </linearGradient>
      <radialGradient id="sunGlowA" cx="0.88" cy="0.2" r="0.35">
        <stop offset="0%" stop-color="#FDE047" stop-opacity="0.35"/>
        <stop offset="100%" stop-color="#F97316" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="whiteGradA" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#FFFFFF"/>
        <stop offset="100%" stop-color="#FEFCE8"/>
      </linearGradient>
    </defs>

    <!-- Playful clouds in sky zone -->
    <g fill="#FFFFFF" opacity="0.20">
      <circle cx="1480" cy="70" r="56"/><circle cx="1540" cy="58" r="68"/><circle cx="1605" cy="74" r="50"/>
      <circle cx="2420" cy="54" r="46"/><circle cx="2470" cy="40" r="62"/><circle cx="2530" cy="58" r="48"/>
      <circle cx="1980" cy="365" r="52"/><circle cx="2045" cy="350" r="62"/><circle cx="2115" cy="368" r="48"/>
    </g>

    <!-- Left Orange Ribbon Accent Edge behind white island -->
    <path d="M 0,0 L 1222,0 C 1278,118 1192,272 1246,400 L 0,400 Z" fill="#FACC15"/>
    <path d="M 0,0 L 1200,0 C 1256,118 1170,272 1224,400 L 0,400 Z" fill="#F97316"/>
    <!-- Left Pure White Brand Island -->
    <path d="M 0,0 L 1176,0 C 1232,118 1146,272 1200,400 L 0,400 Z" fill="url(#whiteGradA)"/>

    <!-- Right Wave into Orange Contact Zone -->
    <path d="M 2772,0 C 2714,132 2812,268 2746,400 L 4000,400 L 4000,0 Z" fill="#FACC15"/>
    <path d="M 2792,0 C 2734,132 2832,268 2766,400 L 4000,400 L 4000,0 Z" fill="#FFFFFF"/>
    <path d="M 2808,0 C 2750,132 2848,268 2782,400 L 4000,400 L 4000,0 Z" fill="url(#orangeGradA)"/>
    <path d="M 2808,0 C 2750,132 2848,268 2782,400 L 4000,400 L 4000,0 Z" fill="url(#sunGlowA)"/>

    <!-- Decorative corner rings on orange -->
    <circle cx="3940" cy="40" r="95" fill="none" stroke="#FFFFFF" stroke-opacity="0.14" stroke-width="18"/>
    <circle cx="2900" cy="390" r="88" fill="#FFFFFF" opacity="0.10"/>

    <!-- Cute stars in sky -->
    <g fill="#FACC15" opacity="0.95">
      <polygon points="1262,62 1268,78 1285,79 1272,90 1276,106 1262,97 1248,106 1252,90 1239,79 1256,78"/>
      <polygon points="2696,310 2701,323 2715,324 2704,333 2708,346 2696,339 2684,346 2688,333 2677,324 2691,323"/>
    </g>
    <g fill="#FFFFFF" opacity="0.80">
      <circle cx="2685" cy="95" r="9"/>
      <circle cx="1310" cy="340" r="7"/>
      <circle cx="2225" cy="52" r="7"/>
    </g>
  </svg>

  <div class="trim-top"></div>
  <div class="trim-bot"></div>

  <!-- LEFT: Logo with Mascots -->
  <div class="brand-zone">
    <img src="{boy_uri}" class="mascot mascot-sticker boy-a" alt="Boy Mascot"/>
    <div class="logo-stack-a">
      <img src="{logo_uri}" class="logo-img" alt="Hugs and Giggles"/>
      <div class="motto-pill-a">Play <span>•</span> Learn <span>•</span> Explore <span>•</span> Grow</div>
    </div>
    <img src="{girl_uri}" class="mascot mascot-sticker girl-a" alt="Girl Mascot"/>
  </div>

  <!-- CENTER: Programmes + Address -->
  <div class="center-zone">
    <div class="eyebrow-row">
      <div class="eyebrow-main">Pre-Primary School</div>
      <div class="eyebrow-badge">{ICON_HOME_HEART} &amp; Day Care Facility</div>
    </div>
    <div class="prog-row">
      <div class="prog-pill p-green">Playgroup</div>
      <div class="prog-pill p-orange">Nursery</div>
      <div class="prog-pill p-sky">Junior KG</div>
      <div class="prog-pill p-pink">Senior KG</div>
      <div class="prog-pill p-daycare"><span class="dc-dot"></span>Day Care</div>
    </div>
    <div class="addr-bar">{ICON_PIN}<span>{ADDRESS_TEXT}</span></div>
  </div>

  <!-- RIGHT: Contact + Email + Large WhatsApp QR -->
  <div class="right-zone">
    <div class="contact-col">
      <div class="call-label">{ICON_PHONE}<span>Call / WhatsApp For Admissions</span></div>
      <div class="phone-big">
        <div class="phone-icon-circle">{ICON_WHATSAPP}</div>
        <span>{PHONE_TEXT}</span>
      </div>
      <div class="email-pill">{ICON_MAIL}<span>{EMAIL_TEXT}</span></div>
    </div>
    <div class="qr-card qr-card-a">
      <div class="qr-svg-wrap">{qr_svg}</div>
      <div class="qr-caption">{ICON_WHATSAPP}<span>Scan WhatsApp</span></div>
    </div>
  </div>
</div>
</body>
</html>"""


def option_b_html(logo_uri: str, boy_uri: str, girl_uri: str, qr_svg: str) -> str:
    """Option B — Dynamic Diagonal Split: Orange Left Brand Zone + Sky Blue Center Grid + Orange QR Cap."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Option B — Diagonal Split</title>
<style>
{shared_css()}
.board {{
  background: linear-gradient(105deg, #0284C7 0%, #0EA5E9 58%, #38BDF8 100%);
}}
.bg-shapes {{
  position: absolute; inset: 0; width: 4000px; height: 400px; z-index: 2; pointer-events: none;
}}
.trim-bar-top {{
  position: absolute; left: 0; right: 0; top: 0; height: 9px;
  background: {NAVY}; z-index: 30;
}}
.trim-bar-bot {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 9px;
  background: {YELLOW}; z-index: 30;
}}

/* LEFT: Orange zone with crisp White Rounded Logo Card + Flanking Mascots */
.left-b {{
  position: absolute;
  left: 24px; top: 18px; width: 1260px; height: 364px;
  z-index: 12;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.boy-b {{
  width: 244px; height: 316px;
  margin-left: 2px;
  margin-top: 20px;
  transform: rotate(-4deg);
  z-index: 15;
}}
.girl-b {{
  width: 246px; height: 318px;
  margin-right: 0;
  margin-top: 16px;
  transform: rotate(3deg);
  z-index: 15;
}}
.logo-capsule-b {{
  flex: 1;
  background: #FFFFFF;
  border-radius: 34px;
  padding: 20px 28px 16px 28px;
  margin: 0 -18px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 12px 28px rgba(13,43,107,0.24), 0 0 0 5px {YELLOW};
  z-index: 13;
}}
.logo-capsule-b .logo-img {{
  width: 660px;
  height: auto;
  max-height: 224px;
}}
.logo-sub-b {{
  margin-top: 8px;
  font-size: 20px;
  font-weight: 800;
  letter-spacing: 3px;
  color: {NAVY};
  text-transform: uppercase;
  white-space: nowrap;
}}
.logo-sub-b b {{ color: {ORANGE}; }}

/* CENTER: Structured High-Readability Sky Blue Zone */
.center-b {{
  position: absolute;
  left: 1415px; top: 24px; width: 2025px; height: 352px;
  z-index: 14;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 18px;
}}
.row-prog-b {{
  display: flex;
  align-items: center;
  gap: 14px;
}}
.prog-tag-label {{
  background: {ORANGE};
  color: #FFFFFF;
  font-size: 23px;
  font-weight: 900;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  padding: 12px 22px;
  border-radius: 14px;
  box-shadow: 0 5px 0 rgba(13,43,107,0.25);
  white-space: nowrap;
}}
.prog-strip-b {{
  flex: 1;
  background: #FFFFFF;
  border-radius: 18px;
  padding: 12px 30px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 6px 0 rgba(13,43,107,0.22);
}}
.prog-item-b {{
  font-size: 36px;
  font-weight: 900;
  color: {NAVY};
  letter-spacing: 0.2px;
  white-space: nowrap;
}}
.prog-item-b.dc {{
  color: {ORANGE_DARK};
}}
.prog-sep-b {{
  width: 11px; height: 11px; border-radius: 50%; background: {ORANGE};
}}
.row-contact-b {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
}}
.phone-pill-b {{
  display: inline-flex;
  align-items: center;
  gap: 18px;
  background: {YELLOW};
  color: {NAVY};
  padding: 12px 38px 12px 16px;
  border-radius: 999px;
  font-size: 64px;
  font-weight: 900;
  letter-spacing: -0.6px;
  box-shadow: 0 7px 0 {NAVY};
  white-space: nowrap;
}}
.phone-pill-b .wa-round {{
  width: 68px; height: 68px; border-radius: 50%;
  background: {GREEN}; color: #FFFFFF;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}}
.phone-pill-b .wa-round svg {{ width: 40px; height: 40px; }}
.email-card-b {{
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  background: {NAVY};
  color: #FFFFFF;
  padding: 18px 34px;
  border-radius: 22px;
  font-size: 44px;
  font-weight: 800;
  box-shadow: 0 7px 0 rgba(13,43,107,0.35);
  white-space: nowrap;
}}
.email-card-b svg {{ width: 42px; height: 42px; color: {YELLOW}; flex-shrink: 0; }}
.row-addr-b {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 14px;
  background: rgba(255,255,255,0.96);
  color: {NAVY};
  padding: 12px 32px;
  border-radius: 16px;
  font-size: 35px;
  font-weight: 800;
  box-shadow: 0 4px 12px rgba(13,43,107,0.16);
  white-space: nowrap;
}}
.row-addr-b svg {{ width: 34px; height: 34px; color: {ORANGE_DARK}; flex-shrink: 0; }}

/* RIGHT: Bold Orange Angled QR Cap */
.right-b {{
  position: absolute;
  right: 36px; top: 20px; width: 380px; height: 360px;
  z-index: 16;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}}
.qr-card-b {{
  width: 292px;
  height: 334px;
  padding: 12px 12px 10px 12px;
  border: 6px solid {NAVY};
}}
.qr-label-b {{
  margin-top: 8px;
  display: inline-flex; align-items: center; gap: 7px;
  background: {NAVY}; color: {YELLOW};
  font-size: 19px; font-weight: 900; letter-spacing: 1px;
  text-transform: uppercase;
  padding: 5px 18px;
  border-radius: 999px;
  white-space: nowrap;
}}
.qr-label-b svg {{ width: 19px; height: 19px; color: #4ADE80; }}
</style>
</head>
<body>
<div class="board">
  <svg class="bg-shapes" viewBox="0 0 4000 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
    <defs>
      <linearGradient id="orangeGradB" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#EA580C"/>
        <stop offset="60%" stop-color="#F97316"/>
        <stop offset="100%" stop-color="#FB923C"/>
      </linearGradient>
      <linearGradient id="orangeGradBRight" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#F97316"/>
        <stop offset="100%" stop-color="#EA580C"/>
      </linearGradient>
      <pattern id="diagHatch" width="28" height="28" patternTransform="rotate(25)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="28" stroke="#FFFFFF" stroke-width="5" stroke-opacity="0.09"/>
      </pattern>
    </defs>

    <!-- Subtle sky stripes -->
    <rect x="1300" y="0" width="2300" height="400" fill="url(#diagHatch)"/>
    <!-- Clouds -->
    <g fill="#FFFFFF" opacity="0.16">
      <circle cx="1950" cy="40" r="65"/><circle cx="2020" cy="28" r="78"/><circle cx="2095" cy="48" r="55"/>
      <circle cx="3180" cy="380" r="70"/><circle cx="3260" cy="365" r="82"/><circle cx="3340" cy="385" r="60"/>
    </g>

    <!-- Left Orange Diagonal Wedge with Yellow + White Double Slash -->
    <polygon points="0,0 1398,0 1314,400 0,400" fill="#0D2B6B" opacity="0.18"/>
    <polygon points="0,0 1384,0 1300,400 0,400" fill="#FACC15"/>
    <polygon points="0,0 1362,0 1278,400 0,400" fill="#FFFFFF"/>
    <polygon points="0,0 1344,0 1260,400 0,400" fill="url(#orangeGradB)"/>

    <!-- Playful sunburst rays behind left logo -->
    <g fill="#FFFFFF" opacity="0.11">
      <polygon points="640,200 100,0 260,0"/>
      <polygon points="640,200 500,0 680,0"/>
      <polygon points="640,200 940,0 1120,0"/>
      <polygon points="640,200 1240,120 1240,270"/>
      <polygon points="640,200 160,400 340,400"/>
      <polygon points="640,200 660,400 840,400"/>
    </g>

    <!-- Right Orange Diagonal Cap for QR -->
    <polygon points="3542,0 4000,0 4000,400 3458,400" fill="#FACC15"/>
    <polygon points="3564,0 4000,0 4000,400 3480,400" fill="#FFFFFF"/>
    <polygon points="3582,0 4000,0 4000,400 3498,400" fill="url(#orangeGradBRight)"/>
    <circle cx="3940" cy="360" r="110" fill="#FFFFFF" opacity="0.12"/>
  </svg>

  <div class="trim-bar-top"></div>
  <div class="trim-bar-bot"></div>

  <!-- LEFT: Orange Brand Zone + White Capsule Logo + Both Mascots -->
  <div class="left-b">
    <img src="{boy_uri}" class="mascot mascot-sticker boy-b" alt="Boy Mascot"/>
    <div class="logo-capsule-b">
      <img src="{logo_uri}" class="logo-img" alt="Hugs and Giggles"/>
      <div class="logo-sub-b">Pre-Primary School <b>•</b> Day Care</div>
    </div>
    <img src="{girl_uri}" class="mascot mascot-sticker girl-b" alt="Girl Mascot"/>
  </div>

  <!-- CENTER: Programmes, Phone, Email & Address -->
  <div class="center-b">
    <div class="row-prog-b">
      <div class="prog-tag-label">Programmes</div>
      <div class="prog-strip-b">
        <span class="prog-item-b">Playgroup</span>
        <span class="prog-sep-b"></span>
        <span class="prog-item-b">Nursery</span>
        <span class="prog-sep-b"></span>
        <span class="prog-item-b">Junior KG</span>
        <span class="prog-sep-b"></span>
        <span class="prog-item-b">Senior KG</span>
        <span class="prog-sep-b"></span>
        <span class="prog-item-b dc">Day Care</span>
      </div>
    </div>

    <div class="row-contact-b">
      <div class="phone-pill-b">
        <div class="wa-round">{ICON_WHATSAPP}</div>
        <span>{PHONE_TEXT}</span>
      </div>
      <div class="email-card-b">{ICON_MAIL}<span>{EMAIL_TEXT}</span></div>
    </div>

    <div class="row-addr-b">{ICON_PIN}<span>{ADDRESS_TEXT}</span></div>
  </div>

  <!-- RIGHT: Large Crisp QR Card -->
  <div class="right-b">
    <div class="qr-card qr-card-b">
      <div class="qr-svg-wrap">{qr_svg}</div>
      <div class="qr-label-b">{ICON_WHATSAPP}<span>Scan WhatsApp</span></div>
    </div>
  </div>
</div>
</body>
</html>"""


def option_c_html(logo_uri: str, boy_uri: str, girl_uri: str, qr_svg: str) -> str:
    """Option C — Clean Tri-Zone Showcase: Orange Brand Hero + Crisp White Programmes/Address + Sky Blue Contact & QR."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Option C — Tri-Zone Showcase</title>
<style>
{shared_css()}
.board {{
  background: linear-gradient(180deg, #FFFFFF 0%, #FEFCE8 100%);
}}
.bg-tri {{
  position: absolute; inset: 0; width: 4000px; height: 400px; z-index: 2; pointer-events: none;
}}
.edge-top {{
  position: absolute; left: 0; right: 0; top: 0; height: 10px;
  background: linear-gradient(90deg, {NAVY} 0%, {ORANGE} 32%, {YELLOW} 52%, {SKY} 72%, {NAVY} 100%);
  z-index: 30;
}}
.edge-bot {{
  position: absolute; left: 0; right: 0; bottom: 0; height: 10px;
  background: linear-gradient(90deg, {YELLOW} 0%, {NAVY} 32%, {ORANGE} 52%, {GREEN} 72%, {YELLOW} 100%);
  z-index: 30;
}}

/* LEFT: Warm Orange Brand Hero */
.zone-left-c {{
  position: absolute;
  left: 16px; top: 18px; width: 1264px; height: 364px;
  z-index: 12;
  display: flex;
  align-items: center;
  justify-content: space-between;
}}
.boy-c {{
  width: 214px; height: 282px;
  margin-top: 32px;
  margin-left: 2px;
  transform: rotate(-3deg);
  z-index: 15;
}}
.girl-c {{
  width: 216px; height: 284px;
  margin-top: 26px;
  margin-right: 0;
  transform: rotate(3deg);
  z-index: 15;
}}
.logo-white-c {{
  flex: 1;
  height: 336px;
  background: #FFFFFF;
  border-radius: 30px;
  padding: 16px 22px 12px 22px;
  margin: 0 -18px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 10px 24px rgba(13,43,107,0.22);
  z-index: 13;
}}
.logo-white-c .logo-img {{
  width: 825px;
  height: auto;
  max-height: 266px;
}}
.motto-c {{
  margin-top: 8px;
  color: {NAVY};
  font-size: 21px;
  font-weight: 800;
  letter-spacing: 2.2px;
  text-transform: uppercase;
  white-space: nowrap;
}}
.motto-c span {{ color: {ORANGE}; margin: 0 5px; }}

/* CENTER: Ultra-Clean White Stage (Maximum contrast & BIG readability!) */
.zone-center-c {{
  position: absolute;
  left: 1326px; top: 18px; width: 1476px; height: 364px;
  z-index: 14;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 17px;
  text-align: center;
}}
.title-c {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 22px;
}}
.title-main-c {{
  font-size: 68px;
  font-weight: 900;
  color: {NAVY};
  letter-spacing: 0.6px;
  text-transform: uppercase;
  line-height: 1.02;
  white-space: nowrap;
}}
.title-dc-c {{
  background: {ORANGE};
  color: #FFFFFF;
  font-size: 33px;
  font-weight: 900;
  letter-spacing: 0.7px;
  text-transform: uppercase;
  padding: 9px 26px;
  border-radius: 999px;
  box-shadow: 0 5px 0 {ORANGE_DARK};
  white-space: nowrap;
}}
.prog-grid-c {{
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 15px;
}}
.pchip {{
  font-size: 41px;
  font-weight: 900;
  padding: 14px 28px;
  border-radius: 18px;
  color: #FFFFFF;
  white-space: nowrap;
  box-shadow: 0 6px 0 rgba(13,43,107,0.18);
}}
.pchip.c1 {{ background: {GREEN}; }}
.pchip.c2 {{ background: {ORANGE}; }}
.pchip.c3 {{ background: {SKY_DARK}; }}
.pchip.c4 {{ background: #DB2777; }}
.pchip.c5 {{ background: {NAVY}; color: {YELLOW}; }}
.addr-c {{
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  background: #F1F5F9;
  border: 2.5px solid #CBD5E1;
  color: {NAVY};
  padding: 11px 28px;
  border-radius: 15px;
  font-size: 31px;
  font-weight: 800;
  letter-spacing: -0.1px;
  white-space: nowrap;
}}
.addr-c svg {{ width: 32px; height: 32px; color: {ORANGE_DARK}; flex-shrink: 0; }}

/* RIGHT: Sky Blue Contact + Huge QR */
.zone-right-c {{
  position: absolute;
  left: 2855px; top: 20px; width: 1110px; height: 360px;
  z-index: 15;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 26px;
}}
.contact-c {{
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 18px;
  flex: 1;
}}
.call-tag-c {{
  font-size: 27px;
  font-weight: 900;
  letter-spacing: 2px;
  color: {YELLOW_SOFT};
  text-transform: uppercase;
  text-shadow: 0 2px 6px rgba(13,43,107,0.38);
}}
.phone-c {{
  display: inline-flex;
  align-items: center;
  gap: 18px;
  background: #FFFFFF;
  color: {NAVY};
  padding: 15px 36px 15px 18px;
  border-radius: 24px;
  font-size: 64px;
  font-weight: 900;
  letter-spacing: -0.6px;
  box-shadow: 0 7px 0 {NAVY};
  white-space: nowrap;
  width: fit-content;
}}
.phone-c .ico {{
  width: 66px; height: 66px; border-radius: 50%;
  background: {GREEN}; color: #FFFFFF;
  display: flex; align-items: center; justify-content: center;
}}
.phone-c .ico svg {{ width: 38px; height: 38px; }}
.email-c {{
  display: inline-flex;
  align-items: center;
  gap: 14px;
  background: {NAVY};
  color: #FFFFFF;
  padding: 13px 28px;
  border-radius: 16px;
  font-size: 32px;
  font-weight: 700;
  white-space: nowrap;
  width: fit-content;
  box-shadow: 0 5px 0 rgba(13,43,107,0.30);
}}
.email-c svg {{ width: 32px; height: 32px; color: {YELLOW}; flex-shrink: 0; }}
.qr-card-c {{
  width: 290px;
  height: 332px;
  padding: 12px 12px 10px 12px;
  border: 5px solid {YELLOW};
  box-shadow: 0 10px 26px rgba(13,43,107,0.34);
  flex-shrink: 0;
}}
.qr-cap-c {{
  margin-top: 7px;
  display: inline-flex; align-items: center; gap: 7px;
  background: {ORANGE}; color: #FFFFFF;
  font-size: 19px; font-weight: 900; letter-spacing: 0.9px;
  text-transform: uppercase;
  padding: 5px 16px; border-radius: 999px;
  white-space: nowrap;
}}
.qr-cap-c svg {{ width: 19px; height: 19px; }}
</style>
</head>
<body>
<div class="board">
  <svg class="bg-tri" viewBox="0 0 4000 400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
    <defs>
      <linearGradient id="orangeGradC" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#EA580C"/>
        <stop offset="60%" stop-color="#F97316"/>
        <stop offset="100%" stop-color="#FB923C"/>
      </linearGradient>
      <linearGradient id="skyGradC" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#0284C7"/>
        <stop offset="55%" stop-color="#0EA5E9"/>
        <stop offset="100%" stop-color="#38BDF8"/>
      </linearGradient>
    </defs>

    <!-- Soft dots on center cream band -->
    <pattern id="creamDots" width="44" height="44" patternUnits="userSpaceOnUse">
      <circle cx="22" cy="22" r="2.2" fill="#0EA5E9" opacity="0.11"/>
    </pattern>
    <rect x="1220" y="0" width="1600" height="400" fill="url(#creamDots)"/>

    <!-- LEFT Orange Panel with playful arc -->
    <path d="M 0,0 L 1288,0 Q 1340,200 1288,400 L 0,400 Z" fill="#FACC15"/>
    <path d="M 0,0 L 1270,0 Q 1322,200 1270,400 L 0,400 Z" fill="url(#orangeGradC)"/>
    <circle cx="140" cy="40" r="105" fill="#FFFFFF" opacity="0.12"/>
    <circle cx="1180" cy="360" r="85" fill="#FFFFFF" opacity="0.11"/>

    <!-- RIGHT Sky Blue Panel with playful arc -->
    <path d="M 2822,0 Q 2772,200 2822,400 L 4000,400 L 4000,0 Z" fill="#FACC15"/>
    <path d="M 2840,0 Q 2790,200 2840,400 L 4000,400 L 4000,0 Z" fill="url(#skyGradC)"/>
    <circle cx="3900" cy="50" r="110" fill="#FFFFFF" opacity="0.12"/>
    <circle cx="2950" cy="370" r="95" fill="#FFFFFF" opacity="0.11"/>

    <!-- Tiny accent sparkles on center white -->
    <g fill="#FACC15">
      <circle cx="1340" cy="48" r="8"/>
      <circle cx="2774" cy="352" r="9"/>
    </g>
    <g fill="#F97316" opacity="0.75">
      <circle cx="2780" cy="56" r="6"/>
      <circle cx="1338" cy="348" r="6"/>
    </g>
  </svg>

  <div class="edge-top"></div>
  <div class="edge-bot"></div>

  <!-- LEFT: Orange Logo + Mascots -->
  <div class="zone-left-c">
    <img src="{boy_uri}" class="mascot mascot-sticker boy-c" alt="Boy Mascot"/>
    <div class="logo-white-c">
      <img src="{logo_uri}" class="logo-img" alt="Hugs and Giggles"/>
      <div class="motto-c">Play <span>•</span> Learn <span>•</span> Explore <span>•</span> Grow</div>
    </div>
    <img src="{girl_uri}" class="mascot mascot-sticker girl-c" alt="Girl Mascot"/>
  </div>

  <!-- CENTER: Crisp White Programmes & Address -->
  <div class="zone-center-c">
    <div class="title-c">
      <div class="title-main-c">Pre-Primary School</div>
      <div class="title-dc-c">&amp; Day Care Facility</div>
    </div>
    <div class="prog-grid-c">
      <div class="pchip c1">Playgroup</div>
      <div class="pchip c2">Nursery</div>
      <div class="pchip c3">Junior KG</div>
      <div class="pchip c4">Senior KG</div>
      <div class="pchip c5">Day Care</div>
    </div>
    <div class="addr-c">{ICON_PIN}<span>{ADDRESS_TEXT}</span></div>
  </div>

  <!-- RIGHT: Sky Blue Contact + Large WhatsApp QR -->
  <div class="zone-right-c">
    <div class="contact-c">
      <div class="call-tag-c">Call / WhatsApp For Admissions</div>
      <div class="phone-c">
        <div class="ico">{ICON_WHATSAPP}</div>
        <span>{PHONE_TEXT}</span>
      </div>
      <div class="email-c">{ICON_MAIL}<span>{EMAIL_TEXT}</span></div>
    </div>
    <div class="qr-card qr-card-c">
      <div class="qr-svg-wrap">{qr_svg}</div>
      <div class="qr-cap-c">{ICON_WHATSAPP}<span>Scan WhatsApp</span></div>
    </div>
  </div>
</div>
</body>
</html>"""


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const done = arguments[arguments.length - 1];
        document.fonts.ready.then(() => {
            const imgs = Array.from(document.images);
            Promise.all(imgs.map(img => img.complete ? Promise.resolve() : new Promise(res => {
                img.onload = res; img.onerror = res;
            }))).then(() => setTimeout(done, 180));
        });
        """
    )


def render_preview_jpg(driver, port: int, html_name: str, out_jpg: Path) -> None:
    driver.set_window_size(CANVAS_W + 40, CANVAS_H + 140)
    driver.get(f"http://127.0.0.1:{port}/{html_name}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd(
        "Page.captureScreenshot",
        {
            "format": "png",
            "fromSurface": True,
            "clip": {"x": 0, "y": 0, "width": CANVAS_W, "height": CANVAS_H, "scale": 1},
        },
    )
    tmp_png = out_jpg.with_suffix(".tmp.png")
    tmp_png.write_bytes(base64.b64decode(shot["data"]))
    im = Image.open(tmp_png).convert("RGB")
    im.save(out_jpg, "JPEG", quality=93, optimize=True, subsampling=0)
    tmp_png.unlink(missing_ok=True)
    print(f"Saved preview JPG: {out_jpg.name}  ({im.size[0]}x{im.size[1]} px, {out_jpg.stat().st_size // 1024} KB)")


def render_300dpi_jpg(driver, port: int, html_name: str, out_jpg: Path) -> None:
    """Export true 120 x 12 in @ 300 DPI = 36,000 x 3,600 px by tiling 9x scale clips."""
    scale = 9.0  # 4000 * 9 = 36,000 px, 400 * 9 = 3,600 px
    tile_css_w = 1000  # 4 tiles -> each tile 9,000 x 3,600 px
    full_w = int(CANVAS_W * scale)
    full_h = int(CANVAS_H * scale)
    driver.set_window_size(CANVAS_W + 40, CANVAS_H + 140)
    driver.get(f"http://127.0.0.1:{port}/{html_name}")
    wait_for_fonts(driver)

    canvas = Image.new("RGB", (full_w, full_h), (255, 255, 255))
    for i in range(0, CANVAS_W, tile_css_w):
        w_css = min(tile_css_w, CANVAS_W - i)
        shot = driver.execute_cdp_cmd(
            "Page.captureScreenshot",
            {
                "format": "png",
                "fromSurface": True,
                "clip": {"x": i, "y": 0, "width": w_css, "height": CANVAS_H, "scale": scale},
            },
        )
        tmp_tile = out_jpg.with_name(f"_tmp_tile_{i}.png")
        tmp_tile.write_bytes(base64.b64decode(shot["data"]))
        tile_im = Image.open(tmp_tile).convert("RGB")
        canvas.paste(tile_im, (int(i * scale), 0))
        tmp_tile.unlink(missing_ok=True)
        print(f"  rendered tile x={i}..{i+w_css} ({tile_im.size[0]}x{tile_im.size[1]})")

    canvas.save(out_jpg, "JPEG", quality=92, dpi=(300, 300), subsampling=0)
    print(f"Saved 300 DPI JPG: {out_jpg.name}  ({full_w}x{full_h} px, {out_jpg.stat().st_size / (1024*1024):.1f} MB)")


def build_comparison_sheet(entries: list[tuple[str, str, Path]], out_jpg: Path) -> None:
    """Create a comfortable stacked comparison JPG so all 3 ultra-wide strips are easy to review on screen."""
    sheet_w = 2400
    pad_x = 50
    strip_w = sheet_w - pad_x * 2  # 2300 px
    strip_h = round(strip_w * CANVAS_H / CANVAS_W)  # 230 px
    top_header = 138
    block_h = strip_h + 74
    sheet_h = top_header + len(entries) * block_h + 52

    sheet = Image.new("RGB", (sheet_w, sheet_h), (241, 245, 249))
    draw = ImageDraw.Draw(sheet)

    try:
        f_title = ImageFont.truetype(str(INTER_FONT_PATH), 42)
        f_sub = ImageFont.truetype(str(INTER_FONT_PATH), 22)
        f_label = ImageFont.truetype(str(INTER_FONT_PATH), 24)
        f_note = ImageFont.truetype(str(INTER_FONT_PATH), 19)
    except Exception:
        f_title = f_sub = f_label = f_note = ImageFont.load_default()

    # Header bar
    draw.rectangle([0, 0, sheet_w, 108], fill=(13, 43, 107))
    draw.text(
        (pad_x, 22),
        "Hugs and Giggles — Shutter Box Vinyl Signboard (1 ft x 10 ft)",
        font=f_title,
        fill=(255, 255, 255),
    )
    draw.text(
        (pad_x, 72),
        "Preview JPGs (normal resolution, exact 1:10 ratio)  •  Reply with Option A, B, or C (and any edits) before 300 DPI print export",
        font=f_sub,
        fill=(250, 204, 21),
    )

    y = top_header
    for badge, desc, path in entries:
        # Card background
        draw.rounded_rectangle([pad_x - 16, y - 10, sheet_w - pad_x + 16, y + strip_h + 48], radius=16, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
        draw.text((pad_x, y + strip_h + 10), f"{badge}  —  ", font=f_label, fill=(13, 43, 107))
        bw = draw.textlength(f"{badge}  —  ", font=f_label)
        draw.text((pad_x + bw, y + strip_h + 14), desc, font=f_note, fill=(71, 85, 105))

        im = Image.open(path).convert("RGB").resize((strip_w, strip_h), Image.Resampling.LANCZOS)
        sheet.paste(im, (pad_x, y))
        draw.rectangle([pad_x, y, pad_x + strip_w, y + strip_h], outline=(148, 163, 184), width=1)
        y += block_h

    sheet.save(out_jpg, "JPEG", quality=93, optimize=True)
    print(f"Saved comparison JPG: {out_jpg.name}  ({sheet_w}x{sheet_h} px, {out_jpg.stat().st_size // 1024} KB)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--300dpi", dest="high_dpi", action="store_true", help="Export 300 DPI print JPG (36,000 x 3,600 px)")
    parser.add_argument("--option", choices=["C"], default="C")
    args = parser.parse_args()

    logo_uri = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    boy_uri = b64_uri(ASSETS_KIT / "orig_boy_clean.png")
    girl_uri = b64_uri(ASSETS_KIT / "orig_girl_clean.png")
    qr_svg = build_qr_svg_with_logo(WA_URL, size=246, color=NAVY)

    tmp_font = BASE_DIR / "_tmp_inter.ttf"
    if INTER_FONT_PATH.exists():
        shutil.copy2(INTER_FONT_PATH, tmp_font)

    options = [
        ("C", "Hugs_and_Giggles_Shutter_Signboard_1x10ft", "Selected Tri-Zone Showcase — Orange Brand + Crisp White Programmes & Address + Sky Blue Contact & QR", option_c_html),
    ]
    selected = options

    tmp_htmls: list[Path] = []
    for code, stem, _, fn in selected:
        hp = BASE_DIR / f"_tmp_opt_{code}.html"
        hp.write_text(fn(logo_uri, boy_uri, girl_uri, qr_svg), encoding="utf-8")
        tmp_htmls.append(hp)

    class QuietHandler(SimpleHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

    handler = partial(QuietHandler, directory=str(BASE_DIR))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()

    opts = Options()
    opts.page_load_strategy = "eager"
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--hide-scrollbars")
    opts.add_argument("--force-device-scale-factor=1")
    opts.binary_location = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    driver = webdriver.Chrome(options=opts)

    created: list[tuple[str, str, Path]] = []
    try:
        for (code, stem, desc, _), hp in zip(selected, tmp_htmls):
            if args.high_dpi:
                out_jpg = BASE_DIR / f"{stem}_PRINT_300DPI.jpg"
                render_300dpi_jpg(driver, port, hp.name, out_jpg)
            else:
                out_jpg = BASE_DIR / f"{stem}_PREVIEW.jpg"
                render_preview_jpg(driver, port, hp.name, out_jpg)
            created.append((f"OPTION {code}", desc, out_jpg))

        if not args.high_dpi and len(created) > 1:
            build_comparison_sheet(created, BASE_DIR / "ALL_OPTIONS_Comparison.jpg")
    finally:
        driver.quit()
        server.shutdown()
        for hp in tmp_htmls:
            hp.unlink(missing_ok=True)
        tmp_font.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
