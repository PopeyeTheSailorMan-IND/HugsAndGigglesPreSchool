"""
Hugs and Giggles — January 2027 & Value Social Media Poster Pack Generator
Pure Social-Media Design Standard (No Letterpad Look), Inter Font, No (R)
Exports BOTH:
  - IG / FB Feed:     2160 x 2700 px (1080x1350 @ 2x)
  - WhatsApp Status:  1600 x 2844 px (800x1422 @ 2x -> exact 9:16!)

Posters generated:
  1. Uttarayan_2027        -> Happy Uttarayan / Makar Sankranti 2027
  2. Republic_Day_2027     -> Happy Republic Day 2027 (26 Jan)
  3. NEP_2020_Age_Checker  -> Which Class in 2027-28? (Save Magnet!)
  4. Uniform_And_Bag_Showcase -> Official Uniform & Sky Blue Bag Showcase
"""

import base64
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from io import BytesIO
from pathlib import Path

from PIL import Image
from reportlab.graphics.barcode import qr
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = BASE_DIR.parent
BOARD_ASSETS = WORKSPACE / "Designing" / "Name_Display_Board_50x4ft" / "assets"
FASCIA_ASSETS = WORKSPACE / "Designing" / "Fascia_Banner_55x9ft" / "assets"
KIT_ASSETS = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets"
UNIFORM_PHOTO = WORKSPACE / "Designing" / "Uniform_Exploration_Pack" / "assets" / "option_b_varsity.jpg"
BAG_PHOTO = WORKSPACE / "Designing" / "School_Bag" / "Hugs_and_Giggles_Selected_School_Bag_HD.png"
BADGE_PNG = WORKSPACE / "Designing" / "School_Uniform_Final" / "badge_artwork" / "HG_Shield_Badge_Print_Ready.png"

WA_URL = (
    "https://wa.me/918511741151?text="
    "Hi%20Hugs%20and%20Giggles%2C%20I%20would%20like%20to%20enquire%20about%20Admissions."
)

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


def uniform_crop_b64(path: Path) -> str:
    im = Image.open(path).convert("RGB")
    # Tight clean crop showing boy front, girl front, back view
    cropped = im.crop((130, 18, 1214, 744))
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def bag_trim_b64(path: Path) -> str:
    """Trim extra white/gray background around the selected bag photo & make soft background transparent."""
    im = Image.open(path).convert("RGBA")
    # Sample top-left bg color and crop gently
    w, h = im.size
    cropped = im.crop((int(w * 0.08), int(h * 0.05), int(w * 0.92), int(h * 0.95)))
    cropped.thumbnail((1100, 1300), Image.Resampling.LANCZOS)
    buf = BytesIO()
    cropped.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


def build_qr_svg(url: str, size: int = 84) -> str:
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
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.25:.2f}" height="{cell + 0.25:.2f}" fill="#0D2B6B"/>'
                )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" shape-rendering="crispEdges">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        f'{"".join(rects)}</svg>'
    )


def load_common_assets():
    return {
        "logo_noR": b64_uri(BOARD_ASSETS / "logo_top_noR.png"),
        "logo_sub1": b64_uri(FASCIA_ASSETS / "logo_sub1.png"),
        "logo_sub2": b64_uri(FASCIA_ASSETS / "logo_sub2.png"),
        "boy": b64_uri(KIT_ASSETS / "orig_boy_clean.png"),
        "girl": b64_uri(KIT_ASSETS / "orig_girl_clean.png"),
        "uniform": uniform_crop_b64(UNIFORM_PHOTO),
        "bag": bag_trim_b64(BAG_PHOTO),
        "badge": b64_uri(BADGE_PNG),
        "qr": build_qr_svg(WA_URL, size=82),
        "qr_lg": build_qr_svg(WA_URL, size=94),
    }


def contact_strip_html(qr_svg: str, theme: str = "navy", wide: bool = False) -> str:
    bg = "rgba(13,43,107,0.95)" if theme == "navy" else "rgba(255,255,255,0.95)"
    fg = "#FFFFFF" if theme == "navy" else "#0D2B6B"
    sub = "#DBEAFE" if theme == "navy" else "#334155"
    accent = "#FACC15" if theme == "navy" else "#EA580C"
    pad = "14px 20px" if not wide else "18px 24px"
    qr_sz = 72 if not wide else 84
    return f"""
    <div style="
      display:flex;align-items:center;justify-content:space-between;gap:14px;
      background:{bg};backdrop-filter:blur(10px);
      padding:{pad};border-radius:20px;
      box-shadow:0 14px 36px rgba(13,43,107,0.22);
      border:1.5px solid {'rgba(255,255,255,0.16)' if theme=='navy' else 'rgba(13,43,107,0.12)'};
      position:relative;z-index:20;
    ">
      <div style="min-width:0;flex:1;">
        <div style="font-size:{11.5 if not wide else 13}px;font-weight:800;letter-spacing:0.6px;color:{accent};text-transform:uppercase;">
          Call / WhatsApp for Campus Visit
        </div>
        <div style="font-size:{25 if not wide else 28}px;font-weight:900;color:{fg};letter-spacing:-0.6px;line-height:1.1;margin-top:2px;">
          +91 85117 41151
        </div>
        <div style="font-size:{11.5 if not wide else 13}px;font-weight:600;color:{sub};margin-top:4px;line-height:1.3;">
          Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210
        </div>
        <div style="font-size:{10.5 if not wide else 11.5}px;font-weight:700;color:{accent};margin-top:3px;letter-spacing:0.2px;">
          Play • Learn • Explore • Grow &nbsp;|&nbsp; School 8:30 AM–12:30 PM &nbsp;•&nbsp; Day Care 8:30 AM–6:30 PM
        </div>
      </div>
      <div style="background:#FFFFFF;padding:5px;border-radius:12px;flex-shrink:0;display:flex;flex-direction:column;align-items:center;box-shadow:0 4px 12px rgba(0,0,0,0.15);">
        <div style="width:{qr_sz}px;height:{qr_sz}px;display:flex;align-items:center;justify-content:center;">
          {qr_svg.replace('width="82" height="82"', f'width="{qr_sz}" height="{qr_sz}"').replace('width="94" height="94"', f'width="{qr_sz}" height="{qr_sz}"')}
        </div>
        <span style="font-size:8px;font-weight:900;color:#0D2B6B;letter-spacing:0.5px;margin-top:2px;">SCAN WHATSAPP</span>
      </div>
    </div>
    """


def logo_pill_html(a: dict, scale: float = 1.0) -> str:
    h_logo = int(46 * scale)
    return f"""
    <div style="
      display:inline-flex;align-items:center;gap:10px;
      background:rgba(255,255,255,0.92);backdrop-filter:blur(8px);
      padding:{int(7*scale)}px {int(16*scale)}px;border-radius:999px;
      box-shadow:0 8px 24px rgba(13,43,107,0.12);
      border:1.5px solid rgba(255,255,255,0.85);
    ">
      <img src="{a['logo_noR']}" style="height:{h_logo}px;width:auto;display:block;"/>
      <div style="display:flex;flex-direction:column;gap:2px;border-left:1.5px solid #CBD5E1;padding-left:9px;">
        <img src="{a['logo_sub1']}" style="height:{int(13*scale)}px;width:auto;display:block;"/>
        <img src="{a['logo_sub2']}" style="height:{int(12*scale)}px;width:auto;display:block;"/>
      </div>
    </div>
    """


# ============================================================
# POST 1: HAPPY UTTARAYAN 2027 (Modern Papercraft Kite Sky)
# ============================================================
def html_uttarayan(a: dict, w: int, h: int, is_status: bool = False) -> str:
    top_pad = 58 if is_status else 34
    hero_top = 470 if is_status else 350
    title_sz = 92 if is_status else 92
    sub_sz = 27 if is_status else 25
    kite_scale = 0.88 if is_status else 1.0
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>{FONTS_LINK}
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    width:{w}px; height:{h}px; font-family:'Inter',sans-serif;
    overflow:hidden; position:relative;
    background: linear-gradient(180deg, #0EA5E9 0%, #38BDF8 30%, #BAE6FD 62%, #FEF3C7 88%, #FDBA74 100%);
  }}
  .sun {{
    position:absolute; width:{520 if is_status else 430}px; height:{520 if is_status else 430}px;
    border-radius:50%;
    background: radial-gradient(circle, #FFF7ED 0%, #FEF08A 42%, rgba(250,204,21,0.35) 68%, rgba(250,204,21,0) 76%);
    top:{260 if is_status else 170}px; left:50%; transform:translateX(-50%);
    pointer-events:none;
  }}
  .content {{
    position:relative; z-index:10; width:100%; height:100%;
    padding:{top_pad}px 42px {36 if is_status else 26}px;
    display:flex; flex-direction:column; justify-content:space-between;
  }}
</style></head>
<body>
  <div class="sun"></div>

  <!-- Rich Layered SVG Kite & Ahmedabad Rooftop Art -->
  <svg viewBox="0 0 1080 1350" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;" preserveAspectRatio="xMidYMax slice">
    <defs>
      <filter id="sh" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="14" stdDeviation="12" flood-color="#0D2B6B" flood-opacity="0.22"/>
      </filter>
      <linearGradient id="kOrange" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#FB923C"/><stop offset="100%" stop-color="#EA580C"/>
      </linearGradient>
      <linearGradient id="kNavy" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#1E40AF"/><stop offset="100%" stop-color="#0D2B6B"/>
      </linearGradient>
      <linearGradient id="kPink" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#F43F5E"/><stop offset="100%" stop-color="#BE123C"/>
      </linearGradient>
      <linearGradient id="kGreen" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#4ADE80"/><stop offset="100%" stop-color="#15803D"/>
      </linearGradient>
      <linearGradient id="kYellow" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#FEF08A"/><stop offset="100%" stop-color="#F59E0B"/>
      </linearGradient>
      <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="#92400E"/><stop offset="100%" stop-color="#451A03"/>
      </linearGradient>
    </defs>

    <!-- Soft Fluffy Clouds -->
    <g fill="#FFFFFF" opacity="0.88">
      <circle cx="95" cy="390" r="68"/><circle cx="165" cy="375" r="82"/><circle cx="240" cy="400" r="62"/>
      <circle cx="880" cy="440" r="72"/><circle cx="965" cy="420" r="95"/><circle cx="1040" cy="455" r="68"/>
      <circle cx="480" cy="1090" r="110" opacity="0.55"/><circle cx="620" cy="1110" r="95" opacity="0.55"/>
    </g>

    <!-- Floating Decorative Kite Strings -->
    <path d="M 275 685 C 330 850, 210 950, 390 1090" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-dasharray="10 8" opacity="0.85"/>
    <path d="M 800 660 C 740 830, 860 940, 690 1090" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-dasharray="10 8" opacity="0.85"/>
    <path d="M 545 810 C 560 930, 510 1010, 550 1120" fill="none" stroke="#FEF08A" stroke-width="3.5" opacity="0.9"/>

    <!-- Distant Tiny Kites -->
    <g transform="translate(115, 535) rotate(-22) scale(0.45)" opacity="0.9">
      <polygon points="0,-100 85,0 0,100 -85,0" fill="url(#kGreen)" stroke="#FFFFFF" stroke-width="5"/>
      <polygon points="-24,100 24,100 0,145" fill="#FACC15"/>
    </g>
    <g transform="translate(965, 540) rotate(24) scale(0.48)" opacity="0.92">
      <polygon points="0,-100 85,0 0,100 -85,0" fill="url(#kYellow)" stroke="#FFFFFF" stroke-width="5"/>
      <polygon points="-24,100 24,100 0,145" fill="#F97316"/>
    </g>
    <g transform="translate(940, 875) rotate(-14) scale(0.38)" opacity="0.88">
      <polygon points="0,-100 85,0 0,100 -85,0" fill="url(#kNavy)" stroke="#FFFFFF" stroke-width="5"/>
      <polygon points="-24,100 24,100 0,145" fill="#38BDF8"/>
    </g>

    <!-- HERO KITE LEFT (Bright Orange Patang) -->
    <g transform="translate(275, 680) rotate(-16) scale({1.22*kite_scale})" filter="url(#sh)">
      <!-- Tail -->
      <path d="M0,125 Q-22,175 18,225 Q40,255 8,295" fill="none" stroke="#FACC15" stroke-width="9" stroke-linecap="round"/>
      <polygon points="0,108 32,148 -32,148" fill="#FACC15"/>
      <!-- Body -->
      <polygon points="0,-125 112,0 0,125 -112,0" fill="url(#kOrange)"/>
      <!-- Decorative diagonal color patch -->
      <polygon points="0,-125 112,0 0,0" fill="#FACC15" opacity="0.95"/>
      <polygon points="0,0 112,0 0,125" fill="#FB7185" opacity="0.45"/>
      <polygon points="0,-125 112,0 0,125 -112,0" fill="none" stroke="#FFFFFF" stroke-width="6"/>
      <!-- Bamboo spars -->
      <line x1="0" y1="-125" x2="0" y2="125" stroke="#7C2D12" stroke-width="4.5" opacity="0.65"/>
      <path d="M -112 0 Q 0 -48 112 0" fill="none" stroke="#7C2D12" stroke-width="4.5" opacity="0.65"/>
      <!-- Cute white dot pattern -->
      <circle cx="-46" cy="-18" r="10" fill="#FFFFFF" opacity="0.8"/>
      <circle cx="46" cy="-18" r="10" fill="#0D2B6B" opacity="0.18"/>
      <circle cx="0" cy="48" r="14" fill="#FFFFFF" opacity="0.85"/>
    </g>

    <!-- HERO KITE RIGHT (Pink & Navy Patang) -->
    <g transform="translate(805, 650) rotate(17) scale({1.16*kite_scale})" filter="url(#sh)">
      <path d="M0,125 Q26,178 -16,232 Q-38,262 -10,305" fill="none" stroke="#4ADE80" stroke-width="9" stroke-linecap="round"/>
      <polygon points="0,108 32,148 -32,148" fill="#4ADE80"/>
      <polygon points="0,-125 112,0 0,125 -112,0" fill="url(#kPink)"/>
      <polygon points="0,-125 -112,0 0,0" fill="url(#kNavy)"/>
      <polygon points="0,0 112,0 0,125" fill="#FACC15" opacity="0.9"/>
      <polygon points="0,-125 112,0 0,125 -112,0" fill="none" stroke="#FFFFFF" stroke-width="6"/>
      <line x1="0" y1="-125" x2="0" y2="125" stroke="#FFFFFF" stroke-width="4" opacity="0.7"/>
      <path d="M -112 0 Q 0 -48 112 0" fill="none" stroke="#FFFFFF" stroke-width="4" opacity="0.7"/>
      <circle cx="-45" cy="-18" r="12" fill="#FACC15" opacity="0.95"/>
      <circle cx="45" cy="24" r="11" fill="#0D2B6B" opacity="0.75"/>
    </g>

    <!-- HERO KITE CENTER (Lush Green + Yellow Patang) -->
    <g transform="translate(545, 790) rotate(-3) scale({1.02*kite_scale})" filter="url(#sh)">
      <path d="M0,125 Q-20,175 18,225" fill="none" stroke="#F97316" stroke-width="8" stroke-linecap="round"/>
      <polygon points="0,108 28,144 -28,144" fill="#F97316"/>
      <polygon points="0,-125 108,0 0,125 -108,0" fill="url(#kGreen)"/>
      <polygon points="0,-125 108,0 -108,0" fill="#FACC15"/>
      <polygon points="0,-55 48,0 0,55 -48,0" fill="#0D2B6B"/>
      <polygon points="0,-30 26,0 0,30 -26,0" fill="#FFFFFF"/>
      <polygon points="0,-125 108,0 0,125 -108,0" fill="none" stroke="#FFFFFF" stroke-width="6"/>
      <line x1="0" y1="-125" x2="0" y2="125" stroke="#14532D" stroke-width="4" opacity="0.5"/>
      <path d="M -108 0 Q 0 -45 108 0" fill="none" stroke="#14532D" stroke-width="4" opacity="0.5"/>
    </g>

    <!-- Cute Wooden Firki (Kite Spool) resting bottom-right -->
    <g transform="translate(865, 1085) rotate(-18) scale(0.95)" filter="url(#sh)">
      <rect x="-125" y="-12" width="250" height="24" rx="12" fill="url(#wood)"/>
      <rect x="-66" y="-56" width="132" height="112" rx="14" fill="#F97316"/>
      <!-- Wound thread lines -->
      <rect x="-66" y="-42" width="132" height="16" fill="#FACC15" opacity="0.9"/>
      <rect x="-66" y="-16" width="132" height="18" fill="#FB7185" opacity="0.9"/>
      <rect x="-66" y="14" width="132" height="16" fill="#FDE047" opacity="0.9"/>
      <rect x="-66" y="38" width="132" height="10" fill="#EA580C"/>
      <!-- Wooden spool discs -->
      <ellipse cx="-66" cy="0" rx="18" ry="68" fill="#78350F" stroke="#FDE68A" stroke-width="4"/>
      <ellipse cx="66" cy="0" rx="18" ry="68" fill="#78350F" stroke="#FDE68A" stroke-width="4"/>
    </g>

    <!-- Warm Golden Terracotta Rooftop Parapet Bottom Silhouette -->
    <path d="M 0 1165 L 0 1350 L 1080 1350 L 1080 1150 L 920 1150 L 920 1122 L 730 1122 L 730 1170 L 340 1170 L 340 1135 L 155 1135 L 155 1165 Z" fill="#C2410C" opacity="0.92"/>
    <path d="M 0 1205 L 0 1350 L 1080 1350 L 1080 1190 L 640 1190 L 640 1218 L 280 1218 L 280 1205 Z" fill="#7C2D12"/>

    <!-- Cheerful Confetti Sparks -->
    <g>
      <circle cx="150" cy="480" r="8" fill="#FACC15"/><circle cx="385" cy="495" r="7" fill="#FFFFFF"/>
      <circle cx="695" cy="470" r="9" fill="#F43F5E"/><circle cx="890" cy="495" r="7" fill="#FACC15"/>
      <circle cx="170" cy="870" r="10" fill="#FFFFFF"/><circle cx="425" cy="965" r="8" fill="#FACC15"/>
      <circle cx="695" cy="950" r="9" fill="#4ADE80"/>
    </g>
  </svg>

  <!-- Mascots peeking cheerfully on lower-left parapet -->
  <img src="{a['boy']}" style="position:absolute;left:{42 if not is_status else 32}px;bottom:{165 if not is_status else 220}px;height:{185 if not is_status else 215}px;width:auto;z-index:8;filter:drop-shadow(0 10px 18px rgba(13,43,107,0.22));"/>
  <img src="{a['girl']}" style="position:absolute;left:{175 if not is_status else 185}px;bottom:{160 if not is_status else 215}px;height:{182 if not is_status else 210}px;width:auto;z-index:8;filter:drop-shadow(0 10px 18px rgba(13,43,107,0.22));"/>

  <div class="content">
    <!-- Top Bar: Transparent Logo Pill + Angled Admission Open Sticker -->
    <div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;">
        {logo_pill_html(a, 1.0 if not is_status else 1.05)}
        <div style="
          background:#F97316;color:#FFFFFF;font-weight:900;
          font-size:{19 if not is_status else 20}px;letter-spacing:0.6px;
          padding:11px 22px;border-radius:16px;transform:rotate(4deg);
          border:3.5px solid #FFFFFF;box-shadow:0 10px 24px rgba(234,88,12,0.38);
          text-align:center;line-height:1.05;
        ">
          ADMISSION<br/><span style="font-size:25px;color:#FEF08A;">OPEN</span>
        </div>
      </div>

      <!-- Display Hero Title -->
      <div style="text-align:center;margin-top:{42 if not is_status else 85}px;">
        <div style="
          display:inline-block;background:#0D2B6B;color:#FACC15;
          font-weight:800;font-size:{16 if not is_status else 18}px;letter-spacing:2.4px;
          padding:7px 22px;border-radius:999px;text-transform:uppercase;
          box-shadow:0 8px 18px rgba(13,43,107,0.25);
        ">
          Makar Sankranti • 14 January 2027
        </div>
        <h1 style="
          margin-top:14px;font-size:{title_sz}px;font-weight:900;color:#0D2B6B;
          line-height:0.93;letter-spacing:-3.5px;
          text-shadow:0 6px 0 #FFFFFF, 0 14px 30px rgba(13,43,107,0.18);
        ">
          HAPPY<br/><span style="color:#EA580C;">UTTARAYAN</span>
        </h1>
        <p style="
          margin:14px auto 0;max-width:740px;font-size:{23 if is_status else 24}px;
          font-weight:700;color:#0D2B6B;line-height:1.3;
          background:rgba(255,255,255,0.74);backdrop-filter:blur(6px);
          display:inline-block;padding:8px 24px;border-radius:999px;
          white-space:{'normal' if is_status else 'nowrap'};
        ">
          Soar high with giggles, bright skies &amp; safe celebrations! <span style="display:inline-block;vertical-align:-3px;">🪁</span>
        </p>
      </div>
    </div>

    <!-- Bottom Compact Contact Strip + QR -->
    <div style="margin-top:auto;">
      <div style="text-align:right;margin-bottom:10px;">
        <span style="display:inline-block;background:#FEF08A;color:#0D2B6B;font-weight:900;font-size:15px;padding:7px 18px;border-radius:999px;transform:rotate(-2deg);box-shadow:0 6px 16px rgba(0,0,0,0.16);border:2px solid #FFFFFF;">
          🎁 Free Admission Kit • Early-Bird ₹2,000 OFF!
        </span>
      </div>
      {contact_strip_html(a['qr'] if not is_status else a['qr_lg'], theme="navy", wide=is_status)}
    </div>
  </div>
</body></html>"""


# ============================================================
# POST 2: HAPPY REPUBLIC DAY 2027 (Layered Tricolour Papercraft)
# ============================================================
def html_republic_day(a: dict, w: int, h: int, is_status: bool = False) -> str:
    top_pad = 58 if is_status else 34
    title_sz = 86 if is_status else 84
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>{FONTS_LINK}
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    width:{w}px; height:{h}px; font-family:'Inter',sans-serif;
    overflow:hidden; position:relative;
    background: linear-gradient(180deg, #FFF7ED 0%, #FFFFFF 46%, #F0FDF4 100%);
  }}
  .content {{
    position:relative; z-index:10; width:100%; height:100%;
    padding:{top_pad}px 42px {36 if is_status else 26}px;
    display:flex; flex-direction:column; justify-content:space-between;
  }}
</style></head>
<body>
  <!-- Layered Sculptural Tricolour Papercraft Hero -->
  <svg viewBox="0 0 1080 1350" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;" preserveAspectRatio="xMidYMax slice">
    <defs>
      <filter id="ps" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="-10" stdDeviation="16" flood-color="#0D2B6B" flood-opacity="0.14"/>
      </filter>
      <linearGradient id="saffron" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#FB923C"/><stop offset="100%" stop-color="#EA580C"/>
      </linearGradient>
      <linearGradient id="greenG" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#22C55E"/><stop offset="100%" stop-color="#15803D"/>
      </linearGradient>
    </defs>

    <!-- Soft Sunburst Halo behind Chakra -->
    <circle cx="540" cy="790" r="320" fill="#EFF6FF" opacity="0.9"/>
    <circle cx="540" cy="790" r="245" fill="#FFFFFF" opacity="0.95"/>

    <!-- Top Gentle Saffron Corner Ribbon -->
    <path d="M -20 -10 L 1100 -10 L 1100 130 Q 760 220 480 95 Q 200 -20 -20 85 Z" fill="#FFEDD5" opacity="0.95"/>

    <!-- Ashoka Chakra Inspired Playful Geometric Rosette -->
    <g transform="translate(540, 790)">
      <circle r="192" fill="none" stroke="#0D2B6B" stroke-width="16"/>
      <circle r="158" fill="none" stroke="#FACC15" stroke-width="5" stroke-dasharray="10 10" opacity="0.65"/>
      <circle r="28" fill="#0D2B6B"/>
      {''.join(
        f'<line x1="0" y1="-28" x2="0" y2="-185" stroke="#0D2B6B" stroke-width="6.5" stroke-linecap="round" transform="rotate({i*15})"/>'
        f'<circle cx="0" cy="-185" r="5" fill="#FFFFFF" transform="rotate({i*15 + 7.5})"/>'
        for i in range(24)
      )}
    </g>

    <!-- Sculpted Flowing Tricolour Paper Waves -->
    <path d="M -40 855 C 210 725, 420 960, 685 835 C 880 745, 980 820, 1120 770 L 1120 1380 L -40 1380 Z"
          fill="url(#saffron)" filter="url(#ps)"/>
    <path d="M -40 935 C 225 815, 450 1030, 720 915 C 905 835, 995 895, 1120 855 L 1120 1380 L -40 1380 Z"
          fill="#FFFFFF" filter="url(#ps)"/>
    <path d="M -40 1020 C 240 910, 470 1105, 745 1000 C 920 930, 1005 975, 1120 945 L 1120 1380 L -40 1380 Z"
          fill="url(#greenG)" filter="url(#ps)"/>

    <!-- Playful White Paper Airplanes (Future Citizens!) -->
    <g transform="translate(175, 595) rotate(-18) scale(1.05)" filter="url(#ps)">
      <polygon points="0,0 135,-36 42,28" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="3"/>
      <polygon points="42,28 135,-36 56,56" fill="#DBEAFE" stroke="#0D2B6B" stroke-width="3"/>
    </g>
    <path d="M 65 655 Q 115 640 165 618" fill="none" stroke="#EA580C" stroke-width="4" stroke-dasharray="10 10" opacity="0.85"/>

    <g transform="translate(880, 565) rotate(14) scale(0.95)" filter="url(#ps)">
      <polygon points="0,0 -120,-34 -38,24" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="3"/>
      <polygon points="-38,24 -120,-34 -48,50" fill="#DCFCE7" stroke="#0D2B6B" stroke-width="3"/>
    </g>
    <path d="M 995 620 Q 945 605 895 588" fill="none" stroke="#16A34A" stroke-width="4" stroke-dasharray="10 10" opacity="0.85"/>

    <!-- Joyful Floating Confetti Dots in Tricolour -->
    <g>
      <circle cx="110" cy="495" r="10" fill="#F97316"/>
      <circle cx="240" cy="465" r="7" fill="#16A34A"/>
      <circle cx="840" cy="460" r="9" fill="#F97316"/>
      <circle cx="955" cy="495" r="12" fill="#0D2B6B" opacity="0.8"/>
      <circle cx="155" cy="765" r="13" fill="#FACC15"/>
      <circle cx="915" cy="725" r="11" fill="#FACC15"/>
      <circle cx="315" cy="695" r="8" fill="#16A34A"/>
      <circle cx="775" cy="675" r="8" fill="#F97316"/>
    </g>
  </svg>

  <!-- Official Standard Boy & Girl Mascots standing proudly on the green wave -->
  <img src="{a['boy']}" style="position:absolute;left:{62 if not is_status else 58}px;bottom:{165 if not is_status else 225}px;height:{215 if not is_status else 245}px;width:auto;z-index:8;filter:drop-shadow(0 14px 22px rgba(13,43,107,0.22));"/>
  <img src="{a['girl']}" style="position:absolute;right:{62 if not is_status else 58}px;bottom:{165 if not is_status else 225}px;height:{210 if not is_status else 240}px;width:auto;z-index:8;filter:drop-shadow(0 14px 22px rgba(13,43,107,0.22));"/>

  <div class="content">
    <div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;">
        {logo_pill_html(a, 1.0 if not is_status else 1.05)}
        <div style="
          background:#0D2B6B;color:#FFFFFF;font-weight:900;
          font-size:{19 if not is_status else 20}px;letter-spacing:0.6px;
          padding:11px 22px;border-radius:16px;transform:rotate(3deg);
          border:3.5px solid #FFFFFF;box-shadow:0 10px 24px rgba(13,43,107,0.28);
          text-align:center;line-height:1.05;
        ">
          ADMISSION<br/><span style="font-size:25px;color:#FACC15;">OPEN</span>
        </div>
      </div>

      <div style="text-align:center;margin-top:{40 if not is_status else 92}px;">
        <div style="
          display:inline-flex;align-items:center;gap:10px;
          background:#FFFFFF;border:2px solid #F97316;color:#0D2B6B;
          font-weight:900;font-size:{16 if not is_status else 18}px;letter-spacing:2.4px;
          padding:7px 22px;border-radius:999px;text-transform:uppercase;
          box-shadow:0 6px 18px rgba(249,115,22,0.16);
        ">
          <span style="width:10px;height:10px;border-radius:50%;background:#F97316;"></span>
          26 January 2027 • 78th Republic Day
          <span style="width:10px;height:10px;border-radius:50%;background:#16A34A;"></span>
        </div>
        <h1 style="
          margin-top:16px;font-size:{title_sz}px;font-weight:900;
          line-height:0.95;letter-spacing:-3px;
          color:#0D2B6B;
        ">
          HAPPY<br/>
          <span style="color:#EA580C;">REPUBLIC</span> <span style="color:#15803D;">DAY</span>
        </h1>
        <p style="
          margin:16px auto 0;max-width:740px;font-size:{23 if not is_status else 25}px;
          font-weight:700;color:#0D2B6B;line-height:1.3;
        ">
          Nurturing proud, kind &amp; curious little citizens of tomorrow.
          <svg viewBox="0 0 30 20" width="30" height="20" style="vertical-align:-3px;margin-left:4px;border-radius:3px;box-shadow:0 1px 4px rgba(0,0,0,0.2);">
            <rect width="30" height="6.7" fill="#FF9933"/>
            <rect y="6.7" width="30" height="6.6" fill="#FFFFFF"/>
            <rect y="13.3" width="30" height="6.7" fill="#138808"/>
            <circle cx="15" cy="10" r="2.3" fill="none" stroke="#000080" stroke-width="0.8"/>
          </svg>
        </p>
      </div>
    </div>

    <div style="margin-top:auto;">
      <div style="text-align:center;margin-bottom:12px;">
        <span style="display:inline-block;background:#FFFFFF;color:#0D2B6B;font-weight:900;font-size:15px;padding:7px 20px;border-radius:999px;box-shadow:0 6px 18px rgba(0,0,0,0.18);">
          Playgroup • Nursery • Junior KG • Senior KG • Day Care
        </span>
      </div>
      {contact_strip_html(a['qr'] if not is_status else a['qr_lg'], theme="navy", wide=is_status)}
    </div>
  </div>
</body></html>"""


# ============================================================
# POST 3: NEP 2020 AGE CHECKER (Save-Magnet Viral Poster!)
# ============================================================
def html_nep_age_checker(a: dict, w: int, h: int, is_status: bool = False) -> str:
    top_pad = 54 if is_status else 32
    row_pad = "19px 24px" if is_status else "21px 26px"
    rows = [
        ("PLAYGROUP", "2 – 3 Yrs", "02 Jun 2024 – 01 Jun 2025", "#F97316", "#FFF7ED", "🧸"),
        ("NURSERY", "3 – 4 Yrs", "02 Jun 2023 – 01 Jun 2024", "#0EA5E9", "#F0F9FF", "🎨"),
        ("JUNIOR KG", "4 – 5 Yrs", "02 Jun 2022 – 01 Jun 2023", "#16A34A", "#F0FDF4", "📚"),
        ("SENIOR KG", "5 – 6 Yrs", "02 Jun 2021 – 01 Jun 2022", "#8B5CF6", "#F5F3FF", "🌟"),
        ("DAY CARE", "2+ Yrs", "Not below 2 years • Full-day care", "#0D2B6B", "#EFF6FF", "🏡"),
    ]
    row_html = "".join(
        f"""
        <div style="
          display:flex;align-items:center;justify-content:space-between;gap:16px;
          background:{bg};border:3px solid {color};border-left:14px solid {color};
          border-radius:20px;padding:{row_pad};
          box-shadow:0 8px 20px rgba(13,43,107,0.08);
        ">
          <div style="display:flex;align-items:center;gap:14px;min-width:0;">
            <span style="font-size:{36 if is_status else 34}px;line-height:1;">{icon}</span>
            <div>
              <div style="font-size:{29 if is_status else 27}px;font-weight:900;color:#0D2B6B;letter-spacing:-0.5px;line-height:1.05;">{name}</div>
              <div style="font-size:{16 if is_status else 15.5}px;font-weight:700;color:#334155;margin-top:3px;">DOB: {dob}</div>
            </div>
          </div>
          <div style="
            background:{color};color:#FFFFFF;font-weight:900;
            font-size:{22 if is_status else 21}px;padding:10px 20px;border-radius:999px;
            white-space:nowrap;flex-shrink:0;box-shadow:0 4px 12px rgba(0,0,0,0.14);
          ">{age}</div>
        </div>"""
        for name, age, dob, color, bg, icon in rows
    )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>{FONTS_LINK}
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    width:{w}px; height:{h}px; font-family:'Inter',sans-serif;
    overflow:hidden; position:relative;
    background: radial-gradient(circle at 12% 10%, #FEF08A 0%, #FEFCE8 36%, #E0F2FE 100%);
  }}
  .content {{
    position:relative; z-index:10; width:100%; height:100%;
    padding:{top_pad}px 42px {36 if is_status else 26}px;
    display:flex; flex-direction:column; justify-content:space-between;
  }}
</style></head>
<body>
  <!-- Playful subtle dots bg -->
  <svg viewBox="0 0 1080 1350" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;">
    <circle cx="980" cy="180" r="140" fill="#FDBA74" opacity="0.28"/>
    <circle cx="80" cy="700" r="120" fill="#7DD3FC" opacity="0.32"/>
    <circle cx="1010" cy="960" r="130" fill="#86EFAC" opacity="0.28"/>
    <circle cx="160" cy="1190" r="95" fill="#FDE047" opacity="0.32"/>
  </svg>

  <div class="content">
    <div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;">
        {logo_pill_html(a, 0.96 if not is_status else 1.02)}
        <div style="
          background:#F97316;color:#FFFFFF;font-weight:900;
          font-size:{18 if not is_status else 20}px;letter-spacing:0.6px;
          padding:11px 22px;border-radius:16px;transform:rotate(4deg);
          border:3.5px solid #FFFFFF;box-shadow:0 10px 24px rgba(234,88,12,0.34);
          text-align:center;line-height:1.05;
        ">
          ADMISSION<br/><span style="font-size:25px;color:#FEF08A;">OPEN</span>
        </div>
      </div>

      <!-- Headline + Save Sticker -->
      <div style="text-align:center;margin-top:{24 if not is_status else 48}px;position:relative;">
        <span style="
          display:inline-block;background:#0D2B6B;color:#FACC15;
          font-weight:800;font-size:15.5px;letter-spacing:1.8px;
          padding:6px 20px;border-radius:999px;text-transform:uppercase;
        ">
          NEP 2020 (Gujarat) • Cut-off: 1st June, 2027
        </span>
        <h1 style="
          margin-top:12px;font-size:{66 if not is_status else 70}px;font-weight:900;color:#0D2B6B;
          line-height:0.96;letter-spacing:-2.4px;
        ">
          WHICH <span style="color:#EA580C;">CLASS</span><br/>IN 2027–28?
        </h1>
        <div style="
          display:inline-block;margin-top:10px;
          background:#FACC15;color:#0D2B6B;font-weight:900;font-size:15px;
          padding:6px 18px;border-radius:999px;transform:rotate(-2deg);
          border:2.5px solid #FFFFFF;box-shadow:0 6px 16px rgba(13,43,107,0.16);
        ">
          🔖 SAVE &amp; SHARE WITH PARENTS IN KASINDRA!
        </div>
      </div>

      <!-- 5 Bold Color-Coded Age Checker Cards -->
      <div style="display:flex;flex-direction:column;gap:{18 if not is_status else 20}px;margin-top:{26 if not is_status else 38}px;">
        {row_html}
      </div>
    </div>

    <!-- Cute Boy & Girl Mascots + Quick CTA Strip above contact -->
    <div style="margin-top:auto;">
      <div style="display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:-8px;padding:0 10px;">
        <img src="{a['boy']}" style="height:{185 if not is_status else 175}px;width:auto;filter:drop-shadow(0 10px 16px rgba(13,43,107,0.2));"/>
        <div style="
          flex:1;margin:0 12px 24px;text-align:center;
          background:#FFFFFF;border:2.5px dashed #F97316;border-radius:18px;
          padding:12px 14px;font-size:{15.5 if not is_status else 16}px;font-weight:800;color:#0D2B6B;
          box-shadow:0 6px 16px rgba(13,43,107,0.08);
        ">
          Confused about your child's age?<br/>
          <span style="color:#EA580C;">WhatsApp their DOB — we'll check it in 2 min!</span>
        </div>
        <img src="{a['girl']}" style="height:{180 if not is_status else 170}px;width:auto;filter:drop-shadow(0 10px 16px rgba(13,43,107,0.2));"/>
      </div>
      {contact_strip_html(a['qr'] if not is_status else a['qr_lg'], theme="navy", wide=is_status)}
    </div>
  </div>
</body></html>"""


# ============================================================
# POST 4: OFFICIAL UNIFORM & SKY BLUE BAG SHOWCASE
# ============================================================
def html_uniform_bag(a: dict, w: int, h: int, is_status: bool = False) -> str:
    top_pad = 54 if is_status else 30
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>{FONTS_LINK}
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{
    width:{w}px; height:{h}px; font-family:'Inter',sans-serif;
    overflow:hidden; position:relative;
    background: linear-gradient(155deg, #0D2B6B 0%, #1D4ED8 42%, #0EA5E9 100%);
  }}
  .content {{
    position:relative; z-index:10; width:100%; height:100%;
    padding:{top_pad}px 40px {34 if is_status else 24}px;
    display:flex; flex-direction:column; justify-content:space-between;
  }}
</style></head>
<body>
  <!-- Vibrant Diagonal Accent Shapes -->
  <svg viewBox="0 0 1080 1350" style="position:absolute;inset:0;width:100%;height:100%;pointer-events:none;">
    <circle cx="960" cy="140" r="240" fill="#FACC15" opacity="0.22"/>
    <circle cx="110" cy="1080" r="260" fill="#F97316" opacity="0.28"/>
    <path d="M 0 1120 Q 540 1030 1080 1135 L 1080 1350 L 0 1350 Z" fill="#FFFFFF" opacity="0.1"/>
  </svg>

  <div class="content">
    <!-- Top Header -->
    <div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:14px;">
        {logo_pill_html(a, 0.96 if not is_status else 1.02)}
        <div style="
          background:#F97316;color:#FFFFFF;font-weight:900;
          font-size:{18 if not is_status else 20}px;letter-spacing:0.6px;
          padding:11px 22px;border-radius:16px;transform:rotate(4deg);
          border:3.5px solid #FFFFFF;box-shadow:0 10px 24px rgba(0,0,0,0.28);
          text-align:center;line-height:1.05;
        ">
          ADMISSION<br/><span style="font-size:25px;color:#FEF08A;">OPEN</span>
        </div>
      </div>

      <!-- Bold Punchy Title -->
      <div style="text-align:center;margin-top:{22 if not is_status else 28}px;">
        <div style="
          display:inline-block;background:#FACC15;color:#0D2B6B;
          font-weight:900;font-size:{15 if not is_status else 14}px;letter-spacing:1.8px;
          padding:6px 20px;border-radius:999px;text-transform:uppercase;
        ">
          Official Uniform &amp; School Bag
        </div>
        <h1 style="
          margin-top:10px;font-size:{66 if not is_status else 60}px;font-weight:900;color:#FFFFFF;
          line-height:0.95;letter-spacing:-2.4px;
          text-shadow:0 6px 22px rgba(13,43,107,0.35);
        ">
          MEET THE <span style="color:#FACC15;">LITTLE</span><br/><span style="color:#FDBA74;">EXPLORER</span> LOOK!
        </h1>
      </div>

      <!-- HERO SHOWCASE: REAL Uniform Photo + REAL Selected Sky Blue Bag -->
      <div style="
        margin-top:{26 if not is_status else 28}px;
        display:grid;
        grid-template-columns:{'1fr' if is_status else '1.38fr 1fr'};
        gap:{20 if not is_status else 22}px;align-items:stretch;
      ">
        <!-- Real Uniform Card -->
        <div style="
          background:#F6F5F1;border-radius:26px;padding:{18 if not is_status else 14}px 14px 12px;
          border:4px solid #FFFFFF;box-shadow:0 18px 42px rgba(0,0,0,0.26);
          position:relative;display:flex;flex-direction:column;justify-content:center;
        ">
          <div style="
            position:absolute;top:-15px;left:18px;
            background:#0D2B6B;color:#FFFFFF;font-weight:900;font-size:12.5px;
            padding:6px 15px;border-radius:999px;letter-spacing:0.6px;border:2px solid #FFFFFF;
          ">👕 VARSITY POLO &amp; JOGGER</div>
          <img src="{a['badge']}" style="
            position:absolute;top:-22px;right:-10px;width:{76 if not is_status else 70}px;height:auto;
            transform:rotate(10deg);filter:drop-shadow(0 8px 14px rgba(0,0,0,0.25));
          "/>
          <img src="{a['uniform']}" style="width:100%;max-height:{430 if not is_status else 325}px;object-fit:contain;border-radius:16px;display:block;margin-top:6px;"/>
          <div style="text-align:center;font-size:{14 if not is_status else 13}px;font-weight:800;color:#0D2B6B;margin-top:8px;">
            Breathable Orange Cotton Polo • Navy Ribbed Jogger
          </div>
        </div>

        <!-- Real Sky Blue School Bag Card -->
        <div style="
          background:#EEF2F6;
          border-radius:26px;padding:{18 if not is_status else 14}px 14px 12px;
          border:4px solid #FFFFFF;box-shadow:0 18px 42px rgba(0,0,0,0.26);
          position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;
        ">
          <div style="
            position:absolute;top:-15px;left:50%;transform:translateX(-50%);white-space:nowrap;
            background:#EA580C;color:#FFFFFF;font-weight:900;font-size:12.5px;
            padding:6px 15px;border-radius:999px;letter-spacing:0.6px;border:2px solid #FFFFFF;
          ">🎒 SKY BLUE SCHOOL BAG</div>
          <img src="{a['bag']}" style="width:{'48%' if is_status else '94%'};max-height:{430 if not is_status else 285}px;object-fit:contain;display:block;margin-top:6px;mix-blend-mode:multiply;"/>
          <div style="text-align:center;font-size:{14 if not is_status else 13}px;font-weight:800;color:#0D2B6B;margin-top:8px;">
            Kid-Sized • Comfy • Signature H&amp;G Design
          </div>
        </div>
      </div>

      <!-- 3 Crisp Value Chips + Highlights Card -->
      <div style="display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:{24 if not is_status else 18}px;">
        <span style="background:#FFFFFF;color:#0D2B6B;font-weight:800;font-size:{15 if not is_status else 13.5}px;padding:9px 18px;border-radius:999px;box-shadow:0 6px 16px rgba(0,0,0,0.16);">
          ✅ Included in Annual Fee
        </span>
        <span style="background:#FACC15;color:#0D2B6B;font-weight:900;font-size:{15 if not is_status else 13.5}px;padding:9px 18px;border-radius:999px;box-shadow:0 6px 16px rgba(0,0,0,0.16);">
          🎁 Admission Kit FREE This Year!
        </span>
        <span style="background:#16A34A;color:#FFFFFF;font-weight:800;font-size:{15 if not is_status else 13.5}px;padding:9px 18px;border-radius:999px;box-shadow:0 6px 16px rgba(0,0,0,0.16);">
          Playgroup to Sr. KG
        </span>
      </div>

      {"" if is_status else f'''
      <div style="
        margin-top:24px;background:rgba(255,255,255,0.14);backdrop-filter:blur(10px);
        border:2px solid rgba(255,255,255,0.28);border-radius:22px;padding:18px 24px;
        display:grid;grid-template-columns:repeat(3,1fr);gap:14px;text-align:center;color:#FFFFFF;
      ">
        <div>
          <div style="font-size:24px;font-weight:900;color:#FACC15;">100% Cotton</div>
          <div style="font-size:13px;font-weight:600;color:#E0F2FE;margin-top:2px;">Breathable All-Day Play</div>
        </div>
        <div style="border-left:1px solid rgba(255,255,255,0.25);border-right:1px solid rgba(255,255,255,0.25);">
          <div style="font-size:24px;font-weight:900;color:#FACC15;">No Belts/Zips</div>
          <div style="font-size:13px;font-weight:600;color:#E0F2FE;margin-top:2px;">Soft Elastic Navy Jogger</div>
        </div>
        <div>
          <div style="font-size:24px;font-weight:900;color:#FACC15;">₹2,000 OFF</div>
          <div style="font-size:13px;font-weight:600;color:#E0F2FE;margin-top:2px;">Early-Bird Till 28 Feb 2027</div>
        </div>
      </div>
      '''}
    </div>

    <!-- Bottom Compact Contact Strip + QR -->
    <div style="margin-top:auto;">
      {contact_strip_html(a['qr'] if not is_status else a['qr_lg'], theme="white", wide=is_status)}
    </div>
  </div>
</body></html>"""


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def render_html_to_png(html_path: Path, out_png: Path, w: int, h: int, port: int):
    opts = Options()
    opts.add_argument("--headless=new")
    opts.add_argument("--disable-gpu")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--hide-scrollbars")
    opts.add_argument("--force-device-scale-factor=2")
    opts.add_argument(f"--window-size={w},{h + 120}")
    driver = webdriver.Chrome(options=opts)
    try:
        driver.execute_cdp_cmd(
            "Emulation.setDeviceMetricsOverride",
            {"width": w, "height": h, "deviceScaleFactor": 2, "mobile": False},
        )
        url = f"http://127.0.0.1:{port}/{html_path.relative_to(BASE_DIR).as_posix()}"
        driver.get(url)
        driver.execute_script("return document.fonts.ready;")
        png_bytes = driver.get_screenshot_as_png()
        out_png.write_bytes(png_bytes)
        im = Image.open(out_png)
        print(f"Saved {out_png.name} -> {im.size[0]}x{im.size[1]} px ({out_png.stat().st_size // 1024} KB)")
    finally:
        driver.quit()


def main():
    assets = load_common_assets()
    tmp_dir = BASE_DIR / "_tmp_render"
    tmp_dir.mkdir(exist_ok=True)

    jobs = [
        ("Uttarayan_2027", "Uttarayan_2027_IG_2160x2700.png", html_uttarayan(assets, 1080, 1350, False), 1080, 1350),
        ("Uttarayan_2027", "Uttarayan_2027_Status_1600x2844.png", html_uttarayan(assets, 800, 1422, True), 800, 1422),
        ("Republic_Day_2027", "Republic_Day_2027_IG_2160x2700.png", html_republic_day(assets, 1080, 1350, False), 1080, 1350),
        ("Republic_Day_2027", "Republic_Day_2027_Status_1600x2844.png", html_republic_day(assets, 800, 1422, True), 800, 1422),
        ("NEP_2020_Age_Checker", "NEP_2020_Age_Checker_IG_2160x2700.png", html_nep_age_checker(assets, 1080, 1350, False), 1080, 1350),
        ("NEP_2020_Age_Checker", "NEP_2020_Age_Checker_Status_1600x2844.png", html_nep_age_checker(assets, 800, 1422, True), 800, 1422),
        ("Uniform_And_Bag_Showcase", "Uniform_And_Bag_IG_2160x2700.png", html_uniform_bag(assets, 1080, 1350, False), 1080, 1350),
        ("Uniform_And_Bag_Showcase", "Uniform_And_Bag_Status_1600x2844.png", html_uniform_bag(assets, 800, 1422, True), 800, 1422),
    ]

    handler = partial(QuietHandler, directory=str(BASE_DIR))
    server = HTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        for folder, fname, html_str, w, h in jobs:
            out_dir = BASE_DIR / folder
            out_dir.mkdir(exist_ok=True)
            html_file = tmp_dir / f"{folder}_{fname}.html"
            html_file.write_text(html_str, encoding="utf-8")
            render_html_to_png(html_file, out_dir / fname, w, h, port)
    finally:
        server.shutdown()
        # Clean up temporary html files
        for f in tmp_dir.glob("*.html"):
            f.unlink()
        try:
            tmp_dir.rmdir()
        except OSError:
            pass


if __name__ == "__main__":
    main()
