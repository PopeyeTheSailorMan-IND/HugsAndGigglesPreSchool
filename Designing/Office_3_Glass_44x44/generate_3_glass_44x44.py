"""
Hugs and Giggles — 3 × Office Glass Murals (44 × 44 in each)
Unified Warm Cream Watercolor & Antique-Gold Edition

  Glass 1 (44×44 in): Music Flower Tree — सृजनं आनन्दं च । "Creativity brings Joy."
  Glass 2 (44×44 in): Stories & Heart Tree — विद्या विकासाय । "Learning nurtures Growth."
  Glass 3 (44×44 in): Spiritual Mantra Triptych (all 3 mantras side-by-side in ONE 44×44 in square)

Usage:
  python generate_3_glass_44x44.py --previews-only   # 1200×1200 px PNGs + side-by-side + OPEN_PREVIEWS.html
  python generate_3_glass_44x44.py --full-dpi 300    # Final 44×44 in @ 300 DPI JPGs (13,200×13,200 px)
"""

import argparse
import html
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent
DESIGN_DIR = BASE_DIR.parent
PREVIEWS_DIR = BASE_DIR / "previews"

LOGO_PATH = DESIGN_DIR / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
TREE_1_PATH = DESIGN_DIR / "Entry_Waiting_Wall_44x35" / "previews" / "Panel_1_Music_Tree_44x35_PREVIEW.jpg"
TREE_2_PATH = DESIGN_DIR / "Entry_Waiting_Wall_44x35" / "previews" / "Panel_2_Stories_Heart_Tree_44x35_PREVIEW.jpg"
TREE_2_ALT_PATH = DESIGN_DIR / "Entry_Waiting_Wall_44x35" / "previews" / "Panel_2_ALT_No_Heart_44x35_PREVIEW.jpg"

MANTRA_ASSETS = DESIGN_DIR / "Spiritual_Mantra_Panels_10x35" / "_shared_assets"
GARDEN_PATH = MANTRA_ASSETS / "bottom_garden_strip.jpg"
OFFICE_PHOTO_PATH = Path(
    r"C:\Users\Dell\.gemini\antigravity\brain\54ce6cb7-859f-4879-b3bc-b30b529c0b3e\.user_uploaded\media_1798871661751_155addd6.jpg"
)

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

# Design coordinate canvas (exact square 44:44)
CW, CH = 2400, 2400

MANTRA_PANELS = [
    {
        "id": "1",
        "eyebrow": "FOR NEW BEGINNINGS",
        "art": "panel1_arch_top_diya.jpg",
        "om_top_pct": 32.1,
        "om_size_px": 92,
        "om_halo_px": 152,
        "accent": "#B4671E",
        "accent_soft": "#D99A4E",
        "accent_bg": "rgba(217, 154, 78, 0.11)",
        "border_gold": "#C89B4D",
        "garden_slice": "_garden_slice_1.jpg",
        "sanskrit_lines": [
            "वक्रतुण्ड महाकाय",
            "सूर्यकोटि समप्रभ ।",
            "निर्विघ्नं कुरु मे देव",
            "सर्वकार्येषु सर्वदा ॥",
        ],
        "sanskrit_px": 45,
        "translit_lines": [
            "Vakratunda Mahakaya",
            "Suryakoti Samaprabha",
            "Nirvighnam Kuru Me Deva",
            "Sarvakaryeshu Sarvada",
        ],
        "meaning_html": "“Bless every new beginning<br/>and remove all hurdles.”",
    },
    {
        "id": "2",
        "eyebrow": "FOR WISDOM & LIGHT",
        "art": "panel2_arch_top_sunrise.jpg",
        "om_top_pct": 33.4,
        "om_size_px": 64,
        "om_halo_px": 112,
        "accent": "#A65E3D",
        "accent_soft": "#CC8E45",
        "accent_bg": "rgba(204, 142, 69, 0.11)",
        "border_gold": "#C69546",
        "garden_slice": "_garden_slice_2.jpg",
        "sanskrit_lines": [
            "ॐ भूर्भुवः स्वः",
            "तत्सवितुर्वरेण्यं ।",
            "भर्गो देवस्य धीमहि",
            "धियो यो नः प्रचोदयात् ॥",
        ],
        "sanskrit_px": 43,
        "translit_lines": [
            "Om Bhur Bhuvah Svah",
            "Tat Savitur Varenyam",
            "Bhargo Devasya Dhimahi",
            "Dhiyo Yo Nah Prachodayat",
        ],
        "meaning_html": "“May the divine light of wisdom<br/>brighten our minds.”",
    },
    {
        "id": "3",
        "eyebrow": "FOR MORNING GRATITUDE",
        "art": "panel3_arch_top_hands.jpg",
        "om_top_pct": 32.2,
        "om_size_px": 75,
        "om_halo_px": 124,
        "accent": "#3E6B4F",
        "accent_soft": "#9E8D56",
        "accent_bg": "rgba(79, 122, 93, 0.10)",
        "border_gold": "#BFA05A",
        "garden_slice": "_garden_slice_3.jpg",
        "sanskrit_lines": [
            "कराग्रे वसते लक्ष्मीः",
            "करमध्ये सरस्वती ।",
            "करमूले तु गोविन्दः",
            "प्रभाते करदर्शनम् ॥",
        ],
        "sanskrit_px": 44,
        "translit_lines": [
            "Karagre Vasate Lakshmih",
            "Karamadhye Sarasvati",
            "Karamule Tu Govindah",
            "Prabhate Karadarshanam",
        ],
        "meaning_html": "“Thank you for my hands<br/>that learn &amp; create.”",
    },
]

TREE_GLASSES = [
    {
        "slug": "Glass_1_Creativity_Joy_44x44",
        "label": "Glass 1 — Creativity brings Joy",
        "art": TREE_1_PATH,
        "sanskrit_lines": ["सृजनं", "आनन्दं च ।"],
        "translit_lines": ["Sṛjanaṁ", "Ānandaṁ Ca"],
        "english_lines": ["Creativity", "brings"],
        "script_word": "Joy.",
        "script_color": "#D96A16",
        "accent_gold": "#C89B4D",
        "garden_x0": 0.00,
        "garden_x1": 0.72,
    },
    {
        "slug": "Glass_2_Learning_Growth_44x44",
        "label": "Glass 2 — Learning nurtures Growth",
        "art": TREE_2_PATH,
        "sanskrit_lines": ["विद्या", "विकासाय ।"],
        "translit_lines": ["Vidyā", "Vikāsāya"],
        "english_lines": ["Learning", "nurtures"],
        "script_word": "Growth.",
        "script_color": "#2E7D44",
        "accent_gold": "#C69546",
        "garden_x0": 0.28,
        "garden_x1": 1.00,
    },
]


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome or Edge executable not found.")


def lotus_divider_svg(color: str, accent: str, width: int = 240) -> str:
    h = int(round(width * 36 / 240))
    return f"""
    <svg width="{width}" height="{h}" viewBox="0 0 240 36" fill="none" xmlns="http://www.w3.org/2000/svg">
      <line x1="6" y1="18" x2="92" y2="18" stroke="{color}" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>
      <circle cx="96" cy="18" r="2.4" fill="{color}" opacity="0.85"/>
      <path d="M120 6C116 12 114 17 120 25C126 17 124 12 120 6Z" fill="{accent}" opacity="0.90"/>
      <path d="M119 25C111 23 105 17 104 11C110 13 115 17 119 25Z" fill="{color}" opacity="0.78"/>
      <path d="M121 25C129 23 135 17 136 11C130 13 125 17 121 25Z" fill="{color}" opacity="0.78"/>
      <path d="M116 26C108 26 101 23 99 19C105 19 112 21 116 26Z" fill="{accent}" opacity="0.48"/>
      <path d="M124 26C132 26 139 23 141 19C135 19 128 21 124 26Z" fill="{accent}" opacity="0.48"/>
      <circle cx="144" cy="18" r="2.4" fill="{color}" opacity="0.85"/>
      <line x1="148" y1="18" x2="234" y2="18" stroke="{color}" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>
    </svg>"""


def corner_ornament_svg(color: str, transform: str = "", size: int = 58) -> str:
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 46 46" fill="none" style="transform:{transform}" xmlns="http://www.w3.org/2000/svg">
      <path d="M3 43V14C3 7.92487 7.92487 3 14 3H43" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity="0.80"/>
      <path d="M10 43V17C10 13.134 13.134 10 17 10H43" stroke="{color}" stroke-width="0.95" stroke-linecap="round" opacity="0.48"/>
      <path d="M14 14L19 11L16 16L19 21L14 18L9 21L12 16L9 11L14 14Z" fill="{color}" opacity="0.65"/>
    </svg>"""


def shared_styles() -> str:
    return f"""
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {CW}px;
    height: {CH}px;
    overflow: hidden;
    background: #F8F4E9;
    font-family: 'Inter', sans-serif;
  }}
  .canvas {{
    position: relative;
    width: {CW}px;
    height: {CH}px;
    background: radial-gradient(ellipse at 50% 42%, #FCF8EF 0%, #F8F3E6 62%, #F3ECDC 100%);
    overflow: hidden;
  }}
  .paper-grain {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.28;
    background-image:
      radial-gradient(rgba(165, 132, 85, 0.09) 1px, transparent 0),
      radial-gradient(rgba(120, 92, 58, 0.06) 1px, transparent 0);
    background-size: 28px 28px, 43px 43px;
    background-position: 0 0, 14px 19px;
    z-index: 2;
  }}
  /* Outer antique-gold double border matching all 3 glasses */
  .frame-outer {{
    position: absolute;
    inset: 46px;
    border: 3px solid #C89B4D;
    border-radius: 22px;
    opacity: 0.72;
    z-index: 20;
    pointer-events: none;
  }}
  .frame-inner {{
    position: absolute;
    inset: 62px;
    border: 1.5px solid #C89B4D;
    border-radius: 14px;
    opacity: 0.42;
    z-index: 20;
    pointer-events: none;
  }}
  .corner {{ position: absolute; z-index: 21; pointer-events: none; }}
  .c-tl {{ left: 38px; top: 38px; }}
  .c-tr {{ right: 38px; top: 38px; }}
  .c-bl {{ left: 38px; bottom: 38px; }}
  .c-br {{ right: 38px; bottom: 38px; }}

  /* Unified top brand header across all 3 glasses (no ®) */
  .top-brand {{
    position: absolute;
    left: 110px;
    right: 110px;
    top: 94px;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 44px;
    z-index: 15;
  }}
  .brand-line {{
    flex: 1;
    height: 2px;
    background: linear-gradient(90deg, rgba(200,155,77,0), rgba(200,155,77,0.85));
  }}
  .brand-line.right {{
    background: linear-gradient(90deg, rgba(200,155,77,0.85), rgba(200,155,77,0));
  }}
  .brand-diamond {{
    width: 10px;
    height: 10px;
    background: #C89B4D;
    transform: rotate(45deg);
    opacity: 0.85;
    flex-shrink: 0;
  }}
  .brand-logo-wrap {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}
  .brand-logo-wrap img {{
    width: 390px;
    height: auto;
    display: block;
  }}
  .brand-motto-top {{
    font-family: 'Inter', sans-serif;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: #5C4938;
    opacity: 0.88;
    text-transform: uppercase;
  }}
"""


def build_tree_glass_html(cfg: dict) -> str:
    art_uri = cfg["art"].as_uri()
    logo_uri = LOGO_PATH.as_uri()
    garden_uri = GARDEN_PATH.as_uri()

    sanskrit_html = "".join(f'<div class="sk-line">{html.escape(l)}</div>' for l in cfg["sanskrit_lines"])
    translit_html = "".join(f'<div class="tr-line">{html.escape(l)}</div>' for l in cfg["translit_lines"])
    english_html = "".join(f'<div class="en-line">{html.escape(l)}</div>' for l in cfg["english_lines"])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400;1,500&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet"/>
<style>
{shared_styles()}
  /* Subtle warm aura behind tree & quote */
  .hero-glow {{
    position: absolute;
    left: 20px;
    top: 320px;
    width: 1580px;
    height: 1580px;
    background: radial-gradient(circle, rgba(255,248,228,0.85) 0%, rgba(248,244,233,0) 68%);
    z-index: 1;
    pointer-events: none;
  }}

  /* Dominant Watercolor Tree Hero (left ~64% — rich & airy like SS2) */
  .tree-wrap {{
    position: absolute;
    left: 20px;
    top: 325px;
    width: 1600px;
    height: 1590px;
    z-index: 4;
    display: flex;
    align-items: center;
    justify-content: center;
    -webkit-mask-image: radial-gradient(ellipse 52% 52% at 50% 50%, black 66%, transparent 99%);
    mask-image: radial-gradient(ellipse 52% 52% at 50% 50%, black 66%, transparent 99%);
  }}
  .tree-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
    mix-blend-mode: multiply;
    filter: saturate(1.06) contrast(1.03);
  }}

  /* Continuous soft bottom wildflowers matching Glass 3 seamlessly */
  .bottom-meadow-full {{
    position: absolute;
    left: 48px;
    right: 48px;
    bottom: 48px;
    height: 365px;
    display: flex;
    overflow: hidden;
    z-index: 5;
    -webkit-mask-image: linear-gradient(to top, black 0%, black 56%, transparent 98%);
    mask-image: linear-gradient(to top, black 0%, black 56%, transparent 98%);
    opacity: 0.72;
  }}
  .bottom-meadow-full img {{
    width: 33.34%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
    mix-blend-mode: multiply;
    display: block;
  }}

  /* Right Poetic Quote Sanctuary (matching SS2 elegance) */
  .quote-col {{
    position: absolute;
    right: 120px;
    top: 390px;
    width: 720px;
    height: 1470px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    z-index: 12;
  }}
  .sk-block {{
    margin-bottom: 42px;
  }}
  .sk-line {{
    font-family: 'Noto Serif Devanagari', serif;
    font-size: 112px;
    font-weight: 700;
    line-height: 1.38;
    color: #341D11;
    letter-spacing: 0.005em;
    white-space: nowrap;
  }}
  .tr-block {{
    margin-bottom: 44px;
  }}
  .tr-line {{
    font-family: 'Inter', sans-serif;
    font-size: 46px;
    font-weight: 500;
    font-style: italic;
    line-height: 1.36;
    color: #5E402C;
    letter-spacing: 0.015em;
    white-space: nowrap;
  }}
  .lotus-div {{
    margin-bottom: 48px;
  }}
  .en-block {{
    margin-bottom: 8px;
  }}
  .en-line {{
    font-family: 'Inter', sans-serif;
    font-size: 68px;
    font-weight: 600;
    line-height: 1.24;
    color: #341D11;
    letter-spacing: -0.015em;
  }}
  .script-accent {{
    font-family: 'Dancing Script', cursive;
    font-size: 158px;
    font-weight: 700;
    line-height: 1.05;
    color: {cfg['script_color']};
    margin-top: 6px;
    text-shadow: 0 3px 16px rgba(255,255,255,0.7);
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="hero-glow"></div>
    <div class="paper-grain"></div>

    <!-- Top Brand Header -->
    <div class="top-brand">
      <span class="brand-line"></span>
      <span class="brand-diamond"></span>
      <div class="brand-logo-wrap">
        <img src="{logo_uri}" alt="Hugs and Giggles"/>
        <div class="brand-motto-top">Play &bull; Learn &bull; Explore &bull; Grow</div>
      </div>
      <span class="brand-diamond"></span>
      <span class="brand-line right"></span>
    </div>

    <!-- Left Watercolor Tree Hero -->
    <div class="tree-wrap">
      <img src="{art_uri}" alt="{html.escape(cfg['label'])}"/>
    </div>

    <!-- Right Quote Sanctuary -->
    <div class="quote-col">
      <div class="sk-block">{sanskrit_html}</div>
      <div class="tr-block">{translit_html}</div>
      <div class="lotus-div">{lotus_divider_svg(cfg['accent_gold'], cfg['script_color'], width=280)}</div>
      <div class="en-block">{english_html}</div>
      <div class="script-accent">{html.escape(cfg['script_word'])}</div>
    </div>

    <!-- Continuous matching bottom botanical meadow (zero seam) -->
    <div class="bottom-meadow-full">
      <img src="{(MANTRA_ASSETS / '_garden_slice_1.jpg').as_uri()}" alt=""/>
      <img src="{(MANTRA_ASSETS / '_garden_slice_2.jpg').as_uri()}" alt=""/>
      <img src="{(MANTRA_ASSETS / '_garden_slice_3.jpg').as_uri()}" alt=""/>
    </div>

    <!-- Unified Antique-Gold Double Frame -->
    <div class="frame-outer"></div>
    <div class="frame-inner"></div>
    <div class="corner c-tl">{corner_ornament_svg("#C89B4D", "rotate(0deg)")}</div>
    <div class="corner c-tr">{corner_ornament_svg("#C89B4D", "rotate(90deg)")}</div>
    <div class="corner c-bl">{corner_ornament_svg("#C89B4D", "rotate(-90deg)")}</div>
    <div class="corner c-br">{corner_ornament_svg("#C89B4D", "rotate(180deg)")}</div>
  </div>
</body>
</html>"""


def build_glass3_mantra_triptych_html() -> str:
    logo_uri = LOGO_PATH.as_uri()
    cols_html = ""
    # Each column is ~700px wide × 1978px tall inside 2400×2400 canvas
    col_w = 696
    art_w = 668
    art_h = int(round(art_w * 1344 / 756))  # 1187 px
    art_top = 42

    for p in MANTRA_PANELS:
        art_uri = (MANTRA_ASSETS / p["art"]).as_uri()
        garden_uri = (MANTRA_ASSETS / p["garden_slice"]).as_uri()
        om_center_y = art_top + art_h * (p["om_top_pct"] / 100.0)
        sanskrit_html = "".join(f'<div class="m-sk">{html.escape(l)}</div>' for l in p["sanskrit_lines"])
        translit_html = "".join(f'<div class="m-tr">{html.escape(l)}</div>' for l in p["translit_lines"])
        gold = p["border_gold"]

        cols_html += f"""
        <div class="m-col" style="--gold:{gold}; --accent:{p['accent']}; --accent-bg:{p['accent_bg']};">
          <div class="m-col-wash"></div>
          <div class="m-sub-frame"></div>

          <!-- Temple Arch Art -->
          <div class="m-arch-wrap" style="top:{art_top}px; width:{art_w}px; height:{art_h}px;">
            <img src="{art_uri}" alt=""/>
          </div>

          <!-- Centered Sacred Om inside Halo -->
          <div class="m-om-halo" style="top:{om_center_y:.1f}px; width:{p['om_halo_px']}px; height:{p['om_halo_px']}px;"></div>
          <div class="m-om" style="top:{om_center_y - 2:.1f}px; font-size:{p['om_size_px']}px;">ॐ</div>

          <!-- Typography Sanctuary -->
          <div class="m-text-zone">
            <div class="m-eyebrow-row">
              <span class="m-eb-line"></span>
              <span class="m-eyebrow">{html.escape(p['eyebrow'])}</span>
              <span class="m-eb-line right"></span>
            </div>
            <div class="m-sk-block" style="font-size:{p['sanskrit_px']}px;">
              {sanskrit_html}
            </div>
            <div class="m-div">{lotus_divider_svg(gold, p['accent_soft'], width=176)}</div>
            <div class="m-tr-block">
              {translit_html}
            </div>
            <div class="m-meaning-wrap">
              <div class="m-meaning">{p['meaning_html']}</div>
            </div>
          </div>

          <!-- Continuous Watercolor Floral Meadow at Column Base -->
          <div class="m-garden-wrap">
            <img src="{garden_uri}" alt=""/>
          </div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet"/>
<style>
{shared_styles()}

  .triptych-row {{
    position: absolute;
    left: 108px;
    right: 108px;
    top: 288px;
    bottom: 102px;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    gap: 48px;
    z-index: 6;
  }}

  .m-col {{
    position: relative;
    width: {col_w}px;
    background: linear-gradient(180deg, rgba(252,249,241,0.92) 0%, rgba(248,244,233,0.96) 100%);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: 0 4px 20px rgba(96, 70, 32, 0.06);
  }}
  .m-sub-frame {{
    position: absolute;
    inset: 14px;
    border: 2px solid var(--gold);
    border-radius: 12px;
    opacity: 0.65;
    z-index: 12;
    pointer-events: none;
  }}
  .m-col-wash {{
    position: absolute;
    left: 24px;
    right: 24px;
    top: 900px;
    height: 760px;
    background: radial-gradient(ellipse at 50% 45%, var(--accent-bg) 0%, rgba(248,244,233,0) 70%);
    z-index: 1;
    pointer-events: none;
  }}

  .m-arch-wrap {{
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
    z-index: 3;
    -webkit-mask-image: linear-gradient(to bottom, black 0%, black 69%, transparent 88%);
    mask-image: linear-gradient(to bottom, black 0%, black 69%, transparent 88%);
  }}
  .m-arch-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    mix-blend-mode: multiply;
  }}
  .m-om-halo {{
    position: absolute;
    left: 50%;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 246, 214, 0.88) 0%, rgba(245, 206, 118, 0.28) 55%, transparent 74%);
    z-index: 4;
    pointer-events: none;
  }}
  .m-om {{
    position: absolute;
    left: 50%;
    transform: translate(-50%, -50%);
    font-family: 'Noto Serif Devanagari', serif;
    font-weight: 700;
    line-height: 1;
    background: linear-gradient(170deg, #8F5C14 0%, #C48A28 48%, #9A6315 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 2px 8px rgba(212, 162, 68, 0.35));
    z-index: 5;
  }}

  /* Text Sanctuary cleanly placed below the lotus/diya/hands */
  .m-text-zone {{
    position: absolute;
    left: 34px;
    right: 34px;
    top: 970px;
    bottom: 295px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    z-index: 10;
  }}
  .m-eyebrow-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    margin-bottom: 26px;
    width: 100%;
  }}
  .m-eb-line {{
    width: 44px;
    height: 1.5px;
    background: linear-gradient(90deg, transparent, var(--gold));
  }}
  .m-eb-line.right {{
    background: linear-gradient(90deg, var(--gold), transparent);
  }}
  .m-eyebrow {{
    font-family: 'Inter', sans-serif;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: var(--accent);
    white-space: nowrap;
  }}
  .m-sk-block {{
    font-family: 'Noto Serif Devanagari', serif;
    font-weight: 700;
    line-height: 1.56;
    color: #341D11;
    margin-bottom: 24px;
  }}
  .m-sk {{ white-space: nowrap; }}
  .m-div {{ margin-bottom: 22px; display: flex; justify-content: center; }}
  .m-tr-block {{ margin-bottom: 28px; }}
  .m-tr {{
    font-family: 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 500;
    line-height: 1.58;
    color: #5E402C;
    white-space: nowrap;
  }}
  .m-meaning-wrap {{
    max-width: 520px;
    padding: 16px 24px;
    border-top: 1.5px solid rgba(196, 150, 62, 0.50);
    border-bottom: 1.5px solid rgba(196, 150, 62, 0.50);
  }}
  .m-meaning {{
    font-family: 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 500;
    font-style: italic;
    line-height: 1.48;
    color: var(--accent);
  }}

  .m-garden-wrap {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 330px;
    z-index: 4;
    -webkit-mask-image: linear-gradient(to top, black 0%, black 60%, transparent 98%);
    mask-image: linear-gradient(to top, black 0%, black 60%, transparent 98%);
  }}
  .m-garden-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
    display: block;
    mix-blend-mode: multiply;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="paper-grain"></div>

    <!-- Unified Top Brand Header (identical position to Glass 1 & 2) -->
    <div class="top-brand">
      <span class="brand-line"></span>
      <span class="brand-diamond"></span>
      <div class="brand-logo-wrap">
        <img src="{logo_uri}" alt="Hugs and Giggles"/>
        <div class="brand-motto-top">Play &bull; Learn &bull; Explore &bull; Grow</div>
      </div>
      <span class="brand-diamond"></span>
      <span class="brand-line right"></span>
    </div>

    <!-- 3 Spiritual Mantra Columns Side-by-Side -->
    <div class="triptych-row">
      {cols_html}
    </div>

    <!-- Unified Antique-Gold Double Frame -->
    <div class="frame-outer"></div>
    <div class="frame-inner"></div>
    <div class="corner c-tl">{corner_ornament_svg("#C89B4D", "rotate(0deg)")}</div>
    <div class="corner c-tr">{corner_ornament_svg("#C89B4D", "rotate(90deg)")}</div>
    <div class="corner c-bl">{corner_ornament_svg("#C89B4D", "rotate(-90deg)")}</div>
    <div class="corner c-br">{corner_ornament_svg("#C89B4D", "rotate(180deg)")}</div>
  </div>
</body>
</html>"""


def render_pdf_to_jpg(browser: Path, html_str: str, out_jpg: Path, target_px: int, dpi: int) -> None:
    """Render HTML to exact square Vector PDF via Chrome, then rasterize cleanly via pypdfium2."""
    import pypdfium2 as pdfium

    # Inject exact @page size & print color fidelity (96 CSS px = 1 in => 2400px = 25in exact square)
    print_css = f"""
<style>
  @page {{ size: {CW}px {CH}px; margin: 0; }}
  @media print {{
    html, body {{
      width: {CW}px !important;
      height: {CH}px !important;
      margin: 0 !important;
      padding: 0 !important;
      overflow: hidden !important;
      -webkit-print-color-adjust: exact !important;
      print-color-adjust: exact !important;
    }}
  }}
</style>
</head>"""
    html_print = html_str.replace("</head>", print_css, 1)

    tmp_pdf = out_jpg.with_suffix(".tmp.pdf")
    tmp_pdf.unlink(missing_ok=True)
    out_jpg.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_print)
        tmp_html = Path(f.name)
    try:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=8000",
            f"--print-to-pdf={tmp_pdf}",
            tmp_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if not tmp_pdf.exists():
            raise RuntimeError(f"Failed PDF render for {out_jpg.name}: {res.stderr}")

        doc = pdfium.PdfDocument(str(tmp_pdf))
        page = doc[0]
        pw, ph = page.get_size()
        scale = target_px / pw
        bitmap = page.render(scale=scale, may_draw_forms=False)
        im = bitmap.to_pil().convert("RGB")
        doc.close()
        if im.size != (target_px, target_px):
            im = im.resize((target_px, target_px), Image.Resampling.LANCZOS)
        im.save(out_jpg, "JPEG", quality=93, subsampling=0, dpi=(dpi, dpi))
    finally:
        tmp_html.unlink(missing_ok=True)
        tmp_pdf.unlink(missing_ok=True)


def render_html(browser: Path, html_str: str, out_png: Path, width: int, height: int, scale: float) -> None:
    out_png.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_str)
        tmp = Path(f.name)
    try:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{height}",
            "--virtual-time-budget=7000",
            f"--screenshot={out_png}",
            tmp.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
        if not out_png.exists():
            raise RuntimeError(f"Failed rendering {out_png.name}: {res.stderr}")
    finally:
        tmp.unlink(missing_ok=True)


def build_side_by_side_preview(browser: Path, p1: Path, p2: Path, p3: Path, out_path: Path) -> None:
    s = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing:border-box; margin:0; padding:0; }}
  body {{ width:2400px; height:1020px; background:#EAE5DB; font-family:'Inter',sans-serif; padding:44px 52px; }}
  .head {{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:28px; }}
  h1 {{ font-size:32px; color:#0D2B6B; font-weight:800; }}
  .sub {{ font-size:18px; color:#5E4B3A; font-weight:600; }}
  .row {{ display:grid; grid-template-columns:repeat(3,1fr); gap:42px; }}
  .card {{ background:#fff; padding:14px; border-radius:14px; box-shadow:0 12px 32px rgba(40,25,10,0.16); }}
  .card img {{ width:100%; aspect-ratio:1/1; display:block; border:6px solid #F1F1EE; }}
  .lbl {{ text-align:center; padding-top:12px; font-size:18px; font-weight:700; color:#0D2B6B; }}
  .lbl span {{ display:block; font-size:14px; font-weight:500; color:#6B5B4A; margin-top:2px; }}
</style></head>
<body>
  <div class="head">
    <h1>Hugs and Giggles — 3 Office Glass Set (3 &times; 44&times;44 in)</h1>
    <div class="sub">Coordinated Warm Cream &amp; Antique-Gold Edition &bull; Preview Only</div>
  </div>
  <div class="row">
    <div class="card"><img src="{p1.as_uri()}"/><div class="lbl">Glass 1 — 44&Prime;&times;44&Prime;<span>Creativity brings Joy (Music Tree)</span></div></div>
    <div class="card"><img src="{p2.as_uri()}"/><div class="lbl">Glass 2 — 44&Prime;&times;44&Prime;<span>Learning nurtures Growth (Heart &amp; Books Tree)</span></div></div>
    <div class="card"><img src="{p3.as_uri()}"/><div class="lbl">Glass 3 — 44&Prime;&times;44&Prime;<span>All 3 Spiritual Mantras in One Square</span></div></div>
  </div>
</body></html>"""
    render_html(browser, s, out_path, 2400, 1020, 1.0)


def build_office_photo_mockup(glass1_png: Path, out_path: Path) -> None:
    """Paste Glass 1 preview into the actual 44×44 office window photo so the owner sees it in-situ!"""
    if not OFFICE_PHOTO_PATH.exists():
        return
    base = Image.open(OFFICE_PHOTO_PATH).convert("RGBA")
    w, h = base.size
    # Glass opening coordinates measured visually in the uploaded portrait photo (black gasket inside white frame)
    # Left=26px, Right=w-52px, Top=20.0%, Bottom=75.1%
    x0 = int(w * 0.014)
    y0 = int(h * 0.197)
    x1 = int(w * 0.942)
    y1 = int(h * 0.736)
    gw, gh = x1 - x0, y1 - y0
    art = Image.open(glass1_png).convert("RGBA").resize((gw, gh), Image.Resampling.LANCZOS)
    # Very gentle inner matte shading
    base.alpha_composite(art, (x0, y0))
    base.convert("RGB").save(out_path, quality=92)


def write_gallery_html() -> None:
    page = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — 3 Office Glass Set (44×44 in) Previews</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap" rel="stylesheet"/>
<style>
  * { box-sizing:border-box; margin:0; padding:0; }
  body { font-family:'Inter',sans-serif; background:#F5F1E8; color:#1E293B; padding:36px 28px 64px; }
  .wrap { max-width:1360px; margin:0 auto; }
  h1 { color:#0D2B6B; font-size:28px; font-weight:800; margin-bottom:6px; }
  .sub { color:#5E4B3A; font-size:15px; margin-bottom:28px; }
  .sec { font-size:13px; font-weight:800; letter-spacing:0.08em; text-transform:uppercase; color:#F97316; margin:28px 0 12px; }
  .hero { background:#fff; border-radius:16px; padding:12px; box-shadow:0 10px 28px rgba(0,0,0,0.08); }
  .hero img { width:100%; display:block; border-radius:10px; cursor:zoom-in; }
  .grid3 { display:grid; grid-template-columns:repeat(3,1fr); gap:24px; }
  @media (max-width:960px){ .grid3 { grid-template-columns:1fr; } }
  .card { background:#fff; border-radius:14px; overflow:hidden; box-shadow:0 8px 24px rgba(0,0,0,0.08); }
  .card img { width:100%; display:block; cursor:zoom-in; }
  .meta { padding:14px 16px; }
  .meta b { color:#0D2B6B; font-size:15px; display:block; }
  .meta span { color:#6B5B4A; font-size:13px; }
  .photo-row { display:grid; grid-template-columns:440px 1fr; gap:24px; align-items:start; }
  @media (max-width:900px){ .photo-row { grid-template-columns:1fr; } }
  .note { background:#FFF7ED; border-left:5px solid #F97316; padding:18px 22px; border-radius:12px; font-size:14.5px; line-height:1.6; color:#431407; }
  .lb { position:fixed; inset:0; background:rgba(10,15,28,0.92); display:none; align-items:center; justify-content:center; padding:24px; z-index:99; cursor:zoom-out; }
  .lb.open { display:flex; }
  .lb img { max-width:95vw; max-height:94vh; border-radius:8px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Hugs and Giggles — 3 Office Glass Murals (3 &times; 44&Prime;&times;44&Prime;)</h1>
  <p class="sub">Coordinated Warm Cream &amp; Antique-Gold Set &bull; 1200 &times; 1200 px Previews for Approval (Click any image to zoom)</p>

  <div class="sec">1. All 3 Glasses Side-by-Side</div>
  <div class="hero"><img src="previews/ALL_3_GLASSES_SIDE_BY_SIDE_PREVIEW.jpg" onclick="openLB(this.src)"/></div>

  <div class="sec">2. Individual 44 &times; 44 in Previews (1200 &times; 1200 px)</div>
  <div class="grid3">
    <div class="card">
      <img src="previews/Glass_1_Creativity_Joy_44x44_PREVIEW_1200x1200.png" onclick="openLB(this.src)"/>
      <div class="meta"><b>Glass 1: Creativity brings Joy</b><span>Music Flower Tree &bull; सृजनं आनन्दं च ।</span></div>
    </div>
    <div class="card">
      <img src="previews/Glass_2_Learning_Growth_44x44_PREVIEW_1200x1200.png" onclick="openLB(this.src)"/>
      <div class="meta"><b>Glass 2: Learning nurtures Growth</b><span>Stories &amp; Heart Tree &bull; विद्या विकासाय ।</span></div>
    </div>
    <div class="card">
      <img src="previews/Glass_3_Spiritual_Mantras_44x44_PREVIEW_1200x1200.png" onclick="openLB(this.src)"/>
      <div class="meta"><b>Glass 3: Spiritual Mantra Triptych</b><span>Vakratunda &bull; Gayatri &bull; Karagre (All 3 in 1)</span></div>
    </div>
  </div>

  <div class="sec">3. In-Situ Preview on Your Actual Office Glass</div>
  <div class="photo-row">
    <div class="card"><img src="previews/Office_Glass_1_InSitu_Mockup.jpg" onclick="openLB(this.src)"/></div>
    <div class="note">
      <b>Ready for your review &amp; print confirmation!</b><br/><br/>
      Before I export the giant print-ready <b>44 &times; 44 in @ 300 DPI (13,200 &times; 13,200 px) JPGs</b>, please confirm:<br/>
      &bull; <b>Look &amp; text:</b> Are all 3 designs approved as shown?<br/>
      &bull; <b>Glass 2 tree:</b> Keep the <b>glowing heart</b> (shown) or switch to the no-heart tree?<br/>
      &bull; <b>Desk/printer clearance:</b> Is the bottom clearance okay, or raise art slightly higher?<br/>
      &bull; <b>Print margin / vinyl type:</b> Exact <b>44 &times; 44 in</b> edge-to-edge or add <b>+0.5 in bleed</b> for trimming? Solid opaque vinyl or frosted/translucent?<br/>
      &bull; <b>Glass 3 header:</b> Single centered logo at top (shown) or tiny logo inside each of the 3 mantra strips?
    </div>
  </div>
</div>
<div class="lb" id="lb" onclick="this.classList.remove('open')"><img id="lb-img"/></div>
<script>
function openLB(s){ document.getElementById('lb-img').src=s; document.getElementById('lb').classList.add('open'); }
document.addEventListener('keydown', e=>{ if(e.key==='Escape') document.getElementById('lb').classList.remove('open'); });
</script>
</body></html>"""
    (BASE_DIR / "OPEN_PREVIEWS.html").write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--previews-only", action="store_true")
    parser.add_argument("--full-dpi", type=int, default=0, help="Export final 44×44 in JPGs at given DPI (e.g. 300)")
    args = parser.parse_args()

    browser = find_browser()
    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

    jobs = [
        (TREE_GLASSES[0]["slug"], build_tree_glass_html(TREE_GLASSES[0])),
        (TREE_GLASSES[1]["slug"], build_tree_glass_html(TREE_GLASSES[1])),
        ("Glass_3_Spiritual_Mantras_44x44", build_glass3_mantra_triptych_html()),
    ]

    if args.full_dpi > 0:
        px = 44 * args.full_dpi
        print(f"Exporting 3 FINAL files via Vector PDF → pypdfium2 at 44×44 in @ {args.full_dpi} DPI ({px}×{px} px)...")
        for slug, html_str in jobs:
            out_jpg = BASE_DIR / f"{slug}_{args.full_dpi}DPI.jpg"
            render_pdf_to_jpg(browser, html_str, out_jpg, px, args.full_dpi)
            size_mb = out_jpg.stat().st_size / 1048576
            print(f"  [SAVED] {out_jpg.name} ({px}×{px} px, {size_mb:.2f} MB)")
        return

    # Preview mode: exact crisp 1200×1200 px PNGs
    preview_paths = []
    for slug, html_str in jobs:
        out_png = PREVIEWS_DIR / f"{slug}_PREVIEW_1200x1200.png"
        render_html(browser, html_str, out_png, CW, CH, 0.5)
        preview_paths.append(out_png)
        print(f"  [PREVIEW] {out_png.name} {Image.open(out_png).size}")

    sbs_path = PREVIEWS_DIR / "ALL_3_GLASSES_SIDE_BY_SIDE_PREVIEW.jpg"
    tmp_sbs = PREVIEWS_DIR / "_tmp_sbs.png"
    build_side_by_side_preview(browser, preview_paths[0], preview_paths[1], preview_paths[2], tmp_sbs)
    Image.open(tmp_sbs).convert("RGB").save(sbs_path, "JPEG", quality=92)
    tmp_sbs.unlink(missing_ok=True)
    print(f"  [PREVIEW] {sbs_path.name}")

    insitu_path = PREVIEWS_DIR / "Office_Glass_1_InSitu_Mockup.jpg"
    build_office_photo_mockup(preview_paths[0], insitu_path)
    if insitu_path.exists():
        print(f"  [MOCKUP]  {insitu_path.name}")

    write_gallery_html()
    print(f"  [GALLERY] {(BASE_DIR / 'OPEN_PREVIEWS.html').name}")


if __name__ == "__main__":
    main()
