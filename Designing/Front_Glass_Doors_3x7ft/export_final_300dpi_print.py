"""Export FINAL Print-Ready 300 DPI Main Front Glass Door Vinyl JPGs
for Hugs and Giggles (Exact 36 × 84 in = 3 × 7 ft per panel, NO bleed).

True native vector rendering pipeline:
  HTML + Embedded Inter Variable Font + Pure Vector SVGs/QRs
    → Chrome Headless Vector PDF (1:10 exact = 3.6 × 8.4 in)
    → pypdfium2 Rasterization @ 3000 DPI (= 300 DPI at full 36 × 84 in)
    → Exact 10,800 × 25,200 px RGB JPEG with dpi=(300, 300) metadata!

Outputs inside Designing/Front_Glass_Doors_3x7ft/FINAL_Main_Glass_Door_Front_Vinyl/:
  1. FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Left_PUSH_3x7ft_300DPI.jpg
  2. FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Right_PUSH_3x7ft_300DPI.jpg
  3. FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Left_PULL_3x7ft_300DPI.jpg
  4. FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Right_PULL_3x7ft_300DPI.jpg
  5. INSTALLER_AND_PRINT_INSTRUCTIONS.txt
"""

import base64
import gc
import subprocess
import tempfile
from pathlib import Path
from PIL import Image
import pypdfium2 as pdfium
from reportlab.graphics import renderSVG
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing

Image.MAX_IMAGE_PIXELS = None  # 10,800 x 25,200 = 272M pixels

BASE_DIR = Path(__file__).resolve().parent
FINAL_DIR = BASE_DIR / "FINAL_Main_Glass_Door_Front_Vinyl"
QA_DIR = BASE_DIR / "_final_qa_thumbs"
WORKSPACE = BASE_DIR.parent.parent

LOGO_PATH = WORKSPACE / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"
INTER_FONT = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

WA_URL = "https://wa.me/918511741151?text=Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
WEBSITE_URL = "https://hugsandgigglespreschool.netlify.app/"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Parthvi+Prime+Opp+Kasindra+Gate+Kasindra+Ahmedabad+382210"

TARGET_W = 10800  # 36 in * 300 DPI
TARGET_H = 25200  # 84 in * 300 DPI
PDF_W_IN = 3.6    # 1:10 exact scale
PDF_H_IN = 8.4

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
    "book": '<path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H12v17H4.5A2.5 2.5 0 0 0 2 22.5V5.5zM22 5.5A2.5 2.5 0 0 0 19.5 3H12v17h7.5a2.5 2.5 0 0 1 2.5 2.5V5.5z"/>',
    "sprout": '<path d="M12 21V11M12 14c-4.5 0-7-3-7-7 4 0 7 2.5 7 7zM12 12c4.5 0 7-3 7-7-4 0-7 2.5-7 7z"/>',
    "heart": '<path d="M12 20.5s-7.5-4.7-9.2-9C1.5 8 3.6 4.5 7 4.5c2 0 3.7 1.1 5 2.9 1.3-1.8 3-2.9 5-2.9 3.4 0 5.5 3.5 4.2 7-1.7 4.3-9.2 9-9.2 9z"/>',
    "key": '<circle cx="8" cy="15" r="4.5"/><path d="m11.3 11.7 8.7-8.7M16.5 6.5l3 3M19 4l2.2 2.2"/>',
    "brush": '<path d="M18.5 2.5a2.8 2.8 0 0 1 4 4L11 18l-5 1.5L7.5 14 18.5 2.5z"/><path d="m16 5 3 3"/>',
}


def find_browser() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Chrome/Edge executable not found.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "ttf": "font/ttf"}[ext]
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def make_qr_svg_uri(value: str, size: int = 160) -> str:
    widget = qr.QrCodeWidget(value)
    widget.barLevel = "M"
    bounds = widget.getBounds()
    w = bounds[2] - bounds[0]
    h = bounds[3] - bounds[1]
    d = Drawing(size, size, transform=[size / w, 0, 0, size / h, -bounds[0] * size / w, -bounds[1] * size / h])
    d.add(widget)
    svg_bytes = renderSVG.drawToString(d).encode("utf-8")
    return f"data:image/svg+xml;base64,{base64.b64encode(svg_bytes).decode('ascii')}"


def icon_svg(name: str, color: str, size: int = 20, sw: float = 2.05) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" '
        f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
        f'style="flex-shrink:0;">{ICONS[name]}</svg>'
    )


def divider_ornament(color: str = "#C5B089") -> str:
    return f"""
    <div style="display:flex;align-items:center;justify-content:center;gap:10px;width:224px;margin:0 auto;">
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, transparent, {color});"></div>
      <svg width="11" height="11" viewBox="0 0 12 12"><path d="M6 0 L12 6 L6 12 L0 6 Z" fill="{color}" opacity="0.88"/></svg>
      <div style="flex:1;height:1.2px;background:linear-gradient(90deg, {color}, transparent);"></div>
    </div>"""


def shared_style_c_bg(*, side: str, include_storybook: bool) -> str:
    """Seamless 1200 × 1400 px coordinate canvas (Left Door = 0..600, Right Door = 600..1200).
    Pairing 1 (LOCKED):
      - OUTSIDE (both doors identical): Soft Warm Ivory / Champagne
      - INSIDE  (both doors identical): Calm Soft Sage / Eucalyptus
    """
    if side == "OUTSIDE":
        outer_top, outer_bot = "#FCF9F2", "#F7F1E3"
        arch_fill = "#FAF4E8"
        glow_end = "#F5ECDA"
        inner_stroke = "#A68C5B"
        inner_op = "0.38"
        sprig_fill, sprig_stroke = "#C4B18D", "#A69069"
        qcircle_fill = "#F0E4CC"
        qcircle_op = "0.42"
    else:
        outer_top, outer_bot = "#F4F8F5", "#EAF2EC"
        arch_fill = "#E6F0EA"
        glow_end = "#DCEAE1"
        inner_stroke = "#4F7563"
        inner_op = "0.36"
        sprig_fill, sprig_stroke = "#8FB09B", "#6D8F7B"
        qcircle_fill = "#D4E4DA"
        qcircle_op = "0.48"

    storybook = ""
    if include_storybook:
        storybook = """
      <g transform="translate(-2, 34)">
        <path d="M294,1044 Q448,1000 602,1044 Q756,1000 910,1044 L910,1054 Q756,1010 602,1054 Q448,1010 294,1054 Z" fill="#5D7868" opacity="0.14"/>
        <path d="M302,946 Q452,900 602,946 Q752,900 902,946 L902,1042 Q752,998 602,1042 Q452,998 302,1042 Z" fill="#F8FBF9" stroke="#9DB6A7" stroke-width="2.2" opacity="0.72"/>
        <path d="M320,956 Q461,916 602,956 Q743,916 884,956 L884,1032 Q743,992 602,1032 Q461,992 320,1032 Z" fill="none" stroke="#9DB6A7" stroke-width="0.9" opacity="0.44"/>
        <line x1="602" y1="946" x2="602" y2="1042" stroke="#7E9C8B" stroke-width="2" opacity="0.50"/>
        <g stroke="#7F9B8B" stroke-width="1.5" stroke-linecap="round" opacity="0.38">
          <line x1="348" y1="974" x2="540" y2="962"/>
          <line x1="348" y1="994" x2="540" y2="982"/>
          <line x1="348" y1="1014" x2="496" y2="1004"/>
          <line x1="664" y1="962" x2="856" y2="974"/>
          <line x1="664" y1="982" x2="856" y2="994"/>
          <line x1="708" y1="1004" x2="856" y2="1014"/>
        </g>
        <g stroke="#B8A26A" stroke-width="1.7" stroke-linecap="round" opacity="0.48">
          <line x1="602" y1="922" x2="602" y2="896"/>
          <line x1="566" y1="926" x2="554" y2="906"/>
          <line x1="638" y1="926" x2="650" y2="906"/>
        </g>
      </g>"""

    return f"""
    <svg viewBox="0 0 1200 1400" xmlns="http://www.w3.org/2000/svg" style="position:absolute;inset:0;width:1200px;height:1400px;display:block;">
      <defs>
        <linearGradient id="bgOuter" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="{outer_top}"/>
          <stop offset="100%" stop-color="{outer_bot}"/>
        </linearGradient>
        <radialGradient id="glowArch" cx="50%" cy="22%" r="60%">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.58"/>
          <stop offset="100%" stop-color="{glow_end}" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <rect width="1200" height="1400" fill="url(#bgOuter)"/>

      <!-- Left Door Arch (IDENTICAL color to Right Door!) -->
      <path d="M44,1360 L44,290 A256,256 0 0 1 556,290 L556,1360 Z" fill="{arch_fill}" stroke="#C5B089" stroke-width="2.2" opacity="0.98"/>
      <path d="M55,1349 L55,290 A245,245 0 0 1 545,290 L545,1349 Z" fill="url(#glowArch)" stroke="{inner_stroke}" stroke-width="1" opacity="{inner_op}"/>

      <!-- Right Door Arch (IDENTICAL color to Left Door!) -->
      <path d="M644,1360 L644,290 A256,256 0 0 1 1156,290 L1156,1360 Z" fill="{arch_fill}" stroke="#C5B089" stroke-width="2.2" opacity="0.98"/>
      <path d="M655,1349 L655,290 A245,245 0 0 1 1145,290 L1145,1349 Z" fill="url(#glowArch)" stroke="{inner_stroke}" stroke-width="1" opacity="{inner_op}"/>

      <!-- Matching subtle olive sprigs -->
      <g fill="{sprig_fill}" stroke="{sprig_stroke}" stroke-width="1.1" opacity="0.32" stroke-linecap="round">
        <path d="M60,1180 Q82,1080 66,990" fill="none"/>
        <ellipse cx="74" cy="1030" rx="10" ry="5" transform="rotate(-36 74 1030)"/>
        <ellipse cx="84" cy="1072" rx="11" ry="5.5" transform="rotate(28 84 1072)"/>
        <ellipse cx="68" cy="1114" rx="10" ry="5" transform="rotate(-30 68 1114)"/>
        <path d="M1140,1180 Q1118,1080 1134,990" fill="none"/>
        <ellipse cx="1126" cy="1030" rx="10" ry="5" transform="rotate(36 1126 1030)"/>
        <ellipse cx="1116" cy="1072" rx="11" ry="5.5" transform="rotate(-28 1116 1072)"/>
        <ellipse cx="1132" cy="1114" rx="10" ry="5" transform="rotate(30 1132 1114)"/>
      </g>

      <!-- Matching uniform soft quarter-circle accent at center seam -->
      <circle cx="600" cy="1360" r="190" fill="{qcircle_fill}" opacity="{qcircle_op}"/>

      {storybook}

      <!-- Golden 4-point crown sparkles -->
      <g fill="#CFA95E" opacity="0.78">
        <path d="M300,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="300" cy="108" r="3.6"/>
        <path d="M900,64 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
        <circle cx="900" cy="108" r="3.6"/>
      </g>
    </svg>"""


def wrap_single_door_pdf_html(*, font_uri: str, side_crop: str, full_inner_html: str) -> str:
    """side_crop = 'LEFT' (shows x: 0..600) or 'RIGHT' (shows x: 600..1200)
    scaled mathematically to exact 3.6 × 8.4 in (1:10 of 36 × 84 in)."""
    tx = "0px" if side_crop == "LEFT" else "-600px"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @page {{ size: {PDF_W_IN}in {PDF_H_IN}in; margin: 0; }}
  @font-face {{
    font-family: 'Inter';
    src: url('{font_uri}') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  html, body {{
    width: {PDF_W_IN}in; height: {PDF_H_IN}in;
    overflow: hidden;
    font-family: 'Inter', sans-serif;
    background: #FCF9F2;
  }}
  .viewport {{
    position: relative;
    width: 600px; height: 1400px;
    overflow: hidden;
    transform-origin: top left;
    transform: scale(0.576);
  }}
  .canvas-1200 {{
    position: relative;
    width: 1200px; height: 1400px;
    transform: translateX({tx});
  }}
  .panels {{ position: relative; z-index: 12; display: flex; width: 1200px; height: 1400px; }}
  .door-panel {{
    position: relative; width: 600px; height: 1400px;
    padding: 130px 36px 76px; display: flex; flex-direction: column; align-items: center; text-align: center;
  }}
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
  .badge-action {{
    position: absolute; top: 862px;
    font-size: 21px; font-weight: 900; letter-spacing: 0.16em;
    padding: 12px 28px; border-radius: 999px;
    color: #FFFFFF;
    border: 2.5px solid #D9BC7A;
    box-shadow: 0 8px 20px rgba(13,43,107,0.22);
    z-index: 30;
  }}
  .badge-push {{ background: #0D2B6B; }}
  .badge-pull {{ background: #2E5C46; box-shadow: 0 8px 20px rgba(46,92,70,0.22); }}
</style>
</head>
<body>
  <div class="viewport">
    <div class="canvas-1200">
      {full_inner_html}
    </div>
  </div>
</body>
</html>"""


def build_outside_inner_html(logo_uri, boy_uri, girl_uri, wa_qr, web_qr, maps_qr) -> str:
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
    return f"""
    {shared_style_c_bg(side="OUTSIDE", include_storybook=False)}
    <div class="panels">
      <!-- OUTSIDE LEFT (3×7 ft) -->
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
        <div style="margin-top:26px;margin-right:22px;">{divider_ornament("#C5B089")}</div>
        <div style="margin-top:24px;margin-right:22px;padding:12px 34px;border-radius:16px;background:linear-gradient(135deg, #0D2B6B, #173F8A);box-shadow:0 8px 20px rgba(13,43,107,0.18);">
          <span style="font-size:26px;font-weight:900;letter-spacing:0.08em;color:#FFF;">ADMISSION <span style="color:#FACC15;">OPEN</span></span>
        </div>
        <div style="margin-top:28px;margin-right:22px;font-size:12.5px;font-weight:850;letter-spacing:0.26em;color:#4F7563;">OUR PROGRAMMES</div>
        <div style="margin-top:12px;margin-right:24px;display:flex;flex-direction:column;gap:10px;">{prog_html}</div>
        <div style="margin-top:auto;margin-right:16px;display:flex;flex-direction:column;align-items:center;">
          <img class="mascot" src="{boy_uri}" style="width:236px;margin-bottom:10px;" alt="Boy Mascot">
          <div style="font-size:12px;font-weight:800;letter-spacing:0.20em;color:#5E7B6D;">HAPPY BEGINNINGS START HERE</div>
        </div>
        <div class="badge-action badge-push" style="right:62px;">PUSH</div>
      </div>

      <!-- OUTSIDE RIGHT (3×7 ft) -->
      <div class="door-panel">
        <div style="margin-left:18px;margin-top:14px;">
          <div style="font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">VISIT &amp; CONNECT</div>
          <div style="font-size:46px;font-weight:900;color:#14315B;letter-spacing:-0.03em;margin-top:2px;line-height:1.05;">Welcome!</div>
        </div>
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
        <div class="card" style="margin-top:16px;margin-left:24px;">
          <div class="card-title">{icon_svg("pin", "#B56A48", 17)} Campus Address</div>
          <div style="font-size:15.2px;font-weight:700;color:#14315B;line-height:1.45;">
            Hall 2, 2nd Floor, Parthvi Prime,<br>
            Opp. Kasindra Gate, Kasindra,<br>
            Ahmedabad – 382210
          </div>
        </div>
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
        <div class="badge-action badge-push" style="left:62px;">PUSH</div>
      </div>
    </div>"""


def build_inside_inner_html(logo_uri, boy_uri, girl_uri) -> str:
    lv_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:20px;width:406px;padding:12px 0;border-bottom:1.3px solid rgba(197,176,137,0.44);">
          <span style="font-size:60px;font-weight:900;color:{col};line-height:0.86;width:54px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:32px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in [("H", "Harmony", "#4F7563"), ("U", "Understanding", "#2C5E8A"), ("G", "Gratitude", "#B57A42"), ("S", "Safety", "#14315B")]
    )
    rv_html = "".join(
        f"""<div style="display:flex;align-items:baseline;gap:16px;width:406px;padding:6.5px 0;border-bottom:1.1px solid rgba(197,176,137,0.38);">
          <span style="font-size:39px;font-weight:900;color:{col};line-height:0.86;width:42px;text-align:center;flex-shrink:0;">{ltr}</span>
          <span style="font-size:25px;font-weight:700;color:#14315B;letter-spacing:-0.02em;">{word}</span>
        </div>"""
        for ltr, word, col in [
            ("G", "Growth", "#4F7563"), ("I", "Imagination", "#2C5E8A"), ("G", "Goodness", "#B57A42"),
            ("G", "Gentleness", "#9C6076"), ("L", "Laughter", "#C9723F"), ("E", "Exploration", "#4F7563"), ("S", "Shine", "#14315B"),
        ]
    )
    left_med = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:7px;">
          <div style="width:58px;height:58px;border-radius:999px;background:#FFF;border:1.6px solid rgba(197,176,137,0.62);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(13,43,107,0.05);">{icon_svg(ic, col, 26, 1.95)}</div>
          <span style="font-size:12.5px;font-weight:750;color:#3E554B;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in [("book", "Stories", "#4F7563"), ("sprout", "Kindness", "#4F7563"), ("heart", "Values", "#B96953")]
    )
    right_med = "".join(
        f"""<div style="display:flex;flex-direction:column;align-items:center;gap:7px;">
          <div style="width:58px;height:58px;border-radius:999px;background:#FFF;border:1.6px solid rgba(197,176,137,0.62);display:flex;align-items:center;justify-content:center;box-shadow:0 4px 12px rgba(13,43,107,0.05);">{icon_svg(ic, col, 26, 1.95)}</div>
          <span style="font-size:12.5px;font-weight:750;color:#5B4A32;letter-spacing:0.06em;">{lbl}</span>
        </div>"""
        for ic, lbl, col in [("key", "Wisdom", "#A67C32"), ("globe", "Wonder", "#2C6B8E"), ("brush", "Creativity", "#B96953")]
    )
    return f"""
    {shared_style_c_bg(side="INSIDE", include_storybook=True)}
    <div class="panels">
      <!-- INSIDE LEFT (3×7 ft) -->
      <div class="door-panel">
        <div style="margin-right:20px;">
          <img class="logo" src="{logo_uri}" style="width:320px;" alt="Hugs and Giggles">
        </div>
        <div style="margin-top:34px;margin-right:20px;font-size:12.5px;font-weight:800;letter-spacing:0.30em;color:#8D754A;">CORE VALUES • H U G S</div>
        <div style="margin-top:8px;margin-right:26px;display:flex;flex-direction:column;">{lv_html}</div>
        <div style="margin-top:44px;margin-right:24px;">{divider_ornament("#C5B089")}</div>
        <div style="margin-top:24px;margin-right:24px;font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#547A68;">KEYS TO WISDOM</div>
        <div style="margin-top:12px;margin-right:24px;max-width:400px;font-size:27px;font-weight:800;line-height:1.28;letter-spacing:-0.02em;color:#14315B;">
          &ldquo;Knowledge is the <span style="color:#4F7563;">seed.</span><br>Kindness is the <span style="color:#B57A42;">sunlight.</span>&rdquo;
        </div>
        <div style="margin-top:22px;margin-right:24px;display:flex;gap:28px;justify-content:center;">{left_med}</div>
        <div style="margin-top:auto;margin-right:16px;display:flex;flex-direction:column;align-items:center;">
          <img class="mascot" src="{boy_uri}" style="width:240px;margin-bottom:10px;" alt="Boy Mascot">
          <div style="font-size:12.5px;font-weight:800;letter-spacing:0.22em;color:#5E7B6D;">ROOTED IN LOVE</div>
        </div>
        <div class="badge-action badge-pull" style="right:62px;">PULL</div>
      </div>

      <!-- INSIDE RIGHT (3×7 ft) -->
      <div class="door-panel">
        <div style="margin-left:20px;margin-top:20px;">
          <div style="font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">OPEN THE DOOR TO</div>
          <div style="font-size:48px;font-weight:900;color:#14315B;letter-spacing:-0.03em;margin-top:2px;line-height:1.05;">Discovery</div>
        </div>
        <div style="margin-top:34px;margin-left:20px;font-size:12.5px;font-weight:800;letter-spacing:0.30em;color:#A56B45;">CORE VALUES • G I G G L E S</div>
        <div style="margin-top:8px;margin-left:26px;display:flex;flex-direction:column;">{rv_html}</div>
        <div style="margin-top:26px;margin-left:24px;">{divider_ornament("#C5B089")}</div>
        <div style="margin-top:24px;margin-left:24px;font-size:12.5px;font-weight:800;letter-spacing:0.28em;color:#A67C32;">A PATH TO DISCOVERY</div>
        <div style="margin-top:12px;margin-left:24px;max-width:400px;font-size:27px;font-weight:800;line-height:1.28;letter-spacing:-0.02em;color:#14315B;">
          &ldquo;Every question opens<br>a door to <span style="color:#B46B43;">wisdom.</span>&rdquo;
        </div>
        <div style="margin-top:22px;margin-left:24px;display:flex;gap:28px;justify-content:center;">{right_med}</div>
        <div style="margin-top:auto;margin-left:16px;display:flex;flex-direction:column;align-items:center;">
          <img class="mascot" src="{girl_uri}" style="width:236px;margin-bottom:10px;" alt="Girl Mascot">
          <div style="padding:7px 18px;border-radius:999px;background:rgba(255,255,255,0.88);border:1px solid rgba(197,176,137,0.55);">
            <span class="motto" style="font-size:15px;">Play<span class="dot" style="color:#B57A42;">•</span>Learn<span class="dot" style="color:#B57A42;">•</span>Explore<span class="dot" style="color:#B57A42;">•</span>Grow</span>
          </div>
        </div>
        <div class="badge-action badge-pull" style="left:62px;">PULL</div>
      </div>
    </div>"""


def export_panel_300dpi(browser: str, html: str, out_jpg: Path, qa_thumb: Path):
    with tempfile.TemporaryDirectory() as tmp:
        hp = Path(tmp) / "panel.html"
        pdf_p = Path(tmp) / "panel.pdf"
        hp.write_text(html, encoding="utf-8")

        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--print-to-pdf-no-header", f"--print-to-pdf={pdf_p}",
            "--virtual-time-budget=6000", hp.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        pdf = pdfium.PdfDocument(str(pdf_p))
        page = pdf[0]
        pw, ph = page.get_size()  # points (target 259.2 x 604.8)
        scale_x = TARGET_W / pw
        bitmap = page.render(scale=scale_x)
        pil_img = bitmap.to_pil().convert("RGB")
        page.close()
        pdf.close()

        # Snap to exact 10,800 x 25,200 if floating-point rounding differs by 1px
        if pil_img.size != (TARGET_W, TARGET_H):
            pil_img = pil_img.resize((TARGET_W, TARGET_H), Image.Resampling.LANCZOS)

        pil_img.save(out_jpg, "JPEG", quality=92, dpi=(300, 300), subsampling=0, optimize=True)
        size_mb = out_jpg.stat().st_size / (1024 * 1024)
        print(f"SAVED {out_jpg.name} | {pil_img.width}x{pil_img.height} px @ 300 DPI | {size_mb:.2f} MB")

        # Save lightweight QA inspection thumbnail directly from the REAL final JPG
        thumb = pil_img.copy()
        thumb.thumbnail((720, 1680), Image.Resampling.LANCZOS)
        thumb.save(qa_thumb, "JPEG", quality=88)

        del thumb, pil_img, bitmap
        gc.collect()


def write_instructions():
    txt = """========================================================================
  HUGS AND GIGGLES — FINAL MAIN FRONT GLASS DOOR VINYL PRINT PACK
========================================================================

EXACT PANEL SIZE:
  • Width  : 36 inches (3 ft)
  • Height : 84 inches (7 ft)
  • Qty    : 2 Glass Panels (4 printed faces total = Outside + Inside)
  • Resolution : TRUE 300 DPI (10,800 × 25,200 px per file)
  • Bleed  : NONE (Exact trim size 36 × 84 in)
  • Color  : Style C — Pairing 1 (LOCKED)
             OUTSIDE (both doors IDENTICAL): Warm Ivory / Champagne (#FAF4E8)
             INSIDE  (both doors IDENTICAL): Calm Soft Sage / Eucalyptus (#E6F0EA)
  • Badges : High-Visibility Bold Option A (Solid Navy PUSH • Solid Deep Sage PULL)

DOOR SWING:
  • Both glass doors swing INWARD (one opens Left, one opens Right).
  • OUTSIDE face = PUSH
  • INSIDE face  = PULL

FILES INCLUDED (DO NOT MIX UP LEFT & RIGHT!):
  1. FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Left_PUSH_3x7ft_300DPI.jpg
     -> Paste on OUTSIDE face of the LEFT door (standing outside facing in).
        Shows: H&G Logo, ADMISSION OPEN, 5 Programmes, Boy Mascot, PUSH.

  2. FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Right_PUSH_3x7ft_300DPI.jpg
     -> Paste on OUTSIDE face of the RIGHT door (standing outside facing in).
        Shows: Welcome!, Timings, Contact, Address, 3 QRs, Girl Mascot, PUSH.

  3. FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Left_PULL_3x7ft_300DPI.jpg
     -> Paste on INSIDE face of the LEFT door (standing INSIDE looking out!).
        Shows: H&G Logo, H-U-G-S Values, Keys to Wisdom, Boy Mascot, PULL.
        *(NOTE: This sits directly behind Outside RIGHT glass panel!)*

  4. FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Right_PULL_3x7ft_300DPI.jpg
     -> Paste on INSIDE face of the RIGHT door (standing INSIDE looking out!).
        Shows: Discovery, G-I-G-G-L-E-S Values, Path to Discovery, Girl Mascot, PULL.
        *(NOTE: This sits directly behind Outside LEFT glass panel!)*

VINYL MATERIAL RECOMMENDATION FOR PRINTER:
  • Use OPAQUE BLOCKOUT ADHESIVE VINYL (Matte Lamination recommended to
    prevent glare and keep colors soft & calm like frosted ivory) — pasted
    back-to-back on Outside & Inside faces so neither side shows through.
  • OR use 3-LAYER DOUBLE-SIDED BLOCKOUT VINYL if your vendor offers it.

QR CODES (ALL 3 TESTED & VERIFIED VECTOR):
  • WhatsApp    : +91 85117 41151 Enquiry Link
  • Website     : https://hugsandgigglespreschool.netlify.app/
  • Google Maps : Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad

BRAND NOTE:
  • Official spelling: Parthvi Prime (NOT Parthiv)
  • Temporary trademark note: No ® symbol used
  • Font: Inter (100% vector embedded)
========================================================================
"""
    (FINAL_DIR / "INSTALLER_AND_PRINT_INSTRUCTIONS.txt").write_text(txt, encoding="utf-8")
    print("Saved INSTALLER_AND_PRINT_INSTRUCTIONS.txt")


def stitch_preview_sheets():
    """Build synchronized WhatsApp-friendly previews straight from the real QA thumbs."""
    from PIL import ImageDraw, ImageFont
    PREVIEW_DIR = BASE_DIR / "final_fusion_preview"
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    ol = QA_DIR / "qa_outside_left.jpg"
    or_ = QA_DIR / "qa_outside_right.jpg"
    il = QA_DIR / "qa_inside_left.jpg"
    ir = QA_DIR / "qa_inside_right.jpg"
    if not all(p.exists() for p in (ol, or_, il, ir)):
        return

    try:
        tf = ImageFont.truetype(str(INTER_FONT), 34)
        sf = ImageFont.truetype(str(INTER_FONT), 18)
    except Exception:
        tf = sf = ImageFont.load_default()

    def make_pair(left_p: Path, right_p: Path, title: str, sub: str, dest: Path):
        c = Image.new("RGB", (1360, 1580), (241, 239, 234))
        dr = ImageDraw.Draw(c)
        dr.text((64, 28), title, fill=(13, 43, 107), font=tf)
        dr.text((64, 74), sub, fill=(90, 106, 128), font=sf)
        lp = Image.open(left_p).convert("RGB").resize((600, 1400), Image.Resampling.LANCZOS)
        rp = Image.open(right_p).convert("RGB").resize((600, 1400), Image.Resampling.LANCZOS)
        dr.rounded_rectangle([54, 112, 1306, 1536], radius=12, fill=(195, 202, 210))
        c.paste(lp, (72, 124))
        c.paste(rp, (688, 124))
        dr.rectangle([672, 124, 688, 1524], fill=(176, 184, 194))
        dr.text((72, 1546), "LEFT DOOR (3 x 7 ft)", fill=(102, 117, 139), font=sf)
        dr.text((1116, 1546), "RIGHT DOOR (3 x 7 ft)", fill=(102, 117, 139), font=sf)
        c.save(dest, "JPEG", quality=89, optimize=True)
        print(f"Synced {dest.name} ({dest.stat().st_size // 1024} KB)")

    out_prev = PREVIEW_DIR / "Front_OUTSIDE_Branding_StyleC_PUSH_PREVIEW.jpg"
    in_prev = PREVIEW_DIR / "Fusion_Opt3_Opt7_StyleC_INSIDE_PULL_PREVIEW.jpg"
    make_pair(ol, or_, "OUTSIDE Branding Side — Warm Ivory (FINAL)", "Both Doors Identical Warm Ivory  •  Bold Solid Navy PUSH  •  3 Vector QRs", out_prev)
    make_pair(il, ir, "INSIDE Fusion Theme — Calm Sage (FINAL)", "Both Doors Identical Soft Sage  •  Bold Solid Sage PULL  •  Option 3 + Option 7", in_prev)

    sheet = Image.new("RGB", (2000, 1280), (241, 239, 234))
    dr = ImageDraw.Draw(sheet)
    dr.text((54, 28), "Hugs and Giggles — FINAL Main Front Glass Doors (2 x 3x7 ft • Pairing 1)", fill=(13, 43, 107), font=tf)
    dr.text((54, 74), "OUTSIDE: Both Warm Ivory (Bold Navy PUSH)   |   INSIDE: Both Calm Sage (Bold Sage PULL)", fill=(90, 106, 128), font=sf)
    for path, x in [(out_prev, 54), (in_prev, 1026)]:
        im = Image.open(path).convert("RGB")
        im.thumbnail((920, 1090), Image.Resampling.LANCZOS)
        ox = x + (920 - im.width) // 2
        oy = 132 + (1090 - im.height) // 2
        dr.rounded_rectangle([x - 6, 126, x + 926, 1228], radius=16, fill=(255, 255, 255), outline=(220, 222, 226), width=2)
        sheet.paste(im, (ox, oy))
    sheet_dest = PREVIEW_DIR / "COMPLETE_DOOR_PLAN_OUTSIDE_AND_INSIDE_SHEET.jpg"
    sheet.save(sheet_dest, "JPEG", quality=88, optimize=True)
    print(f"Synced {sheet_dest.name} ({sheet_dest.stat().st_size // 1024} KB)")


def export_panel_preview_only(browser: str, html: str, qa_thumb: Path):
    with tempfile.TemporaryDirectory() as tmp:
        hp = Path(tmp) / "panel.html"
        pdf_p = Path(tmp) / "panel.pdf"
        hp.write_text(html, encoding="utf-8")
        cmd = [
            browser, "--headless=new", "--disable-gpu", "--no-sandbox",
            "--print-to-pdf-no-header", f"--print-to-pdf={pdf_p}",
            "--virtual-time-budget=6000", hp.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pdf = pdfium.PdfDocument(str(pdf_p))
        page = pdf[0]
        pw, _ = page.get_size()
        bitmap = page.render(scale=720 / pw)
        pil_img = bitmap.to_pil().convert("RGB")
        page.close()
        pdf.close()
        pil_img.save(qa_thumb, "JPEG", quality=90)
        print(f"PREVIEW QA {qa_thumb.name} ({pil_img.size})")


def main():
    import sys
    preview_only = "--preview-only" in sys.argv
    FINAL_DIR.mkdir(parents=True, exist_ok=True)
    QA_DIR.mkdir(parents=True, exist_ok=True)

    browser = find_browser()
    font_uri = b64_uri(INTER_FONT)
    logo_uri = b64_uri(LOGO_PATH)
    boy_uri = b64_uri(BOY_PATH)
    girl_uri = b64_uri(GIRL_PATH)
    wa_qr = make_qr_svg_uri(WA_URL, 160)
    web_qr = make_qr_svg_uri(WEBSITE_URL, 160)
    maps_qr = make_qr_svg_uri(MAPS_URL, 160)

    outside_inner = build_outside_inner_html(logo_uri, boy_uri, girl_uri, wa_qr, web_qr, maps_qr)
    inside_inner = build_inside_inner_html(logo_uri, boy_uri, girl_uri)

    jobs = [
        ("LEFT", outside_inner, FINAL_DIR / "FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Left_PUSH_3x7ft_300DPI.jpg", QA_DIR / "qa_outside_left.jpg"),
        ("RIGHT", outside_inner, FINAL_DIR / "FINAL_Main_Glass_Door_Front_Vinyl_OUTSIDE_Right_PUSH_3x7ft_300DPI.jpg", QA_DIR / "qa_outside_right.jpg"),
        ("LEFT", inside_inner, FINAL_DIR / "FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Left_PULL_3x7ft_300DPI.jpg", QA_DIR / "qa_inside_left.jpg"),
        ("RIGHT", inside_inner, FINAL_DIR / "FINAL_Main_Glass_Door_Front_Vinyl_INSIDE_Right_PULL_3x7ft_300DPI.jpg", QA_DIR / "qa_inside_right.jpg"),
    ]
    for crop_side, inner, out_p, qa_p in jobs:
        html = wrap_single_door_pdf_html(font_uri=font_uri, side_crop=crop_side, full_inner_html=inner)
        if preview_only:
            export_panel_preview_only(browser, html, qa_p)
        else:
            export_panel_300dpi(browser, html, out_p, qa_p)

    stitch_preview_sheets()
    if not preview_only:
        write_instructions()


if __name__ == "__main__":
    main()
