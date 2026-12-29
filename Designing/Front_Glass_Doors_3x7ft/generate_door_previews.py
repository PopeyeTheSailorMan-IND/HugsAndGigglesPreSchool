"""Generate low-resolution preview mockups for all 4 Hugs and Giggles
Main Front Glass Door Vinyl Concepts (2 panels × 3 ft × 7 ft = 6 × 7 ft pair).

Outputs in Designing/Front_Glass_Doors_3x7ft/:
  - previews/Concept_1_Sunlit_Welcome_PREVIEW.jpg
  - previews/Concept_2_I_AM_Affirmations_PREVIEW.jpg
  - previews/Concept_3_Minimal_Frosted_Mantra_PREVIEW.jpg
  - previews/Concept_4_Kindness_Garden_PREVIEW.jpg
  - previews/ALL_4_CONCEPTS_COMPARISON.jpg
  - OPEN_PREVIEWS.html
"""

import base64
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent
ART_DIR = BASE_DIR / "artwork"
PREVIEW_DIR = BASE_DIR / "previews"
WORKSPACE = BASE_DIR.parent.parent

LOGO_PATH = WORKSPACE / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PATH = WORKSPACE / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"
INTER_FONT = Path(r"C:\Users\Dell\AppData\Local\Microsoft\Windows\Fonts\Inter-VariableFont_opsz,wght.ttf")

BG_2 = ART_DIR / "bg_concept2_rainbow.jpg"
BG_3 = ART_DIR / "bg_concept3_minimal.jpg"
BG_4 = ART_DIR / "bg_concept4_garden.jpg"

CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
]


def find_browser() -> str:
    for p in CHROME_PATHS:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Chrome/Edge executable not found.")


def b64_uri(path: Path) -> str:
    ext = path.suffix.lower().lstrip(".")
    mime = {
        "png": "image/png",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "ttf": "font/ttf",
    }.get(ext, "application/octet-stream")
    data = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def concept1_svg_bg() -> str:
    """Bespoke pastel watercolor sunrise mural (vector SVG — infinitely sharp!)."""
    return """
<svg viewBox="0 0 1200 1400" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid slice"
     style="position:absolute;inset:0;width:100%;height:100%;display:block;">
  <defs>
    <linearGradient id="c1Sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#DDF0FA"/>
      <stop offset="34%" stop-color="#F2F8FC"/>
      <stop offset="68%" stop-color="#FFF9EC"/>
      <stop offset="100%" stop-color="#FDEEE0"/>
    </linearGradient>
    <radialGradient id="c1SunGlow" cx="50%" cy="84%" r="58%">
      <stop offset="0%" stop-color="#FFD98E" stop-opacity="0.72"/>
      <stop offset="28%" stop-color="#FFEAC2" stop-opacity="0.52"/>
      <stop offset="62%" stop-color="#FFF4DE" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFFDF8" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="c1SunOrb" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFF6D6"/>
      <stop offset="62%" stop-color="#FFD984"/>
      <stop offset="100%" stop-color="#F9BA7A" stop-opacity="0.92"/>
    </radialGradient>
    <linearGradient id="c1Ray" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0%" stop-color="#FFDFA0" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#FFFDF6" stop-opacity="0"/>
    </linearGradient>
    <filter id="c1SoftBlur" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="14"/>
    </filter>
    <filter id="c1Grain">
      <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch"/>
      <feColorMatrix type="saturate" values="0"/>
      <feComponentTransfer>
        <feFuncA type="linear" slope="0.032"/>
      </feComponentTransfer>
    </filter>
    <linearGradient id="c1HillBack" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#DCE8CF"/>
      <stop offset="100%" stop-color="#C9DEC0"/>
    </linearGradient>
    <linearGradient id="c1HillMid" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#E7EDD4"/>
      <stop offset="100%" stop-color="#D1E1BF"/>
    </linearGradient>
    <linearGradient id="c1HillFront" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#CBE0BE"/>
      <stop offset="100%" stop-color="#B9D3AB"/>
    </linearGradient>
  </defs>

  <!-- Base pastel sky -->
  <rect width="1200" height="1400" fill="url(#c1Sky)"/>

  <!-- Delicate sunrise rays fanning upward from center horizon -->
  <g transform="translate(600, 1215)">
    <polygon points="0,0 -110,-1280 30,-1280" fill="url(#c1Ray)"/>
    <polygon points="0,0 130,-1280 290,-1280" fill="url(#c1Ray)"/>
    <polygon points="0,0 -410,-1280 -230,-1280" fill="url(#c1Ray)"/>
    <polygon points="0,0 410,-1280 610,-1280" fill="url(#c1Ray)"/>
    <polygon points="0,0 -740,-1200 -540,-1280" fill="url(#c1Ray)"/>
    <polygon points="0,0 640,-1200 790,-1050" fill="url(#c1Ray)"/>
  </g>

  <!-- Warm ambient horizon glow -->
  <rect width="1200" height="1400" fill="url(#c1SunGlow)"/>

  <!-- Pastel watercolor corner blush washes -->
  <ellipse cx="90" cy="180" rx="220" ry="150" fill="#FBE6E8" opacity="0.38" filter="url(#c1SoftBlur)"/>
  <ellipse cx="1110" cy="210" rx="220" ry="150" fill="#FDEBD3" opacity="0.42" filter="url(#c1SoftBlur)"/>

  <!-- Fluffy layered pastel clouds (top outer corners only) -->
  <g opacity="0.90">
    <path d="M-20,165 C25,112 95,110 138,142 C166,110 232,115 248,154 C284,152 315,176 310,204 L-20,204 Z" fill="#FFFFFF"/>
    <path d="M-20,196 C40,190 220,190 310,200 L310,208 L-20,208 Z" fill="#EEF6FB"/>
  </g>
  <g opacity="0.88">
    <path d="M895,212 C905,175 942,155 978,166 C1002,124 1072,118 1106,154 C1148,132 1200,145 1220,180 L1220,224 L890,224 Z" fill="#FFFFFF"/>
    <path d="M895,214 C960,208 1140,208 1220,218 L1220,226 L890,226 Z" fill="#FDF3E6"/>
  </g>
  <g opacity="0.72">
    <path d="M445,102 C466,78 504,78 522,98 C544,74 585,78 598,104 L438,108 Z" fill="#FFFFFF"/>
  </g>

  <!-- Origami paper airplanes + dashed curves -->
  <g stroke="#B8CADE" stroke-width="2.2" stroke-dasharray="7 9" fill="none" stroke-linecap="round" opacity="0.85">
    <path d="M62,322 C135,280 205,295 256,258"/>
    <path d="M1135,342 C1065,308 1002,315 954,274"/>
  </g>
  <!-- Left plane -->
  <g transform="translate(260,248) rotate(-18) scale(1.08)">
    <polygon points="0,12 52,0 14,24" fill="#FFFDF8" stroke="#C8D7E4" stroke-width="1.4" stroke-linejoin="round"/>
    <polygon points="14,24 52,0 24,33" fill="#E8F1F8" stroke="#C8D7E4" stroke-width="1.2" stroke-linejoin="round"/>
    <polygon points="14,24 24,33 17,19" fill="#DCE6F0"/>
  </g>
  <!-- Right plane -->
  <g transform="translate(946,262) scale(-1.02,1.02) rotate(-14)">
    <polygon points="0,12 52,0 14,24" fill="#FFFDF8" stroke="#E5D5C5" stroke-width="1.4" stroke-linejoin="round"/>
    <polygon points="14,24 52,0 24,33" fill="#FCEFE3" stroke="#E5D5C5" stroke-width="1.2" stroke-linejoin="round"/>
  </g>

  <!-- Tiny golden morning sparkles -->
  <g fill="#F0C86E" opacity="0.72">
    <path d="M148,140 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 l9,-3 z"/>
    <path d="M1048,146 l2.5,7.5 l7.5,2.5 l-7.5,2.5 l-2.5,7.5 l-2.5,-7.5 l-7.5,-2.5 l7.5,-2.5 z"/>
    <path d="M380,210 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 l6,-2 z"/>
    <path d="M812,188 l2.2,6.6 l6.6,2.2 l-6.6,2.2 l-2.2,6.6 l-2.2,-6.6 l-6.6,-2.2 l6.6,-2.2 z"/>
    <circle cx="92" cy="480" r="3.5"/>
    <circle cx="1116" cy="510" r="3.5"/>
    <circle cx="66" cy="790" r="2.8"/>
    <circle cx="1132" cy="820" r="2.8"/>
  </g>

  <!-- Subtle pastel butterflies near far edges (clear of quotes) -->
  <g transform="translate(64,742) rotate(-18) scale(0.86)" opacity="0.80">
    <ellipse cx="-12" cy="-6" rx="14" ry="10" fill="#F8C8BE"/>
    <ellipse cx="12" cy="-6" rx="14" ry="10" fill="#F8C8BE"/>
    <ellipse cx="-9" cy="9" rx="9" ry="7" fill="#FDE0B5"/>
    <ellipse cx="9" cy="9" rx="9" ry="7" fill="#FDE0B5"/>
    <rect x="-2" y="-10" width="4" height="22" rx="2" fill="#8C746A"/>
  </g>
  <g transform="translate(1134,705) rotate(16) scale(0.82)" opacity="0.80">
    <ellipse cx="-12" cy="-6" rx="14" ry="10" fill="#BFE0F0"/>
    <ellipse cx="12" cy="-6" rx="14" ry="10" fill="#BFE0F0"/>
    <ellipse cx="-9" cy="9" rx="9" ry="7" fill="#D9CBEF"/>
    <ellipse cx="9" cy="9" rx="9" ry="7" fill="#D9CBEF"/>
    <rect x="-2" y="-10" width="4" height="22" rx="2" fill="#6F7D8A"/>
  </g>

  <!-- Delicate botanical leaf sprigs framing outer lower corners -->
  <g opacity="0.62" fill="#9FC0A1" stroke="#85A989" stroke-width="1.4" stroke-linecap="round">
    <path d="M-10,1140 Q42,1025 22,900" fill="none"/>
    <ellipse cx="28" cy="960" rx="12" ry="6" transform="rotate(-35 28 960)"/>
    <ellipse cx="42" cy="1005" rx="14" ry="6.5" transform="rotate(28 42 1005)"/>
    <ellipse cx="18" cy="1048" rx="13" ry="6" transform="rotate(-30 18 1048)"/>
    <ellipse cx="46" cy="1090" rx="15" ry="7" transform="rotate(24 46 1090)"/>
    <path d="M1210,1150 Q1158,1035 1178,910" fill="none"/>
    <ellipse cx="1172" cy="970" rx="12" ry="6" transform="rotate(35 1172 970)"/>
    <ellipse cx="1158" cy="1015" rx="14" ry="6.5" transform="rotate(-28 1158 1015)"/>
    <ellipse cx="1182" cy="1058" rx="13" ry="6" transform="rotate(30 1182 1058)"/>
    <ellipse cx="1154" cy="1100" rx="15" ry="7" transform="rotate(-24 1154 1100)"/>
  </g>

  <!-- Rising Pastel Sun straddling the center seam -->
  <circle cx="600" cy="1238" r="158" fill="#FFE8B6" opacity="0.45"/>
  <circle cx="600" cy="1238" r="120" fill="url(#c1SunOrb)"/>

  <!-- Continuous Rolling Pastel Meadow Hills -->
  <path d="M0,1222 Q240,1160 510,1232 T1010,1212 Q1125,1190 1200,1208 L1200,1400 L0,1400 Z" fill="url(#c1HillBack)"/>
  <path d="M0,1268 Q190,1216 420,1265 T920,1255 Q1080,1235 1200,1258 L1200,1400 L0,1400 Z" fill="url(#c1HillMid)"/>
  <path d="M0,1308 Q300,1262 600,1305 T1200,1292 L1200,1400 L0,1400 Z" fill="url(#c1HillFront)"/>

  <!-- Delicate white & butter daisies scattered along the meadow -->
  <g>
    <g transform="translate(88,1282)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F6C860"/></g>
    <g transform="translate(154,1322) scale(0.85)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F7C278"/></g>
    <g transform="translate(278,1312) scale(0.75)"><circle cx="0" cy="-6" r="4.5" fill="#FDE5E5"/><circle cx="6" cy="-1" r="4.5" fill="#FDE5E5"/><circle cx="4" cy="6" r="4.5" fill="#FDE5E5"/><circle cx="-4" cy="6" r="4.5" fill="#FDE5E5"/><circle cx="-6" cy="-1" r="4.5" fill="#FDE5E5"/><circle r="4" fill="#F6C860"/></g>
    <g transform="translate(442,1338) scale(0.78)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F6C860"/></g>
    <g transform="translate(756,1330) scale(0.8)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F7C278"/></g>
    <g transform="translate(928,1316) scale(0.82)"><circle cx="0" cy="-6" r="4.5" fill="#FDE5E5"/><circle cx="6" cy="-1" r="4.5" fill="#FDE5E5"/><circle cx="4" cy="6" r="4.5" fill="#FDE5E5"/><circle cx="-4" cy="6" r="4.5" fill="#FDE5E5"/><circle cx="-6" cy="-1" r="4.5" fill="#FDE5E5"/><circle r="4" fill="#F6C860"/></g>
    <g transform="translate(1058,1300) scale(0.95)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F6C860"/></g>
    <g transform="translate(1134,1332) scale(0.8)"><circle cx="0" cy="-6" r="4.5" fill="#FFF"/><circle cx="6" cy="-1" r="4.5" fill="#FFF"/><circle cx="4" cy="6" r="4.5" fill="#FFF"/><circle cx="-4" cy="6" r="4.5" fill="#FFF"/><circle cx="-6" cy="-1" r="4.5" fill="#FFF"/><circle r="4" fill="#F6C860"/></g>
  </g>

  <!-- Subtle organic watercolor paper grain overlay -->
  <rect width="1200" height="1400" filter="url(#c1Grain)"/>
</svg>
"""


def build_mockup_html(
    *,
    font_uri: str,
    logo_uri: str,
    boy_uri: str,
    girl_uri: str,
    title: str,
    subtitle: str,
    badge_text: str,
    bg_html: str,
    left_html: str,
    right_html: str,
    accent_color: str = "#E07A47",
    push_style: str = "background:rgba(255,255,255,0.72);color:#3B5478;border:1.5px solid rgba(13,43,107,0.16);",
    panel_gap: int = 14,
) -> str:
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
    width: 1360px;
    height: 1580px;
    overflow: hidden;
    font-family: 'Inter', sans-serif;
    background: #F4F2EE;
    color: #0D2B6B;
  }}
  .sheet {{
    width: 1360px;
    height: 1580px;
    padding: 26px 66px 22px;
    display: flex;
    flex-direction: column;
    align-items: center;
    background:
      radial-gradient(circle at 12% 8%, rgba(255,245,232,0.9), transparent 40%),
      radial-gradient(circle at 88% 92%, rgba(226,240,248,0.85), transparent 40%),
      #F2F0EC;
  }}
  .top-header {{
    width: 1228px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }}
  .hdr-left {{
    display: flex;
    flex-direction: column;
    gap: 3px;
  }}
  .hdr-title {{
    font-size: 27px;
    font-weight: 800;
    color: #0D2B6B;
    letter-spacing: -0.02em;
  }}
  .hdr-sub {{
    font-size: 14.5px;
    font-weight: 500;
    color: #5C6B82;
  }}
  .hdr-pill {{
    font-size: 12.5px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 8px 16px;
    border-radius: 999px;
    background: #FFFFFF;
    color: {accent_color};
    border: 1.5px solid rgba(13,43,107,0.10);
    box-shadow: 0 3px 10px rgba(13,43,107,0.06);
  }}

  /* Realistic Double Glass Door Frame */
  .door-frame {{
    position: relative;
    width: 1228px;
    height: 1424px;
    padding: 12px;
    border-radius: 10px;
    background: linear-gradient(145deg, #D9DDE2, #C5CBD3 55%, #B8BFC8);
    box-shadow: 0 24px 55px rgba(24, 39, 68, 0.20), 0 4px 12px rgba(24, 39, 68, 0.10);
  }}
  .door-viewport {{
    position: relative;
    width: 1204px;
    height: 1400px;
    overflow: hidden;
    border-radius: 4px;
    background: #FFFDF8;
  }}
  .bg-layer {{
    position: absolute;
    inset: 0;
    width: 1204px;
    height: 1400px;
  }}
  .bg-layer img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
    display: block;
  }}
  /* Subtle vertical center aluminium seam simulating the 2 doors */
  .center-seam {{
    position: absolute;
    top: 0;
    bottom: 0;
    left: 50%;
    width: {panel_gap}px;
    transform: translateX(-50%);
    background: linear-gradient(90deg, rgba(162,172,184,0.88), rgba(232,236,240,0.95) 45%, rgba(145,156,169,0.92));
    box-shadow: 0 0 8px rgba(0,0,0,0.16);
    z-index: 30;
  }}
  /* Subtle glass sheen across doors */
  .glass-sheen {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    background: linear-gradient(115deg, rgba(255,255,255,0.22) 0%, rgba(255,255,255,0) 28%, rgba(255,255,255,0) 64%, rgba(255,255,255,0.14) 80%, rgba(255,255,255,0) 95%);
    z-index: 25;
  }}
  /* Subtle brushed steel pull-handle indicators (preview alignment guide) */
  .handle-left, .handle-right {{
    position: absolute;
    top: 670px;
    width: 13px;
    height: 168px;
    border-radius: 7px;
    background: linear-gradient(90deg, rgba(208,214,222,0.52), rgba(255,255,255,0.78) 45%, rgba(155,164,176,0.52));
    border: 1px dashed rgba(90,104,126,0.40);
    box-shadow: 2px 4px 10px rgba(0,0,0,0.12);
    z-index: 35;
  }}
  .handle-left {{ left: {595 - 50}px; }}
  .handle-right {{ right: {595 - 50}px; }}

  /* Door Content Columns */
  .panels {{
    position: relative;
    z-index: 15;
    display: flex;
    width: 1204px;
    height: 1400px;
  }}
  .door-panel {{
    position: relative;
    width: 595px;
    height: 1400px;
    padding: 58px 46px 52px;
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
  }}
  .door-spacer {{
    width: {panel_gap}px;
    height: 1400px;
    flex-shrink: 0;
  }}
  .logo-img {{
    height: auto;
    display: block;
    filter: drop-shadow(0 6px 14px rgba(13,43,107,0.08));
  }}
  .mascot-img {{
    display: block;
    filter: drop-shadow(0 12px 22px rgba(45,62,88,0.14));
  }}
  .push-badge {{
    position: absolute;
    top: 730px;
    font-size: 13px;
    font-weight: 800;
    letter-spacing: 0.22em;
    padding: 8px 18px;
    border-radius: 999px;
    {push_style}
    backdrop-filter: blur(4px);
    z-index: 20;
  }}
  .push-left {{ right: 78px; }}
  .push-right {{ left: 78px; }}

  .footer-bar {{
    width: 1228px;
    margin-top: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13px;
    font-weight: 600;
    color: #6B788D;
    letter-spacing: 0.04em;
  }}
  .footer-center {{
    font-weight: 500;
    color: #8490A3;
    letter-spacing: 0;
    font-size: 12.5px;
  }}
  .eyebrow {{
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.20em;
    text-transform: uppercase;
  }}
  .motto {{
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.06em;
    color: #0D2B6B;
  }}
  .motto-dot {{
    color: #E6823F;
    margin: 0 7px;
  }}
</style>
</head>
<body>
  <div class="sheet">
    <div class="top-header">
      <div class="hdr-left">
        <div class="hdr-title">{title}</div>
        <div class="hdr-sub">{subtitle}</div>
      </div>
      <div class="hdr-pill">{badge_text}</div>
    </div>

    <div class="door-frame">
      <div class="door-viewport">
        <div class="bg-layer">{bg_html}</div>
        <div class="panels">
          <div class="door-panel">{left_html}</div>
          <div class="door-spacer"></div>
          <div class="door-panel">{right_html}</div>
        </div>
        <div class="glass-sheen"></div>
        <div class="center-seam"></div>
        <div class="handle-left"></div>
        <div class="handle-right"></div>
      </div>
    </div>

    <div class="footer-bar">
      <span>← LEFT DOOR (3 × 7 ft)</span>
      <span class="footer-center">PREVIEW ONLY &nbsp;•&nbsp; Dotted bars show approximate door handles (not printed) &nbsp;•&nbsp; 6 × 7 ft Combined</span>
      <span>RIGHT DOOR (3 × 7 ft) →</span>
    </div>
  </div>
</body>
</html>"""


def render_html_to_jpg(browser: str, html_text: str, out_jpg: Path, width: int = 1360, height: int = 1580):
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        html_file = tmp_path / "page.html"
        png_file = tmp_path / "shot.png"
        html_file.write_text(html_text, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=5000",
            f"--screenshot={png_file}",
            html_file.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        img = Image.open(png_file).convert("RGB")
        # Crop strictly if extra height leaked, keep exact low-res preview crisp & compact
        if img.size != (width, height):
            img = img.crop((0, 0, min(width, img.width), min(height, img.height)))
        img.save(out_jpg, "JPEG", quality=88, optimize=True)
        print(f"Saved {out_jpg.name} ({img.width}x{img.height}, {out_jpg.stat().st_size // 1024} KB)")


def build_comparison_board(jpg_paths: list[tuple[str, Path]], out_path: Path):
    """Create a 2x2 WhatsApp-friendly comparison sheet."""
    W, H = 1800, 2120
    canvas = Image.new("RGB", (W, H), (244, 242, 238))
    draw = ImageDraw.Draw(canvas)
    try:
        title_font = ImageFont.truetype(str(INTER_FONT), 44)
        sub_font = ImageFont.truetype(str(INTER_FONT), 22)
    except Exception:
        title_font = ImageFont.load_default()
        sub_font = ImageFont.load_default()

    draw.text((64, 34), "Hugs and Giggles — Front Glass Door Vinyl Previews", fill=(13, 43, 107), font=title_font)
    draw.text((64, 92), "4 Pastel Morning-Thought Concepts  •  2 Doors × (3 × 7 ft)  •  English Only  •  Minimal Style  •  Low-Res Preview", fill=(92, 107, 130), font=sub_font)

    cell_w, cell_h = 824, 956
    positions = [(64, 152), (912, 152), (64, 1134), (912, 1134)]
    for (label, p), (x, y) in zip(jpg_paths, positions):
        im = Image.open(p).convert("RGB")
        im.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = y + (cell_h - im.height) // 2
        # Soft card backing
        draw.rounded_rectangle([x - 8, y - 8, x + cell_w + 8, y + cell_h + 8], radius=16, fill=(255, 255, 255), outline=(222, 224, 228), width=2)
        canvas.paste(im, (ox, oy))

    canvas.save(out_path, "JPEG", quality=86, optimize=True)
    print(f"Saved {out_path.name} ({canvas.width}x{canvas.height}, {out_path.stat().st_size // 1024} KB)")


def write_gallery_html():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Hugs and Giggles — Front Glass Door Previews (2 × 3×7 ft)</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
    background: #F4F2EE;
    color: #0D2B6B;
    padding: 28px;
  }
  header {
    max-width: 1280px;
    margin: 0 auto 24px;
    background: #FFFFFF;
    border-radius: 18px;
    padding: 22px 28px;
    box-shadow: 0 6px 24px rgba(13,43,107,0.06);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
  }
  h1 { font-size: 24px; font-weight: 800; }
  p.sub { color: #5C6B82; font-size: 14px; margin-top: 4px; }
  .pill {
    background: #FEF3E2;
    color: #C25E1F;
    font-size: 12px;
    font-weight: 700;
    padding: 8px 14px;
    border-radius: 999px;
    letter-spacing: 0.05em;
  }
  .compare {
    max-width: 1280px;
    margin: 0 auto 28px;
    background: #fff;
    padding: 16px;
    border-radius: 18px;
    box-shadow: 0 6px 24px rgba(13,43,107,0.06);
  }
  .compare img { width: 100%; border-radius: 12px; display: block; cursor: zoom-in; }
  .grid {
    max-width: 1280px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(460px, 1fr));
    gap: 24px;
  }
  .card {
    background: #fff;
    border-radius: 18px;
    padding: 18px;
    box-shadow: 0 6px 24px rgba(13,43,107,0.06);
  }
  .card h2 { font-size: 18px; margin-bottom: 4px; }
  .card p { font-size: 13px; color: #64748B; margin-bottom: 12px; }
  .card img { width: 100%; border-radius: 10px; display: block; border: 1px solid #ECEAE4; cursor: zoom-in; }
  .note {
    max-width: 1280px;
    margin: 24px auto 0;
    background: #EAF4FB;
    color: #1A3566;
    border-radius: 14px;
    padding: 16px 22px;
    font-size: 13.5px;
    line-height: 1.6;
  }
</style>
</head>
<body>
  <header>
    <div>
      <h1>Hugs and Giggles — Main Front Glass Door Previews</h1>
      <p class="sub">2 × (3 × 7 ft) Vinyl Designs &nbsp;•&nbsp; Pastel Morning &amp; Good Thoughts Theme &nbsp;•&nbsp; English-Only &nbsp;•&nbsp; Low-Res Preview for Founder Review</p>
    </div>
    <span class="pill">CLICK ANY IMAGE TO OPEN FULL SIZE</span>
  </header>

  <div class="compare">
    <a href="previews/ALL_4_CONCEPTS_COMPARISON.jpg" target="_blank">
      <img src="previews/ALL_4_CONCEPTS_COMPARISON.jpg" alt="All 4 Concepts Side by Side">
    </a>
  </div>

  <div class="grid">
    <div class="card">
      <h2>Concept 1 — Sunlit Pastel Welcome</h2>
      <p>"Every Morning Is a Fresh Start" • Golden rising sun across the center seam + paper planes + Boy &amp; Girl mascots</p>
      <a href="previews/Concept_1_Sunlit_Welcome_PREVIEW.jpg" target="_blank">
        <img src="previews/Concept_1_Sunlit_Welcome_PREVIEW.jpg" alt="Concept 1">
      </a>
    </div>
    <div class="card">
      <h2>Concept 2 — "I AM…" Morning Affirmations</h2>
      <p>Pastel watercolor rainbow &amp; tulip meadow • Kids' affirmation wall (photo spot!) + Happy Morning Thought</p>
      <a href="previews/Concept_2_I_AM_Affirmations_PREVIEW.jpg" target="_blank">
        <img src="previews/Concept_2_I_AM_Affirmations_PREVIEW.jpg" alt="Concept 2">
      </a>
    </div>
    <div class="card">
      <h2>Concept 3 — Minimalist Morning Mantra</h2>
      <p>Calm frosted-glass botanical eucalyptus &amp; chamomile look • Airy editorial quotes + gliding birds</p>
      <a href="previews/Concept_3_Minimal_Frosted_Mantra_PREVIEW.jpg" target="_blank">
        <img src="previews/Concept_3_Minimal_Frosted_Mantra_PREVIEW.jpg" alt="Concept 3">
      </a>
    </div>
    <div class="card">
      <h2>Concept 4 — Kindness &amp; Confidence Garden</h2>
      <p>Storybook watercolor trees &amp; cobblestone path meeting in the center • Quotes for Kids &amp; Parents</p>
      <a href="previews/Concept_4_Kindness_Garden_PREVIEW.jpg" target="_blank">
        <img src="previews/Concept_4_Kindness_Garden_PREVIEW.jpg" alt="Concept 4">
      </a>
    </div>
  </div>

  <div class="note">
    <strong>Next Step:</strong> Confirm your favorite concept (1, 2, 3, or 4 — or mix &amp; match quotes/elements) + share door handle/gap measurements if needed. After approval, I will export crisp print-ready high-resolution files split into <strong>Left Door (3 × 7 ft)</strong> &amp; <strong>Right Door (3 × 7 ft)</strong> (with optional bleed and inside <code>PULL</code> version).
  </div>
</body>
</html>"""
    out = BASE_DIR / "OPEN_PREVIEWS.html"
    out.write_text(html, encoding="utf-8")
    print(f"Saved {out.name}")


def main():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    font_uri = b64_uri(INTER_FONT)
    logo_uri = b64_uri(LOGO_PATH)
    boy_uri = b64_uri(BOY_PATH)
    girl_uri = b64_uri(GIRL_PATH)
    bg2_uri = b64_uri(BG_2)
    bg3_uri = b64_uri(BG_3)
    bg4_uri = b64_uri(BG_4)

    # ── CONCEPT 1: Every Morning Is a Fresh Start (Sunlit Pastel Welcome) ──
    c1_left = f"""
      <div style="margin-top:34px;">
        <img class="logo-img" src="{logo_uri}" style="width:392px;" alt="Hugs and Giggles">
      </div>
      <div style="margin-top:78px;padding:9px 22px;border-radius:999px;background:rgba(255,255,255,0.78);border:1.5px solid rgba(224,132,74,0.28);">
        <span class="eyebrow" style="font-size:14px;color:#C96C34;">WELCOME TO</span>
      </div>
      <div style="margin-top:26px;font-size:66px;font-weight:900;line-height:1.03;letter-spacing:-0.03em;color:#0D2B6B;">
        A Bright<br>New Morning
      </div>
      <div style="width:68px;height:5px;border-radius:99px;background:#F3B469;margin:28px auto 26px;"></div>
      <div style="max-width:435px;font-size:29px;font-weight:600;line-height:1.42;color:#27446E;">
        &ldquo;Every morning brings a new smile, a new story, and a new beginning.&rdquo;
      </div>
      <div style="margin-top:auto;margin-bottom:44px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot-img" src="{boy_uri}" style="width:320px;margin-bottom:26px;" alt="Boy Mascot">
        <div style="padding:10px 24px;border-radius:999px;background:rgba(255,255,255,0.82);box-shadow:0 4px 14px rgba(13,43,107,0.06);">
          <span style="font-size:17.5px;font-weight:800;color:#2D5141;letter-spacing:0.04em;">
            Be Kind <span style="color:#E68A4A;margin:0 6px;">•</span> Be Curious <span style="color:#E68A4A;margin:0 6px;">•</span> Be Happy
          </span>
        </div>
      </div>
      <div class="push-badge push-left">PUSH</div>
    """
    c1_right = f"""
      <div style="margin-top:106px;padding:10px 24px;border-radius:999px;background:rgba(255,248,232,0.92);border:1.5px solid rgba(235,168,78,0.38);">
        <span class="eyebrow" style="font-size:14.5px;color:#C46A28;">GOOD MORNING</span>
      </div>
      <div style="margin-top:26px;font-size:66px;font-weight:900;line-height:1.03;letter-spacing:-0.03em;color:#0D2B6B;">
        Little<br><span style="color:#DE793B;">Stars!</span>
      </div>
      <div style="width:68px;height:5px;border-radius:99px;background:#8DC4DC;margin:28px auto 26px;"></div>
      <div style="max-width:445px;font-size:29px;font-weight:600;line-height:1.42;color:#27446E;">
        &ldquo;Little feet step in with wonder; little hearts grow here with love.&rdquo;
      </div>
      <div style="margin-top:auto;margin-bottom:44px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot-img" src="{girl_uri}" style="width:312px;margin-bottom:26px;" alt="Girl Mascot">
        <div style="padding:10px 24px;border-radius:999px;background:rgba(255,255,255,0.85);box-shadow:0 4px 14px rgba(13,43,107,0.06);">
          <span class="motto" style="font-size:18px;">Play<span class="motto-dot">•</span>Learn<span class="motto-dot">•</span>Explore<span class="motto-dot">•</span>Grow</span>
        </div>
      </div>
      <div class="push-badge push-right">PUSH</div>
    """

    # ── CONCEPT 2: "I AM…" Morning Affirmation Doors (Pastel Rainbow) ──
    c2_left = f"""
      <div style="margin-top:208px;">
        <span class="eyebrow" style="font-size:14.5px;color:#8E6FA8;background:rgba(255,255,255,0.80);padding:7px 18px;border-radius:999px;">EVERY MORNING, REMEMBER</span>
      </div>
      <div style="margin-top:22px;display:flex;flex-direction:column;gap:12px;width:416px;">
        <div style="display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 22px;border-radius:18px;background:rgba(254,234,228,0.90);box-shadow:0 4px 14px rgba(180,105,85,0.08);">
          <span style="font-size:22px;font-weight:700;color:#B96A5B;letter-spacing:0.06em;">I AM</span>
          <span style="font-size:37px;font-weight:900;color:#0D2B6B;letter-spacing:-0.02em;">Kind</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 22px;border-radius:18px;background:rgba(225,243,252,0.92);box-shadow:0 4px 14px rgba(60,120,160,0.08);">
          <span style="font-size:22px;font-weight:700;color:#3E82AA;letter-spacing:0.06em;">I AM</span>
          <span style="font-size:37px;font-weight:900;color:#0D2B6B;letter-spacing:-0.02em;">Brave</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 22px;border-radius:18px;background:rgba(255,246,214,0.92);box-shadow:0 4px 14px rgba(175,140,45,0.08);">
          <span style="font-size:22px;font-weight:700;color:#B48829;letter-spacing:0.06em;">I AM</span>
          <span style="font-size:37px;font-weight:900;color:#0D2B6B;letter-spacing:-0.02em;">Curious</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 22px;border-radius:18px;background:rgba(239,232,250,0.92);box-shadow:0 4px 14px rgba(115,85,165,0.08);">
          <span style="font-size:22px;font-weight:700;color:#7B5FA3;letter-spacing:0.06em;">I AM</span>
          <span style="font-size:37px;font-weight:900;color:#0D2B6B;letter-spacing:-0.02em;">Creative</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:center;gap:14px;padding:12px 22px;border-radius:18px;background:rgba(227,245,232,0.92);box-shadow:0 4px 14px rgba(65,130,88,0.08);">
          <span style="font-size:22px;font-weight:700;color:#418258;letter-spacing:0.06em;">I AM</span>
          <span style="font-size:37px;font-weight:900;color:#0D2B6B;letter-spacing:-0.02em;">Loved!</span>
        </div>
      </div>
      <div style="margin-top:auto;margin-bottom:66px;">
        <img class="mascot-img" src="{boy_uri}" style="width:280px;" alt="Boy Mascot">
      </div>
      <div class="push-badge push-left" style="top:812px;">PUSH</div>
    """
    c2_right = f"""
      <div style="margin-top:248px;">
        <img class="logo-img" src="{logo_uri}" style="width:376px;" alt="Hugs and Giggles">
      </div>
      <div style="margin-top:44px;font-size:50px;font-weight:900;line-height:1.08;letter-spacing:-0.03em;color:#0D2B6B;">
        Happy Morning<br><span style="color:#D87B5C;">Thought</span>
      </div>
      <div style="width:70px;height:4.5px;border-radius:99px;background:#D7C4EC;margin:24px auto;"></div>
      <div style="max-width:445px;font-size:29px;font-weight:600;line-height:1.46;color:#2E4466;">
        &ldquo;Today is a great day to learn something new — with hugs, giggles, and happy hearts.&rdquo;
      </div>
      <div style="margin-top:auto;margin-bottom:28px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot-img" src="{girl_uri}" style="width:280px;margin-bottom:18px;" alt="Girl Mascot">
        <div style="padding:9px 22px;border-radius:999px;background:rgba(255,255,255,0.88);box-shadow:0 4px 12px rgba(13,43,107,0.06);">
          <span class="motto" style="font-size:17.5px;">Play<span class="motto-dot">•</span>Learn<span class="motto-dot">•</span>Explore<span class="motto-dot">•</span>Grow</span>
        </div>
      </div>
      <div class="push-badge push-right" style="top:812px;">PUSH</div>
    """

    # ── CONCEPT 3: Minimalist Morning Mantra (Calm Frosted Botanical) ──
    c3_left = f"""
      <div style="margin-top:210px;padding-left:38px;">
        <span class="eyebrow" style="font-size:14.5px;color:#5D8070;letter-spacing:0.26em;">MORNING MANTRA</span>
      </div>
      <div style="width:52px;height:2.5px;background:#AFC5B8;margin:24px auto 32px;border-radius:99px;transform:translateX(19px);"></div>
      <div style="max-width:400px;margin-left:38px;font-size:44px;font-weight:800;line-height:1.20;letter-spacing:-0.025em;color:#14315B;text-shadow:0 0 18px rgba(255,255,255,0.92);">
        &ldquo;Great minds<br>begin with<br><span style="color:#4F7E6A;">happy<br>mornings.</span>&rdquo;
      </div>
      <div style="margin-top:42px;margin-left:38px;display:flex;flex-direction:column;gap:14px;font-size:24px;font-weight:500;color:#476078;letter-spacing:-0.01em;">
        <div>Smile wide.</div>
        <div>Share kindness.</div>
        <div>Celebrate small wins.</div>
      </div>
      <div style="margin-top:auto;margin-bottom:58px;">
        <img class="mascot-img" src="{boy_uri}" style="width:270px;opacity:0.96;" alt="Boy Mascot">
      </div>
      <div class="push-badge push-left" style="background:rgba(255,255,255,0.68);color:#4E6E61;border:1.5px solid rgba(93,128,112,0.28);">PUSH</div>
    """
    c3_right = f"""
      <div style="margin-top:164px;padding-right:28px;">
        <img class="logo-img" src="{logo_uri}" style="width:356px;" alt="Hugs and Giggles">
      </div>
      <div style="margin-top:64px;padding-right:34px;">
        <span class="eyebrow" style="font-size:14.5px;color:#9A7F54;letter-spacing:0.26em;">A PLACE TO BLOOM</span>
      </div>
      <div style="width:52px;height:2.5px;background:#DEC69B;margin:24px auto 32px;border-radius:99px;transform:translateX(-17px);"></div>
      <div style="max-width:400px;margin-right:34px;font-size:44px;font-weight:800;line-height:1.20;letter-spacing:-0.025em;color:#14315B;text-shadow:0 0 18px rgba(255,255,255,0.92);">
        &ldquo;Tiny hands<br>here build big,<br><span style="color:#B48642;">bright dreams.</span>&rdquo;
      </div>
      <div style="margin-top:auto;margin-bottom:28px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot-img" src="{girl_uri}" style="width:265px;margin-bottom:24px;opacity:0.96;" alt="Girl Mascot">
        <div style="padding:10px 24px;border-radius:999px;background:rgba(255,255,255,0.72);border:1px solid rgba(93,128,112,0.22);">
          <span class="motto" style="font-size:17.5px;color:#1A355E;">Play<span class="motto-dot" style="color:#C78D4B;">•</span>Learn<span class="motto-dot" style="color:#C78D4B;">•</span>Explore<span class="motto-dot" style="color:#C78D4B;">•</span>Grow</span>
        </div>
      </div>
      <div class="push-badge push-right" style="background:rgba(255,255,255,0.68);color:#4E6E61;border:1.5px solid rgba(93,128,112,0.28);">PUSH</div>
    """

    # ── CONCEPT 4: Kindness & Confidence Quote Pair (Storybook Garden) ──
    c4_left = f"""
      <div style="margin-top:52px;padding-left:20px;">
        <img class="logo-img" src="{logo_uri}" style="width:376px;" alt="Hugs and Giggles">
      </div>
      <div style="margin-top:78px;margin-left:38px;padding:9px 22px;border-radius:999px;background:rgba(255,255,255,0.88);border:1.5px solid rgba(105,148,108,0.28);">
        <span class="eyebrow" style="font-size:13.5px;color:#4D7B52;">FOR OUR LITTLE LEARNERS</span>
      </div>
      <div style="margin-top:26px;margin-left:38px;max-width:392px;padding:24px 20px;border-radius:36px;background:radial-gradient(ellipse at center, rgba(255,252,244,0.88) 45%, rgba(255,252,244,0.52) 78%, rgba(255,252,244,0) 100%);">
        <div style="font-size:38px;font-weight:900;line-height:1.20;letter-spacing:-0.025em;color:#0D2B6B;">
          &ldquo;You don&rsquo;t have to be perfect to be <span style="color:#D8743F;">amazing.</span>&rdquo;
        </div>
        <div style="width:62px;height:4px;border-radius:99px;background:#B7D09D;margin:22px auto 18px;"></div>
        <div style="font-size:23px;font-weight:600;line-height:1.42;color:#2E4C42;">
          Just bring your smile and a curious heart.
        </div>
      </div>
      <div style="margin-top:auto;margin-bottom:58px;">
        <img class="mascot-img" src="{boy_uri}" style="width:305px;" alt="Boy Mascot">
      </div>
      <div class="push-badge push-left">PUSH</div>
    """
    c4_right = f"""
      <div style="margin-top:156px;margin-right:38px;padding:9px 22px;border-radius:999px;background:rgba(255,248,238,0.92);border:1.5px solid rgba(216,136,88,0.28);">
        <span class="eyebrow" style="font-size:13.5px;color:#B86B3D;">A GENTLE MORNING THOUGHT</span>
      </div>
      <div style="margin-top:26px;margin-right:38px;max-width:400px;padding:26px 22px;border-radius:36px;background:radial-gradient(ellipse at center, rgba(255,252,244,0.88) 45%, rgba(255,252,244,0.52) 78%, rgba(255,252,244,0) 100%);">
        <div style="font-size:35px;font-weight:800;line-height:1.26;letter-spacing:-0.022em;color:#0D2B6B;">
          &ldquo;Behind every confident child is a <span style="color:#4D7B52;">joyful place</span> that believes in them every day.&rdquo;
        </div>
        <div style="width:62px;height:4px;border-radius:99px;background:#F1C59C;margin:24px auto 0;"></div>
      </div>
      <div style="margin-top:auto;margin-bottom:26px;display:flex;flex-direction:column;align-items:center;">
        <img class="mascot-img" src="{girl_uri}" style="width:298px;margin-bottom:18px;" alt="Girl Mascot">
        <div style="padding:10px 24px;border-radius:999px;background:rgba(255,255,255,0.88);box-shadow:0 4px 12px rgba(13,43,107,0.08);">
          <span class="motto" style="font-size:18px;">Play<span class="motto-dot">•</span>Learn<span class="motto-dot">•</span>Explore<span class="motto-dot">•</span>Grow</span>
        </div>
      </div>
      <div class="push-badge push-right">PUSH</div>
    """

    configs = [
        (
            "Concept 1 — Sunlit Pastel Welcome",
            "Every Morning Is a Fresh Start  •  Rising sun straddling the center seam, origami planes & welcoming mascots",
            "CONCEPT 1 OF 4",
            concept1_svg_bg(),
            c1_left,
            c1_right,
            "#D46E32",
            PREVIEW_DIR / "Concept_1_Sunlit_Welcome_PREVIEW.jpg",
        ),
        (
            "Concept 2 — “I AM…” Morning Affirmations",
            "Pastel watercolor rainbow & tulip meadow  •  Kids’ affirmation wall (great photo spot!) + Happy Morning Thought",
            "CONCEPT 2 OF 4",
            f'<img src="{bg2_uri}" alt="Rainbow Pastel Backdrop">',
            c2_left,
            c2_right,
            "#7B5FA3",
            PREVIEW_DIR / "Concept_2_I_AM_Affirmations_PREVIEW.jpg",
        ),
        (
            "Concept 3 — Minimalist Morning Mantra",
            "Calm frosted-glass botanical look  •  Eucalyptus, chamomile & soft golden rays with serene editorial quotes",
            "CONCEPT 3 OF 4",
            f'<img src="{bg3_uri}" alt="Minimal Botanical Backdrop">',
            c3_left,
            c3_right,
            "#4F7E6A",
            PREVIEW_DIR / "Concept_3_Minimal_Frosted_Mantra_PREVIEW.jpg",
        ),
        (
            "Concept 4 — Kindness & Confidence Garden",
            "Storybook pastel trees & cobblestone path meeting at center  •  Uplifting quotes for Kids & Parents",
            "CONCEPT 4 OF 4",
            f'<img src="{bg4_uri}" alt="Storybook Garden Backdrop">',
            c4_left,
            c4_right,
            "#4D7B52",
            PREVIEW_DIR / "Concept_4_Kindness_Garden_PREVIEW.jpg",
        ),
    ]

    comparison_items = []
    for title, subtitle, badge, bg_html, left_h, right_h, accent, out_jpg in configs:
        html = build_mockup_html(
            font_uri=font_uri,
            logo_uri=logo_uri,
            boy_uri=boy_uri,
            girl_uri=girl_uri,
            title=title,
            subtitle=subtitle,
            badge_text=badge,
            bg_html=bg_html,
            left_html=left_h,
            right_html=right_h,
            accent_color=accent,
        )
        render_html_to_jpg(browser, html, out_jpg)
        comparison_items.append((title, out_jpg))

    build_comparison_board(comparison_items, PREVIEW_DIR / "ALL_4_CONCEPTS_COMPARISON.jpg")
    write_gallery_html()


if __name__ == "__main__":
    main()
