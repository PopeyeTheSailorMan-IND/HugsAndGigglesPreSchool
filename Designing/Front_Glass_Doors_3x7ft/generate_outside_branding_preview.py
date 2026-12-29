"""Generate the NEW Outside Branding Side Preview (PUSH) matching Style C: Premium Academy
to pair with the Inside Fusion Design (Option 3 + Option 7, PULL).

Includes all official locked details:
  - Borderless transparent H&G Logo (no ®)
  - Pre-Primary School & Day Care Facility
  - ADMISSION OPEN (evergreen — no year)
  - Same 5 Programmes (Playgroup, Nursery, Junior KG, Senior KG, Day Care)
  - School & Day Care Timings
  - Phone/WhatsApp (+91 85117 41151), Email, Instagram, Website
  - Exact Address (Hall 2, 2nd Floor, Parthvi Prime...)
  - 2 crisp scannable vector SVG QR codes (WhatsApp Enquiry + Website)
  - Standard Boy & Girl mascots + subtle PUSH badge

Outputs in Designing/Front_Glass_Doors_3x7ft/final_fusion_preview/:
  - Front_OUTSIDE_Branding_StyleC_PUSH_PREVIEW.jpg
  - COMPLETE_DOOR_PLAN_OUTSIDE_AND_INSIDE_SHEET.jpg
And updates OPEN_PREVIEWS.html.
"""

import base64
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.graphics import renderSVG
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing

BASE_DIR = Path(__file__).resolve().parent
OUT_DIR = BASE_DIR / "final_fusion_preview"
WORKSPACE = BASE_DIR.parent.parent

LOGO_PATH = WORKSPACE / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"
INTER_FONT = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

WA_URL = "https://wa.me/918511741151?text=Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
WEBSITE_URL = "https://hugsandgigglespreschool.netlify.app/"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Parthvi+Prime+Opp+Kasindra+Gate+Kasindra+Ahmedabad+382210"

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]

ICONS = {
    "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.4 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    "insta": '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1"/>',
    "pin": '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0z"/><circle cx="12" cy="10" r="2.8"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
}


def find_browser() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Chrome/Edge not found.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "ttf": "font/ttf"}[ext]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def make_qr_svg_data_uri(value: str, size: int = 128) -> str:
    widget = qr.QrCodeWidget(value)
    widget.barLevel = "M"
    bounds = widget.getBounds()
    w = bounds[2] - bounds[0]
    h = bounds[3] - bounds[1]
    d = Drawing(size, size, transform=[size / w, 0, 0, size / h, -bounds[0] * size / w, -bounds[1] * size / h])
    d.add(widget)
    svg_bytes = renderSVG.drawToString(d).encode("utf-8")
    return f"data:image/svg+xml;base64,{base64.b64encode(svg_bytes).decode('ascii')}"


def icon_svg(name: str, color: str, size: int = 19, sw: float = 2.1) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="flex-shrink:0;">{ICONS[name]}</svg>'
    )


def divider_ornament(color: str = "#C5B089") -> str:
    return f"""
    <div style="display:flex;align-items:center;justify-content:center;gap:10px;width:220px;margin:0 auto;">
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, transparent, {color});"></div>
      <svg width="10" height="10" viewBox="0 0 12 12"><path d="M6 0 L12 6 L6 12 L0 6 Z" fill="{color}" opacity="0.88"/></svg>
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, {color}, transparent);"></div>
    </div>"""


def build_outside_branding_html(*, font_uri, logo_uri, boy_uri, girl_uri, wa_qr, web_qr, maps_qr) -> str:
    bg_svg = """
    <svg viewBox="0 0 1204 1400" xmlns="http://www.w3.org/2000/svg" style="width:100%;height:100%;display:block;">
      <defs>
        <linearGradient id="bgIvory" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#FCF9F2"/>
          <stop offset="100%" stop-color="#F7F3EA"/>
        </linearGradient>
        <radialGradient id="glowL" cx="50%" cy="22%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.88"/>
          <stop offset="100%" stop-color="#EEF4F0" stop-opacity="0"/>
        </radialGradient>
        <radialGradient id="glowR" cx="50%" cy="22%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.88"/>
          <stop offset="100%" stop-color="#FBF1E6" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1204" height="1400" fill="url(#bgIvory)"/>

      <!-- Matching Style C twin arched academy alcoves -->
      <path d="M40,1360 L40,290 A256,256 0 0 1 552,290 L552,1360 Z" fill="#F2F6F3" stroke="#C5B089" stroke-width="2.2" opacity="0.96"/>
      <path d="M51,1349 L51,290 A245,245 0 0 1 541,290 L541,1349 Z" fill="url(#glowL)" stroke="#5E7B6D" stroke-width="1" opacity="0.36"/>

      <path d="M652,1360 L652,290 A256,256 0 0 1 1164,290 L1164,1360 Z" fill="#FCF5EC" stroke="#C5B089" stroke-width="2.2" opacity="0.96"/>
      <path d="M663,1349 L663,290 A245,245 0 0 1 1153,290 L1153,1349 Z" fill="url(#glowR)" stroke="#C47D55" stroke-width="1" opacity="0.36"/>

      <!-- Delicate botanical sprigs hugging lower outer edges -->
      <g fill="#9BB3A4" stroke="#7A9685" stroke-width="1.1" opacity="0.32" stroke-linecap="round">
        <path d="M56,1180 Q78,1080 62,990" fill="none"/>
        <ellipse cx="70" cy="1030" rx="10" ry="5" transform="rotate(-36 70 1030)"/>
        <ellipse cx="80" cy="1072" rx="11" ry="5.5" transform="rotate(28 80 1072)"/>
        <ellipse cx="64" cy="1114" rx="10" ry="5" transform="rotate(-30 64 1114)"/>
        <path d="M1148,1180 Q1126,1080 1142,990" fill="none"/>
        <ellipse cx="1134" cy="1030" rx="10" ry="5" transform="rotate(36 1134 1030)"/>
        <ellipse cx="1124" cy="1072" rx="11" ry="5.5" transform="rotate(-28 1124 1072)"/>
        <ellipse cx="1140" cy="1114" rx="10" ry="5" transform="rotate(30 1140 1114)"/>
      </g>

      <!-- Soft sage & champagne quarter-circle accents anchored at bottom center -->
      <circle cx="595" cy="1360" r="190" fill="#E4EDE7" opacity="0.48"/>
      <circle cx="609" cy="1360" r="190" fill="#F6E9DC" opacity="0.50"/>

      <!-- Golden 4-point crown sparkles -->
      <g fill="#D1AE65" opacity="0.72">
        <path d="M296,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="296" cy="108" r="3.6"/>
        <path d="M908,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="908" cy="108" r="3.6"/>
      </g>
    </svg>"""

    programmes = [
        ("Playgroup", "2 – 3 yrs", "#4F7563", "#E8F2EC"),
        ("Nursery", "3 – 4 yrs", "#2C6B8E", "#E6F2F9"),
        ("Junior KG", "4 – 5 yrs", "#B57A2C", "#FDF4E0"),
        ("Senior KG", "5 – 6 yrs", "#C96A39", "#FCECE4"),
        ("Day Care", "2+ yrs", "#0D2B6B", "#E8EDF6"),
    ]
    prog_html = "".join(
        f"""<div style="display:flex;align-items:center;justify-content:space-between;width:412px;padding:12px 18px;border-radius:14px;background:#FFFFFF;border:1.4px solid rgba(197,176,137,0.48);box-shadow:0 4px 12px rgba(13,43,107,0.04);">
          <div style="display:flex;align-items:center;gap:12px;">
            <span style="width:12px;height:12px;border-radius:999px;background:{dot};flex-shrink:0;"></span>
            <span style="font-size:21px;font-weight:800;color:#14315B;letter-spacing:-0.01em;">{name}</span>
          </div>
          <span style="font-size:13.5px;font-weight:750;color:{dot};background:{pill_bg};padding:4px 12px;border-radius:999px;">{age}</span>
        </div>"""
        for name, age, dot, pill_bg in programmes
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @font-face {{
    font-family: 'Inter';
    src: url('{font_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1360px; height: 1580px; overflow: hidden;
    font-family: 'Inter', sans-serif;
    background: #F1EFEA; color: #14315B;
  }}
  .sheet {{
    width: 1360px; height: 1580px; padding: 24px 66px 20px;
    display: flex; flex-direction: column; align-items: center;
    background:
      radial-gradient(circle at 12% 8%, rgba(255,248,236,0.92), transparent 44%),
      radial-gradient(circle at 88% 92%, rgba(226,240,234,0.85), transparent 44%),
      #F1EFEA;
  }}
  .top-header {{
    width: 1228px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;
  }}
  .hdr-title {{ font-size: 25.5px; font-weight: 850; color: #0D2B6B; letter-spacing: -0.02em; }}
  .hdr-sub {{ font-size: 13.6px; font-weight: 500; color: #5A6A80; margin-top: 3px; }}
  .hdr-pill {{
    font-size: 12px; font-weight: 800; letter-spacing: 0.08em; text-transform: uppercase;
    padding: 8px 16px; border-radius: 999px; background: #FFF; color: #8D754A;
    border: 1.6px solid rgba(141,117,74,0.40); box-shadow: 0 3px 10px rgba(13,43,107,0.06);
    white-space: nowrap;
  }}
  .door-frame {{
    position: relative; width: 1228px; height: 1424px; padding: 12px; border-radius: 10px;
    background: linear-gradient(145deg, #D9DDE2, #C4CBD3 55%, #B6BEC8);
    box-shadow: 0 22px 52px rgba(24,39,68,0.20), 0 4px 12px rgba(24,39,68,0.10);
  }}
  .door-viewport {{
    position: relative; width: 1204px; height: 1400px; overflow: hidden; border-radius: 4px; background: #FCF9F2;
  }}
  .bg-layer {{ position: absolute; inset: 0; width: 1204px; height: 1400px; }}
  .panels {{ position: relative; z-index: 12; display: flex; width: 1204px; height: 1400px; }}
  .door-panel {{
    position: relative; width: 595px; height: 1400px;
    padding: 130px 36px 76px; display: flex; flex-direction: column; align-items: center; text-align: center;
  }}
  .door-spacer {{ width: 14px; height: 1400px; flex-shrink: 0; }}
  .center-seam {{
    position: absolute; top: 0; bottom: 0; left: 50%; width: 14px; transform: translateX(-50%);
    background: linear-gradient(90deg, rgba(155,166,180,0.92), rgba(235,239,244,0.96) 46%, rgba(140,152,166,0.94));
    box-shadow: 0 0 8px rgba(0,0,0,0.18); z-index: 32;
  }}
  .glass-sheen {{
    position: absolute; inset: 0; pointer-events: none; z-index: 28;
    background: linear-gradient(115deg, rgba(255,255,255,0.18) 0%, transparent 28%, transparent 66%, rgba(255,255,255,0.12) 82%, transparent 96%);
  }}
  .handle-left, .handle-right {{
    position: absolute; top: 700px; width: 13px; height: 162px; border-radius: 7px;
    background: linear-gradient(90deg, rgba(208,214,222,0.52), rgba(255,255,255,0.78) 45%, rgba(155,164,176,0.52));
    border: 1px dashed rgba(82,96,118,0.44); box-shadow: 2px 4px 10px rgba(0,0,0,0.12); z-index: 36;
  }}
  .handle-left {{ left: 548px; }}
  .handle-right {{ right: 548px; }}
  .push-left, .push-right {{
    position: absolute; top: 882px; font-size: 11.5px; font-weight: 800; letter-spacing: 0.22em;
    padding: 6px 14px; border-radius: 999px;
    background: rgba(255,255,255,0.90); color: #8D754A; border: 1.5px solid rgba(141,117,74,0.38);
    z-index: 34; backdrop-filter: blur(4px);
  }}
  .push-left {{ left: 506px; }}
  .push-right {{ right: 506px; }}
  .logo {{ display: block; filter: drop-shadow(0 6px 14px rgba(13,43,107,0.08)); }}
  .mascot {{ display: block; filter: drop-shadow(0 10px 18px rgba(24,42,74,0.14)); }}
  .motto {{ font-size: 14.5px; font-weight: 800; letter-spacing: 0.05em; color: #14315B; }}
  .motto .dot {{ color: #E87D36; margin: 0 5px; }}
  .card {{
    width: 416px; background: #FFFFFF; border-radius: 18px;
    border: 1.4px solid rgba(197,176,137,0.52);
    box-shadow: 0 5px 16px rgba(13,43,107,0.045);
    padding: 16px 20px; text-align: left;
  }}
  .card-title {{
    display: flex; align-items: center; gap: 8px;
    font-size: 11.5px; font-weight: 850; letter-spacing: 0.20em;
    color: #8D754A; text-transform: uppercase; margin-bottom: 10px;
  }}
  .footer-bar {{
    width: 1228px; margin-top: 12px; display: flex; justify-content: space-between; align-items: center;
    font-size: 12.5px; font-weight: 600; color: #66758B; letter-spacing: 0.03em;
  }}
  .footer-mid {{ font-size: 12px; font-weight: 500; color: #7E8B9E; letter-spacing: 0; }}
</style>
</head>
<body>
<div class="sheet">
  <div class="top-header">
    <div>
      <div class="hdr-title">OUTSIDE Branding Side — Matching Style C (Premium Academy)</div>
      <div class="hdr-sub">Same Logo  •  ADMISSION OPEN  •  Programmes  •  Timings  •  Contact &amp; Address  •  WhatsApp, Website &amp; Maps QRs</div>
    </div>
    <div class="hdr-pill">OUTSIDE VIEW • PUSH</div>
  </div>

  <div class="door-frame">
    <div class="door-viewport">
      <div class="bg-layer">{bg_svg}</div>
      <div class="panels">

        <!-- LEFT DOOR: Official Logo + Descriptor + Motto + ADMISSION OPEN + 5 Programmes + Boy Mascot -->
        <div class="door-panel">
          <div style="margin-right:16px;margin-top:8px;">
            <img class="logo" src="{logo_uri}" style="width:376px;" alt="Hugs and Giggles">
          </div>
          <div style="margin-top:16px;margin-right:16px;text-align:center;">
            <div style="font-size:21px;font-weight:900;letter-spacing:0.10em;color:#0D2B6B;">PRE-PRIMARY SCHOOL</div>
            <div style="font-size:13.5px;font-weight:750;letter-spacing:0.18em;color:#C96A39;margin-top:4px;">&amp; DAY CARE FACILITY</div>
          </div>
          <div style="margin-top:14px;margin-right:16px;padding:6px 18px;border-radius:999px;background:rgba(255,255,255,0.88);border:1px solid rgba(197,176,137,0.52);">
            <span class="motto">Play<span class="dot">•</span>Learn<span class="dot">•</span>Explore<span class="dot">•</span>Grow</span>
          </div>

          <div style="margin-top:26px;margin-right:22px;">
            {divider_ornament("#C5B089")}
          </div>

          <!-- Evergreen ADMISSION OPEN prestige badge -->
          <div style="margin-top:24px;margin-right:22px;padding:12px 34px;border-radius:16px;background:linear-gradient(135deg, #0D2B6B, #173F8A);box-shadow:0 8px 20px rgba(13,43,107,0.18);">
            <span style="font-size:26px;font-weight:900;letter-spacing:0.08em;color:#FFF;">ADMISSION <span style="color:#FACC15;">OPEN</span></span>
          </div>

          <div style="margin-top:28px;margin-right:22px;font-size:12.5px;font-weight:850;letter-spacing:0.26em;color:#4F7563;">
            OUR PROGRAMMES
          </div>
          <div style="margin-top:12px;margin-right:24px;display:flex;flex-direction:column;gap:10px;">
            {prog_html}
          </div>

          <div style="margin-top:auto;margin-right:16px;display:flex;flex-direction:column;align-items:center;">
            <img class="mascot" src="{boy_uri}" style="width:236px;margin-bottom:10px;" alt="Boy Mascot">
            <div style="font-size:12px;font-weight:800;letter-spacing:0.20em;color:#5E7B6D;">HAPPY BEGINNINGS START HERE</div>
          </div>
        </div>

        <div class="door-spacer"></div>

        <!-- RIGHT DOOR: Welcome + Timings + Contact + Address + 2 QRs + Girl Mascot -->
        <div class="door-panel">
          <div style="margin-left:18px;margin-top:14px;">
            <div style="font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">VISIT &amp; CONNECT</div>
            <div style="font-size:46px;font-weight:900;color:#14315B;letter-spacing:-0.03em;margin-top:2px;line-height:1.05;">Welcome!</div>
          </div>

          <!-- Timings Card -->
          <div class="card" style="margin-top:26px;margin-left:24px;">
            <div class="card-title">{icon_svg("clock", "#4F7563", 17)} School &amp; Day Care Timings</div>
            <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 0;border-bottom:1px solid #EFECE4;">
              <span style="font-size:15.5px;font-weight:700;color:#3E5168;">Pre-Primary School</span>
              <span style="font-size:16.5px;font-weight:850;color:#0D2B6B;">8:30 AM – 12:30 PM</span>
            </div>
            <div style="display:flex;justify-content:space-between;align-items:center;padding:6px 0 2px;">
              <span style="font-size:15.5px;font-weight:700;color:#3E5168;">Day Care Facility</span>
              <span style="font-size:16.5px;font-weight:850;color:#C96A39;">8:30 AM – 6:30 PM</span>
            </div>
          </div>

          <!-- Contact Details Card -->
          <div class="card" style="margin-top:16px;margin-left:24px;">
            <div class="card-title">{icon_svg("phone", "#C96A39", 17)} Contact Details</div>
            <div style="display:flex;align-items:center;gap:11px;padding:4px 0 8px;border-bottom:1px solid #EFECE4;">
              {icon_svg("phone", "#0D2B6B", 20, 2.3)}
              <span style="font-size:25px;font-weight:900;color:#0D2B6B;letter-spacing:0.01em;">+91 85117 41151</span>
            </div>
            <div style="display:flex;align-items:center;gap:10px;padding:7px 0 3px;">
              {icon_svg("mail", "#4F7563", 16)}
              <span style="font-size:14.2px;font-weight:650;color:#2C435E;">hugsandgigglesahmd@gmail.com</span>
            </div>
            <div style="display:flex;align-items:center;gap:10px;padding:4px 0 3px;">
              {icon_svg("insta", "#B56A48", 16)}
              <span style="font-size:14.2px;font-weight:650;color:#2C435E;">@hugsandgiggleskasindra</span>
            </div>
            <div style="display:flex;align-items:center;gap:10px;padding:4px 0 2px;">
              {icon_svg("globe", "#2C6B8E", 16)}
              <span style="font-size:13.8px;font-weight:650;color:#2C435E;">hugsandgigglespreschool.netlify.app</span>
            </div>
          </div>

          <!-- Campus Address Card -->
          <div class="card" style="margin-top:16px;margin-left:24px;">
            <div class="card-title">{icon_svg("pin", "#B56A48", 17)} Campus Address</div>
            <div style="font-size:15.2px;font-weight:700;color:#14315B;line-height:1.45;">
              Hall 2, 2nd Floor, Parthvi Prime,<br>
              Opp. Kasindra Gate, Kasindra,<br>
              Ahmedabad – 382210
            </div>
          </div>

          <!-- 3 Crisp Scannable Vector QRs -->
          <div style="margin-top:18px;margin-left:24px;display:flex;gap:12px;justify-content:space-between;width:416px;">
            <div style="flex:1;background:#FFF;border-radius:14px;padding:10px 6px 8px;border:1.4px solid rgba(197,176,137,0.55);box-shadow:0 4px 12px rgba(13,43,107,0.05);display:flex;flex-direction:column;align-items:center;">
              <img src="{wa_qr}" style="width:98px;height:98px;display:block;" alt="WhatsApp QR">
              <div style="font-size:10px;font-weight:850;color:#15803D;margin-top:6px;letter-spacing:0.03em;white-space:nowrap;">WHATSAPP</div>
            </div>
            <div style="flex:1;background:#FFF;border-radius:14px;padding:10px 6px 8px;border:1.4px solid rgba(197,176,137,0.55);box-shadow:0 4px 12px rgba(13,43,107,0.05);display:flex;flex-direction:column;align-items:center;">
              <img src="{web_qr}" style="width:98px;height:98px;display:block;" alt="Website QR">
              <div style="font-size:10px;font-weight:850;color:#0D2B6B;margin-top:6px;letter-spacing:0.03em;white-space:nowrap;">WEBSITE</div>
            </div>
            <div style="flex:1;background:#FFF;border-radius:14px;padding:10px 6px 8px;border:1.4px solid rgba(197,176,137,0.55);box-shadow:0 4px 12px rgba(13,43,107,0.05);display:flex;flex-direction:column;align-items:center;">
              <img src="{maps_qr}" style="width:98px;height:98px;display:block;" alt="Google Maps QR">
              <div style="font-size:10px;font-weight:850;color:#B56A48;margin-top:6px;letter-spacing:0.03em;white-space:nowrap;">GOOGLE MAPS</div>
            </div>
          </div>

          <div style="margin-top:auto;margin-left:16px;display:flex;flex-direction:column;align-items:center;">
            <img class="mascot" src="{girl_uri}" style="width:232px;" alt="Girl Mascot">
          </div>
        </div>

      </div>
      <div class="glass-sheen"></div>
      <div class="center-seam"></div>
      <div class="handle-left"></div>
      <div class="handle-right"></div>
      <div class="push-left">PUSH</div>
      <div class="push-right">PUSH</div>
    </div>
  </div>

  <div class="footer-bar">
    <span>← LEFT DOOR (3 × 7 ft • Opens Inward)</span>
    <span class="footer-mid">OUTSIDE FACE (Branding • PUSH to enter) &nbsp;•&nbsp; Dotted bars = Handle guide (not printed) &nbsp;•&nbsp; 6 × 7 ft Combined</span>
    <span>RIGHT DOOR (3 × 7 ft • Opens Inward) →</span>
  </div>
</div>
</body>
</html>"""


def render_jpg(browser: str, html: str, out_jpg: Path, w: int = 1360, h: int = 1580):
    with tempfile.TemporaryDirectory() as tmp:
        hp = Path(tmp) / "p.html"
        pp = Path(tmp) / "s.png"
        hp.write_text(html, encoding="utf-8")
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            f"--window-size={w},{h}", "--force-device-scale-factor=1",
            "--virtual-time-budget=5000", f"--screenshot={pp}", hp.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = Image.open(pp).convert("RGB")
        if im.size != (w, h):
            im = im.crop((0, 0, min(w, im.width), min(h, im.height)))
        im.save(out_jpg, "JPEG", quality=89, optimize=True)
        print(f"Saved {out_jpg.name} ({out_jpg.stat().st_size // 1024} KB)")


def build_complete_plan_sheet(outside_p: Path, inside_p: Path, dest: Path):
    W, H = 2000, 1280
    canvas = Image.new("RGB", (W, H), (241, 239, 234))
    draw = ImageDraw.Draw(canvas)
    try:
        tf = ImageFont.truetype(str(INTER_FONT), 37)
        sf = ImageFont.truetype(str(INTER_FONT), 20)
    except Exception:
        tf = ImageFont.load_default()
        sf = ImageFont.load_default()
    draw.text((54, 28), "Hugs and Giggles — Final Front Glass Door Plan (2 × 3×7 ft • Matching Style C)", fill=(13, 43, 107), font=tf)
    draw.text((54, 80), "SIDE 1 — OUTSIDE (Official Branding • PUSH)     &     SIDE 2 — INSIDE (Fusion Opt 3 + 7 • PULL)     •     Low-Res Preview", fill=(90, 106, 128), font=sf)

    cell_w, cell_h = 920, 1090
    for path, x in [(outside_p, 54), (inside_p, 1026)]:
        im = Image.open(path).convert("RGB")
        im.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = 132 + (cell_h - im.height) // 2
        draw.rounded_rectangle([x - 6, 126, x + cell_w + 6, 1228], radius=16, fill=(255, 255, 255), outline=(220, 222, 226), width=2)
        canvas.paste(im, (ox, oy))
    canvas.save(dest, "JPEG", quality=88, optimize=True)
    print(f"Saved {dest.name} ({dest.stat().st_size // 1024} KB)")


def update_gallery():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hugs and Giggles — Final Front Glass Door Plan (2 × 3×7 ft)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Inter', 'Segoe UI', system-ui, sans-serif; background: #F1EFEA; color: #0D2B6B; padding: 26px; }
  header { max-width: 1360px; margin: 0 auto 22px; background: #FFF; border-radius: 18px; padding: 22px 28px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
  h1 { font-size: 24px; font-weight: 800; }
  p.sub { color: #5A6A80; font-size: 13.5px; margin-top: 4px; }
  .pill { background: #EBF4EE; color: #3E6B4D; font-size: 12px; font-weight: 800; padding: 8px 14px; border-radius: 999px; letter-spacing: 0.06em; }
  .hero { max-width: 1360px; margin: 0 auto 26px; background: #FFF; border-radius: 18px; padding: 20px; box-shadow: 0 8px 28px rgba(13,43,107,0.08); border: 2px solid #C5B08966; }
  .hero h2 { font-size: 19px; margin-bottom: 12px; color: #14315B; }
  .hero img { width: 100%; border-radius: 12px; display: block; cursor: zoom-in; }
  .pair { max-width: 1360px; margin: 0 auto 28px; display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 22px; }
  .card { background: #FFF; border-radius: 18px; padding: 18px; box-shadow: 0 6px 24px rgba(13,43,107,0.06); }
  .card h3 { font-size: 17px; margin-bottom: 4px; }
  .card p { font-size: 12.8px; color: #64748B; margin-bottom: 12px; }
  .card img { width: 100%; border-radius: 10px; display: block; border: 1px solid #ECEAE4; cursor: zoom-in; }
  .archive { max-width: 1360px; margin: 0 auto; background: #FFF; border-radius: 16px; padding: 18px 24px; font-size: 13.5px; color: #475569; box-shadow: 0 4px 14px rgba(13,43,107,0.05); line-height: 2; }
  .archive a { color: #0D2B6B; font-weight: 700; text-decoration: none; margin-right: 14px; }
  .archive a:hover { text-decoration: underline; }
</style>
</head>
<body>
  <header>
    <div>
      <h1>Hugs and Giggles — Complete Two-Sided Front Glass Door Plan</h1>
      <p class="sub">SIDE 1: Official Branding (OUTSIDE • PUSH) &nbsp;|&nbsp; SIDE 2: Combined Opt 3 + 7 Fusion (INSIDE • PULL) &nbsp;•&nbsp; Matching Style C</p>
    </div>
    <span class="pill">FINAL PLAN PREVIEW</span>
  </header>

  <div class="hero">
    <h2>Complete Door Pair — Outside Branding (PUSH) &amp; Inside Fusion (PULL)</h2>
    <a href="final_fusion_preview/COMPLETE_DOOR_PLAN_OUTSIDE_AND_INSIDE_SHEET.jpg" target="_blank">
      <img src="final_fusion_preview/COMPLETE_DOOR_PLAN_OUTSIDE_AND_INSIDE_SHEET.jpg" alt="Complete Door Plan">
    </a>
  </div>

  <div class="pair">
    <div class="card">
      <h3>SIDE 1 — OUTSIDE (Official Branding • PUSH)</h3>
      <p>Logo, ADMISSION OPEN, 5 Programmes, Timings, Contact Details, Address &amp; 3 QRs (WhatsApp, Website, Maps)</p>
      <a href="final_fusion_preview/Front_OUTSIDE_Branding_StyleC_PUSH_PREVIEW.jpg" target="_blank">
        <img src="final_fusion_preview/Front_OUTSIDE_Branding_StyleC_PUSH_PREVIEW.jpg" alt="Outside Branding">
      </a>
    </div>
    <div class="card">
      <h3>SIDE 2 — INSIDE (Fusion Option 3 + 7 • PULL)</h3>
      <p>One-Word Classic Values (HUGS/GIGGLES) + Keys to Wisdom (Open Storybook &amp; Icons)</p>
      <a href="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg" target="_blank">
        <img src="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg" alt="Inside Fusion">
      </a>
    </div>
  </div>

  <div class="archive">
    <strong>Previous Previews:</strong><br>
    <a href="final_fusion_preview/Fusion_Opt3_Opt7_StyleC_OUTSIDE_PUSH_PREVIEW.jpg" target="_blank">Fusion with PUSH</a>
    <a href="round2_previews/ALL_7_ROUND2_COMPARISON.jpg" target="_blank">Round 2 (All 7 Themes • Styles A–D)</a>
    <a href="previews/ALL_4_CONCEPTS_COMPARISON.jpg" target="_blank">Round 1 (4 Morning Thought Concepts)</a>
  </div>
</body>
</html>"""
    (BASE_DIR / "OPEN_PREVIEWS.html").write_text(html, encoding="utf-8")
    print("Updated OPEN_PREVIEWS.html")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    font_uri = b64_uri(INTER_FONT)
    logo_uri = b64_uri(LOGO_PATH)
    boy_uri = b64_uri(BOY_PATH)
    girl_uri = b64_uri(GIRL_PATH)
    wa_qr = make_qr_svg_data_uri(WA_URL, 140)
    web_qr = make_qr_svg_data_uri(WEBSITE_URL, 140)
    maps_qr = make_qr_svg_data_uri(MAPS_URL, 140)

    out_jpg = OUT_DIR / "Front_OUTSIDE_Branding_StyleC_PUSH_PREVIEW.jpg"
    in_jpg = OUT_DIR / "Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg"
    sheet_jpg = OUT_DIR / "COMPLETE_DOOR_PLAN_OUTSIDE_AND_INSIDE_SHEET.jpg"

    render_jpg(
        browser,
        build_outside_branding_html(
            font_uri=font_uri, logo_uri=logo_uri, boy_uri=boy_uri, girl_uri=girl_uri,
            wa_qr=wa_qr, web_qr=web_qr, maps_qr=maps_qr
        ),
        out_jpg,
    )
    if in_jpg.exists():
        build_complete_plan_sheet(out_jpg, in_jpg, sheet_jpg)
    update_gallery()


if __name__ == "__main__":
    main()
