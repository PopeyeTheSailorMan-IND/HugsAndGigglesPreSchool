"""
Hugs and Giggles — Spiritual Mantra Wall Panels (3 × 10×35 in Triptych)
Soft Watercolor Temple-Arch Mural Edition

Usage:
  python generate_mantra_panels.py --previews-only   # 800×2800 px PNGs + Triptych Mockup + OPEN_PREVIEWS.html
  python generate_mantra_panels.py --full-dpi 300    # Final 10×35 in @ 300 DPI JPGs (3,000×10,500 px)
"""

import argparse
import html
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_DIR = BASE_DIR / "_shared_assets"
PREVIEWS_DIR = BASE_DIR / "previews"
LOGO_PATH = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
GARDEN_PATH = ASSETS_DIR / "bottom_garden_strip.jpg"

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

# Exact 10 × 35 in proportions (100 CSS px = 1 inch)
CW, CH = 1000, 3500

PANELS = [
    {
        "id": "1",
        "slug": "1_Vakratunda_Mahakaya",
        "title": "Vakratunda Mahakaya",
        "eyebrow": "FOR NEW BEGINNINGS",
        "art": "panel1_arch_top_diya.jpg",
        # Art positioning inside 1000×3500 panel (tuned so all 3 arches & halos harmonize)
        "art_width_px": 1000,
        "art_top_px": 110,
        # Exact center of the empty glowing halo inside the rendered art box (in % of art image)
        "om_top_pct": 32.1,
        "om_size_px": 146,
        "om_halo_px": 240,
        # Accent palette (warm saffron-gold)
        "accent": "#B4671E",
        "accent_soft": "#D99A4E",
        "accent_bg": "rgba(217, 154, 78, 0.12)",
        "border_gold": "#C89B4D",
        # Horizontal slice of panoramic bottom garden strip (fraction of width)
        "garden_x0": 0.00,
        "garden_x1": 0.56,
        "sanskrit_lines": [
            "वक्रतुण्ड महाकाय",
            "सूर्यकोटि समप्रभ ।",
            "निर्विघ्नं कुरु मे देव",
            "सर्वकार्येषु सर्वदा ॥",
        ],
        "sanskrit_size_px": 74,
        "translit_lines": [
            "Vakratunda Mahakaya",
            "Suryakoti Samaprabha",
            "Nirvighnam Kuru Me Deva",
            "Sarvakaryeshu Sarvada",
        ],
        "meaning_html": "“Bless every new beginning<br/>and remove all hurdles.”",
        "meaning_width_px": 740,
    },
    {
        "id": "2",
        "slug": "2_Gayatri_Mantra",
        "title": "Gayatri Mantra",
        "eyebrow": "FOR WISDOM & LIGHT",
        "art": "panel2_arch_top_sunrise.jpg",
        "art_width_px": 1000,
        "art_top_px": 92,
        "om_top_pct": 33.4,
        "om_size_px": 100,
        "om_halo_px": 160,
        # Accent palette (radiant dawn amber & soft lotus rose)
        "accent": "#A65E3D",
        "accent_soft": "#CC8E45",
        "accent_bg": "rgba(204, 142, 69, 0.12)",
        "border_gold": "#C69546",
        "garden_x0": 0.22,
        "garden_x1": 0.78,
        "sanskrit_lines": [
            "ॐ भूर्भुवः स्वः",
            "तत्सवितुर्वरेण्यं ।",
            "भर्गो देवस्य धीमहि",
            "धियो यो नः प्रचोदयात् ॥",
        ],
        "sanskrit_size_px": 70,
        "translit_lines": [
            "Om Bhur Bhuvah Svah",
            "Tat Savitur Varenyam",
            "Bhargo Devasya Dhimahi",
            "Dhiyo Yo Nah Prachodayat",
        ],
        "meaning_html": "“May the divine light of wisdom<br/>brighten our minds.”",
        "meaning_width_px": 750,
    },
    {
        "id": "3",
        "slug": "3_Karagre_Vasate_Lakshmi",
        "title": "Karagre Vasate Lakshmi",
        "eyebrow": "FOR MORNING GRATITUDE",
        "art": "panel3_arch_top_hands.jpg",
        "art_width_px": 980,
        "art_top_px": 105,
        "om_top_pct": 32.2,
        "om_size_px": 118,
        "om_halo_px": 190,
        # Accent palette (gentle sage leaf & soft lotus)
        "accent": "#3E6B4F",
        "accent_soft": "#9E8D56",
        "accent_bg": "rgba(79, 122, 93, 0.10)",
        "border_gold": "#BFA05A",
        "garden_x0": 0.44,
        "garden_x1": 1.00,
        "sanskrit_lines": [
            "कराग्रे वसते लक्ष्मीः",
            "करमध्ये सरस्वती ।",
            "करमूले तु गोविन्दः",
            "प्रभाते करदर्शनम् ॥",
        ],
        "sanskrit_size_px": 72,
        "translit_lines": [
            "Karagre Vasate Lakshmih",
            "Karamadhye Sarasvati",
            "Karamule Tu Govindah",
            "Prabhate Karadarshanam",
        ],
        "meaning_html": "“Thank you for my hands<br/>that learn &amp; create.”",
        "meaning_width_px": 720,
    },
]


def find_browser() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise FileNotFoundError("Chrome or Edge executable not found.")


def prepare_garden_slices() -> None:
    """Slice the panoramic bottom watercolor meadow into 3 harmonious matching strips."""
    src = Image.open(GARDEN_PATH).convert("RGB")
    w, h = src.size
    for p in PANELS:
        out_path = ASSETS_DIR / f"_garden_slice_{p['id']}.jpg"
        x0 = int(w * p["garden_x0"])
        x1 = int(w * p["garden_x1"])
        # Crop out any empty ivory sky at very top so flowers sit generously high
        y0 = int(h * 0.22)
        crop = src.crop((x0, y0, x1, h))
        crop.save(out_path, quality=96)


def lotus_divider_svg(color: str, accent: str) -> str:
    return f"""
    <svg width="240" height="36" viewBox="0 0 240 36" fill="none" xmlns="http://www.w3.org/2000/svg">
      <line x1="6" y1="18" x2="92" y2="18" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity="0.72"/>
      <circle cx="96" cy="18" r="2.2" fill="{color}" opacity="0.8"/>
      <path d="M120 6C116 12 114 17 120 25C126 17 124 12 120 6Z" fill="{accent}" opacity="0.85"/>
      <path d="M119 25C111 23 105 17 104 11C110 13 115 17 119 25Z" fill="{color}" opacity="0.72"/>
      <path d="M121 25C129 23 135 17 136 11C130 13 125 17 121 25Z" fill="{color}" opacity="0.72"/>
      <path d="M116 26C108 26 101 23 99 19C105 19 112 21 116 26Z" fill="{accent}" opacity="0.45"/>
      <path d="M124 26C132 26 139 23 141 19C135 19 128 21 124 26Z" fill="{accent}" opacity="0.45"/>
      <circle cx="144" cy="18" r="2.2" fill="{color}" opacity="0.8"/>
      <line x1="148" y1="18" x2="234" y2="18" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity="0.72"/>
    </svg>"""


def corner_ornament_svg(color: str, transform: str = "") -> str:
    return f"""
    <svg width="46" height="46" viewBox="0 0 46 46" fill="none" style="transform:{transform}" xmlns="http://www.w3.org/2000/svg">
      <path d="M3 43V14C3 7.92487 7.92487 3 14 3H43" stroke="{color}" stroke-width="1.6" stroke-linecap="round" opacity="0.78"/>
      <path d="M10 43V17C10 13.134 13.134 10 17 10H43" stroke="{color}" stroke-width="0.9" stroke-linecap="round" opacity="0.45"/>
      <path d="M14 14L19 11L16 16L19 21L14 18L9 21L12 16L9 11L14 14Z" fill="{color}" opacity="0.62"/>
    </svg>"""


def build_panel_html(p: dict) -> str:
    art_uri = (ASSETS_DIR / p["art"]).as_uri()
    garden_uri = (ASSETS_DIR / f"_garden_slice_{p['id']}.jpg").as_uri()
    logo_uri = LOGO_PATH.as_uri()

    art_w = p["art_width_px"]
    art_h = int(round(art_w * 1344 / 756))
    art_left = (CW - art_w) // 2
    art_top = p["art_top_px"]
    # Exact vertical pixel position of Om center inside the 1000×3500 canvas
    om_center_y = art_top + art_h * (p["om_top_pct"] / 100.0)

    sanskrit_html = "".join(
        f'<div class="sk-line">{html.escape(line)}</div>' for line in p["sanskrit_lines"]
    )
    translit_html = "".join(
        f'<div class="tr-line">{html.escape(line)}</div>' for line in p["translit_lines"]
    )

    gold = p["border_gold"]
    accent = p["accent"]
    accent_soft = p["accent_soft"]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Noto+Serif+Devanagari:wght@500;600;700&family=Tiro+Devanagari+Sanskrit:ital@0;1&display=swap" rel="stylesheet"/>
<style>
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
    background: linear-gradient(180deg, #F8F5EA 0%, #F9F5EB 45%, #F8F4E9 100%);
    overflow: hidden;
  }}

  /* Subtle handmade paper fiber grain */
  .paper-grain {{
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0.28;
    background-image:
      radial-gradient(rgba(165, 132, 85, 0.08) 1px, transparent 0),
      radial-gradient(rgba(120, 92, 58, 0.05) 1px, transparent 0);
    background-size: 26px 26px, 41px 41px;
    background-position: 0 0, 13px 17px;
    z-index: 2;
  }}

  /* Soft atmospheric inner glow in middle text sanctuary */
  .sanctuary-wash {{
    position: absolute;
    left: 60px;
    right: 60px;
    top: 1580px;
    height: 1220px;
    background: radial-gradient(ellipse at 50% 45%, {p['accent_bg']} 0%, rgba(248,244,233,0) 70%);
    z-index: 1;
    pointer-events: none;
  }}

  /* Top watercolor temple arch artwork */
  .arch-art-wrap {{
    position: absolute;
    left: {art_left}px;
    top: {art_top}px;
    width: {art_w}px;
    height: {art_h}px;
    z-index: 3;
    -webkit-mask-image: linear-gradient(to bottom, black 0%, black 70%, transparent 93%);
    mask-image: linear-gradient(to bottom, black 0%, black 70%, transparent 93%);
  }}
  .arch-art-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    mix-blend-mode: multiply;
  }}

  /* Sacred Om placed dead-center inside the painted golden halo */
  .om-halo {{
    position: absolute;
    left: 50%;
    top: {om_center_y:.1f}px;
    transform: translate(-50%, -50%);
    width: {p['om_halo_px']}px;
    height: {p['om_halo_px']}px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255, 246, 214, 0.85) 0%, rgba(245, 206, 118, 0.25) 55%, transparent 74%);
    z-index: 4;
    pointer-events: none;
  }}
  .om-symbol {{
    position: absolute;
    left: 50%;
    top: {om_center_y - 3:.1f}px;
    transform: translate(-50%, -50%);
    font-family: 'Noto Serif Devanagari', 'Tiro Devanagari Sanskrit', serif;
    font-size: {p['om_size_px']}px;
    font-weight: 600;
    line-height: 1;
    background: linear-gradient(170deg, #8F5C14 0%, #C48A28 48%, #9A6315 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    filter: drop-shadow(0 2px 10px rgba(212, 162, 68, 0.35));
    z-index: 5;
    user-select: none;
  }}

  /* Bottom seamless watercolor floral meadow (rising directly off green turf) */
  .garden-wrap {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 760px;
    z-index: 3;
    -webkit-mask-image: linear-gradient(to top, black 0%, black 66%, transparent 98%);
    mask-image: linear-gradient(to top, black 0%, black 66%, transparent 98%);
  }}
  .garden-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
    display: block;
    mix-blend-mode: multiply;
  }}

  /* Delicate gold double inset border (safe inside real white frame) */
  .frame-outer {{
    position: absolute;
    inset: 44px 48px 44px 48px;
    border: 2px solid {gold};
    border-radius: 18px;
    opacity: 0.72;
    z-index: 8;
    pointer-events: none;
  }}
  .frame-inner {{
    position: absolute;
    inset: 58px 62px 58px 62px;
    border: 1px solid {gold};
    border-radius: 12px;
    opacity: 0.40;
    z-index: 8;
    pointer-events: none;
  }}
  .corner {{
    position: absolute;
    z-index: 9;
    pointer-events: none;
  }}
  .c-tl {{ left: 38px; top: 38px; }}
  .c-tr {{ right: 38px; top: 38px; }}
  .c-bl {{ left: 38px; bottom: 38px; }}
  .c-br {{ right: 38px; bottom: 38px; }}

  /* Center Mantra Typography Sanctuary */
  .text-zone {{
    position: absolute;
    left: 78px;
    right: 78px;
    top: 1545px;
    bottom: 690px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    z-index: 10;
  }}

  .eyebrow-wrap {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 18px;
    margin-bottom: 52px;
  }}
  .eyebrow-rule {{
    width: 68px;
    height: 1.5px;
    background: linear-gradient(90deg, transparent, {gold});
  }}
  .eyebrow-rule.right {{
    background: linear-gradient(90deg, {gold}, transparent);
  }}
  .eyebrow {{
    font-family: 'Inter', sans-serif;
    font-size: 21px;
    font-weight: 600;
    letter-spacing: 0.25em;
    color: {accent};
    text-transform: uppercase;
    white-space: nowrap;
  }}

  .sanskrit-block {{
    margin-bottom: 50px;
  }}
  .sk-line {{
    font-family: 'Noto Serif Devanagari', 'Tiro Devanagari Sanskrit', serif;
    font-size: {p['sanskrit_size_px']}px;
    font-weight: 600;
    line-height: 1.58;
    color: #3B2012;
    letter-spacing: 0.01em;
    text-shadow: 0 1px 0 rgba(255,255,255,0.65);
    white-space: nowrap;
  }}

  .divider {{
    margin-bottom: 46px;
    display: flex;
    justify-content: center;
  }}

  .translit-block {{
    margin-bottom: 56px;
  }}
  .tr-line {{
    font-family: 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 500;
    line-height: 1.66;
    color: #5E402C;
    letter-spacing: 0.025em;
    white-space: nowrap;
  }}

  .meaning-wrap {{
    max-width: {p['meaning_width_px']}px;
    padding: 26px 40px;
    border-top: 1.5px solid rgba(196, 150, 62, 0.52);
    border-bottom: 1.5px solid rgba(196, 150, 62, 0.52);
    background: transparent;
  }}
  .meaning {{
    font-family: 'Inter', sans-serif;
    font-size: 31px;
    font-weight: 500;
    font-style: italic;
    line-height: 1.52;
    color: {accent};
  }}

  /* Minimal Indoor Branding (clean, subtle, no phone/address/QR) */
  .brand-footer {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 545px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    z-index: 10;
  }}
  .brand-pill {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 9px;
    padding: 6px 20px;
    background: transparent;
  }}
  .brand-pill img {{
    width: 175px;
    height: auto;
    display: block;
    opacity: 0.92;
  }}
  .brand-motto {{
    font-family: 'Inter', sans-serif;
    font-size: 16.5px;
    font-weight: 600;
    letter-spacing: 0.09em;
    color: #5C4938;
    opacity: 0.86;
    white-space: nowrap;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="sanctuary-wash"></div>
    <div class="paper-grain"></div>

    <!-- Watercolor Temple Arch Top -->
    <div class="arch-art-wrap">
      <img src="{art_uri}" alt="{html.escape(p['title'])} arch art"/>
    </div>

    <!-- Crisp Sacred Om in Crown Halo -->
    <div class="om-halo"></div>
    <div class="om-symbol">ॐ</div>

    <!-- Bottom Watercolor Floral Garden Strip -->
    <div class="garden-wrap">
      <img src="{garden_uri}" alt="botanical garden border"/>
    </div>

    <!-- Sacred Mantra Typography -->
    <div class="text-zone">
      <div class="eyebrow-wrap">
        <span class="eyebrow-rule"></span>
        <span class="eyebrow">{html.escape(p['eyebrow'])}</span>
        <span class="eyebrow-rule right"></span>
      </div>

      <div class="sanskrit-block">
        {sanskrit_html}
      </div>

      <div class="divider">
        {lotus_divider_svg(gold, accent_soft)}
      </div>

      <div class="translit-block">
        {translit_html}
      </div>

      <div class="meaning-wrap">
        <div class="meaning">{p['meaning_html']}</div>
      </div>
    </div>

    <!-- Minimal Indoor School Identity -->
    <div class="brand-footer">
      <div class="brand-pill">
        <img src="{logo_uri}" alt="Hugs and Giggles"/>
        <div class="brand-motto">Play &bull; Learn &bull; Explore &bull; Grow</div>
      </div>
    </div>

    <!-- Delicate Double Antique-Gold Border Frame -->
    <div class="frame-outer"></div>
    <div class="frame-inner"></div>
    <div class="corner c-tl">{corner_ornament_svg(gold, "rotate(0deg)")}</div>
    <div class="corner c-tr">{corner_ornament_svg(gold, "rotate(90deg)")}</div>
    <div class="corner c-bl">{corner_ornament_svg(gold, "rotate(-90deg)")}</div>
    <div class="corner c-br">{corner_ornament_svg(gold, "rotate(180deg)")}</div>
  </div>
</body>
</html>"""


def render_html(browser: Path, html_path: Path, out_png: Path, width: int, height: int, scale: float) -> None:
    cmd = [
        str(browser),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--force-device-scale-factor={scale}",
        f"--window-size={width},{height}",
        "--virtual-time-budget=6500",
        f"--screenshot={out_png}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out_png.exists():
        raise RuntimeError(f"Failed rendering {out_png.name}: {res.stderr}")


def build_wall_mockup(browser: Path, panel_pngs: list[Path], out_path: Path) -> None:
    """Create a realistic 3-panel recessed white frame mockup above lush green turf."""
    uris = [p.as_uri() for p in panel_pngs]
    mockup_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1640px;
    height: 1620px;
    overflow: hidden;
    font-family: 'Inter', sans-serif;
    background: #EFECE6;
  }}
  .scene {{
    position: relative;
    width: 1640px;
    height: 1620px;
    display: flex;
    flex-direction: column;
    background: linear-gradient(180deg, #E8ECEF 0%, #F2F0EB 100%);
  }}
  .top-header {{
    height: 112px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: #FFFFFF;
    border-bottom: 1px solid #E5DFD3;
    gap: 5px;
  }}
  .top-header h1 {{
    font-size: 27px;
    font-weight: 700;
    color: #0D2B6B;
    letter-spacing: -0.01em;
  }}
  .top-header p {{
    font-size: 15.5px;
    color: #6B5B4A;
    font-weight: 500;
  }}
  .wall-area {{
    position: relative;
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-end;
    background: linear-gradient(180deg, #EAECEF 0%, #F1F2F3 72%, #E2E5E7 100%);
  }}
  /* Window sill above panels (like real photo) */
  .window-sill {{
    width: 1300px;
    height: 40px;
    background: linear-gradient(180deg, #FFFFFF 0%, #E7EAEE 65%, #D5DAE0 100%);
    border-top: 2px solid #CFD5DC;
    border-left: 1px solid #D5DAE0;
    border-right: 1px solid #D5DAE0;
    box-shadow: 0 6px 14px rgba(0,0,0,0.08);
    z-index: 4;
  }}
  .panels-frame {{
    width: 1260px;
    height: 1230px;
    background: linear-gradient(180deg, #F6F7F8 0%, #ECEFF2 100%);
    border-left: 30px solid #FFFFFF;
    border-right: 30px solid #FFFFFF;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    padding: 0;
    gap: 0;
    box-shadow: inset 0 6px 18px rgba(0,0,0,0.05);
  }}
  .mullion {{
    width: 52px;
    background: linear-gradient(90deg, #DFE3E7 0%, #FFFFFF 22%, #FFFFFF 78%, #DFE3E7 100%);
    box-shadow: -3px 0 10px rgba(0,0,0,0.06), 3px 0 10px rgba(0,0,0,0.06);
    z-index: 3;
  }}
  .recess {{
    flex: 1;
    padding: 20px 18px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #F4F5F6;
    box-shadow: inset 6px 6px 14px rgba(0,0,0,0.08), inset -4px -4px 10px rgba(255,255,255,0.9);
  }}
  .poster-slot {{
    width: 332px;
    height: 1162px;
    background: #F8F4E9;
    box-shadow: 0 4px 16px rgba(45,30,15,0.14);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .poster-slot img {{
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
  }}
  /* Bottom white frame rail */
  .bottom-rail {{
    width: 1260px;
    height: 26px;
    background: linear-gradient(180deg, #FFFFFF 0%, #E3E7EB 100%);
    box-shadow: 0 4px 12px rgba(0,0,0,0.14);
    z-index: 5;
  }}
  /* Lush artificial green grass turf matching user's photo */
  .turf {{
    width: 100%;
    height: 165px;
    background:
      repeating-linear-gradient(97deg, rgba(25,85,22,0.18) 0px, rgba(25,85,22,0.18) 3px, transparent 3px, transparent 10px),
      repeating-linear-gradient(83deg, rgba(72,148,46,0.20) 0px, rgba(72,148,46,0.20) 2px, transparent 2px, transparent 8px),
      linear-gradient(180deg, #27641F 0%, #347E28 32%, #2B6D21 70%, #1F5217 100%);
    box-shadow: inset 0 10px 24px rgba(0,0,0,0.28);
    position: relative;
  }}
  .turf-label {{
    position: absolute;
    right: 28px;
    bottom: 20px;
    background: rgba(255,255,255,0.88);
    color: #1F4E23;
    font-size: 13px;
    font-weight: 600;
    padding: 6px 14px;
    border-radius: 999px;
    letter-spacing: 0.04em;
  }}
</style>
</head>
<body>
  <div class="scene">
    <div class="top-header">
      <h1>Hugs and Giggles — Spiritual Mantra Triptych (3 &times; 10&times;35 in)</h1>
      <p>Side-by-side white recessed frame mockup above green turf &bull; Preview Only</p>
    </div>
    <div class="wall-area">
      <div class="window-sill"></div>
      <div class="panels-frame">
        <div class="recess"><div class="poster-slot"><img src="{uris[0]}" alt="Panel 1"/></div></div>
        <div class="mullion"></div>
        <div class="recess"><div class="poster-slot"><img src="{uris[1]}" alt="Panel 2"/></div></div>
        <div class="mullion"></div>
        <div class="recess"><div class="poster-slot"><img src="{uris[2]}" alt="Panel 3"/></div></div>
      </div>
      <div class="bottom-rail"></div>
      <div class="turf">
        <div class="turf-label">Green Turf Wall Preview &bull; Matte Lamination Recommended</div>
      </div>
    </div>
  </div>
</body>
</html>"""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(mockup_html)
        tmp_path = Path(f.name)
    try:
        render_html(browser, tmp_path, out_path, 1640, 1620, 1.0)
    finally:
        tmp_path.unlink(missing_ok=True)


def write_gallery_html() -> None:
    cards = ""
    for p in PANELS:
        fn = f"{p['slug']}_PREVIEW_800x2800.png"
        cards += f"""
        <div class="card">
          <a href="previews/{fn}" target="_blank">
            <img src="previews/{fn}" alt="{html.escape(p['title'])}"/>
          </a>
          <div class="meta">
            <b>Panel {p['id']}: {html.escape(p['title'])}</b>
            <span>10 &times; 35 in &bull; Preview 800 &times; 2800 px</span>
          </div>
        </div>"""

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Spiritual Mantra Panels (10×35 in) Previews</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet"/>
<style>
  body {{ font-family: 'Inter', sans-serif; background: #F5F1E8; margin: 0; padding: 36px; color: #2D2218; }}
  h1 {{ margin: 0 0 6px; font-size: 26px; color: #0D2B6B; }}
  .sub {{ margin: 0 0 28px; color: #6B5B4A; font-size: 15px; }}
  .mockup {{ background: #fff; border-radius: 16px; padding: 14px; box-shadow: 0 10px 30px rgba(0,0,0,0.08); margin-bottom: 36px; max-width: 1200px; }}
  .mockup img {{ width: 100%; border-radius: 10px; display: block; }}
  .grid {{ display: grid; grid-template-columns: repeat(3, minmax(220px, 340px)); gap: 28px; align-items: start; }}
  .card {{ background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 8px 24px rgba(0,0,0,0.08); }}
  .card img {{ width: 100%; display: block; }}
  .meta {{ padding: 14px 16px; display: flex; flex-direction: column; gap: 4px; }}
  .meta b {{ font-size: 15px; color: #0D2B6B; }}
  .meta span {{ font-size: 12.5px; color: #7A6955; }}
</style>
</head>
<body>
  <h1>Spiritual Mantra Triptych — 3 Panels (10 &times; 35 in)</h1>
  <p class="sub">Soft Watercolor Temple-Arch Mural &bull; Devanagari + Transliteration + English Meaning &bull; Click any panel to zoom full size</p>
  <div class="mockup">
    <a href="previews/Triptych_Wall_Mockup_Preview.png" target="_blank">
      <img src="previews/Triptych_Wall_Mockup_Preview.png" alt="Wall Mockup"/>
    </a>
  </div>
  <div class="grid">{cards}</div>
</body>
</html>"""
    (BASE_DIR / "OPEN_PREVIEWS.html").write_text(page, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--previews-only", action="store_true")
    parser.add_argument("--full-dpi", type=int, default=0, help="Export final 10x35 in JPGs at given DPI (e.g. 300)")
    args = parser.parse_args()

    browser = find_browser()
    prepare_garden_slices()

    if args.full_dpi > 0:
        scale = (10 * args.full_dpi) / CW
        print(f"Exporting FINAL 10×35 in @ {args.full_dpi} DPI ({int(10*args.full_dpi)}×{int(35*args.full_dpi)} px)...")
        for p in PANELS:
            html_str = build_panel_html(p)
            with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
                f.write(html_str)
                tmp_html = Path(f.name)
            tmp_png = BASE_DIR / f"_tmp_{p['slug']}.png"
            out_jpg = BASE_DIR / f"{p['slug']}_10x35in_{args.full_dpi}DPI.jpg"
            try:
                render_html(browser, tmp_html, tmp_png, CW, CH, scale)
                im = Image.open(tmp_png).convert("RGB")
                im.save(out_jpg, "JPEG", quality=95, dpi=(args.full_dpi, args.full_dpi), optimize=True)
                print(f"Saved: {out_jpg.name} {im.size}")
            finally:
                tmp_html.unlink(missing_ok=True)
                tmp_png.unlink(missing_ok=True)
        return

    PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    rendered_pngs = []
    for p in PANELS:
        html_str = build_panel_html(p)
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
            f.write(html_str)
            tmp_html = Path(f.name)
        out_png = PREVIEWS_DIR / f"{p['slug']}_PREVIEW_800x2800.png"
        try:
            render_html(browser, tmp_html, out_png, CW, CH, 0.8)
            im = Image.open(out_png)
            print(f"Preview saved: {out_png.name} {im.size}")
            rendered_pngs.append(out_png)
        finally:
            tmp_html.unlink(missing_ok=True)

    mockup_path = PREVIEWS_DIR / "Triptych_Wall_Mockup_Preview.png"
    build_wall_mockup(browser, rendered_pngs, mockup_path)
    print(f"Mockup saved: {mockup_path.name}")

    write_gallery_html()
    print(f"Gallery saved: OPEN_PREVIEWS.html")


if __name__ == "__main__":
    main()
