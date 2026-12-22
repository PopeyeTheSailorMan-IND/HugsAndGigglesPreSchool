import base64
import threading
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageFilter
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent
ASSETS_BOARD = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets"
ASSETS_BANNER = WORKSPACE_DIR / "Designing" / "Fascia_Banner_55x9ft" / "assets"
ASSETS_KIT = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets"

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


def clean_mascot_b64(path: Path) -> str:
    """Slightly erode/feather outer alpha edge by 1px to eliminate white fringe on colored bag fabrics."""
    im = Image.open(path).convert("RGBA")
    r, g, b, a = im.split()
    # Soften harsh cutout edge slightly while keeping inner opacity crisp
    eroded = a.filter(ImageFilter.MinFilter(3))
    blended_a = Image.blend(a, eroded, 0.55)
    cleaned = Image.merge("RGBA", (r, g, b, blended_a))
    buf = BytesIO()
    cleaned.save(buf, format="PNG")
    return f"data:image/png;base64,{base64.b64encode(buf.getvalue()).decode('ascii')}"


CONCEPTS = [
    {
        "id": "Option_1_Sky_Blue_Hero",
        "badge": "OPTION 1 • RECOMMENDED",
        "title": "Sky Blue Hero + Yellow Pocket & Grey Trim",
        "subtitle": "Bright, joyful preschool look — Sky Blue main body with Sunny Yellow pocket & practical Grey base/straps",
        "body_top": "#7DD3FC",
        "body_mid": "#0EA5E9",
        "body_dark": "#0284C7",
        "body_stroke": "#0369A1",
        "pocket_top": "#FEF08A",
        "pocket_mid": "#FACC15",
        "pocket_dark": "#EAB308",
        "pocket_stroke": "#CA8A04",
        "grey_light": "#94A3B8",
        "grey_mid": "#64748B",
        "grey_dark": "#475569",
        "grey_deep": "#334155",
        "piping": "#FACC15",
        "zipper_pull": "#F97316",
        "panel_bg": "#FFFFFF",
        "panel_border": "#BAE6FD",
        "motto_bg": "#0D2B6B",
        "motto_text": "#FACC15",
        "swatches": [
            ("Sky Blue Body", "#0EA5E9"),
            ("Sunny Yellow Pocket", "#FACC15"),
            ("Cool Grey Base & Mesh", "#64748B"),
        ],
    },
    {
        "id": "Option_2_Smart_Heather_Grey",
        "badge": "OPTION 2 • DIRT-RESISTANT",
        "title": "Smart Slate Grey + Sky Blue & Yellow",
        "subtitle": "Practical everyday grey body that hides dust & marks, paired with Sky Blue arch & Sunny Yellow pocket",
        "body_top": "#94A3B8",
        "body_mid": "#64748B",
        "body_dark": "#475569",
        "body_stroke": "#334155",
        "pocket_top": "#FEF08A",
        "pocket_mid": "#FACC15",
        "pocket_dark": "#EAB308",
        "pocket_stroke": "#CA8A04",
        "grey_light": "#38BDF8",
        "grey_mid": "#0EA5E9",
        "grey_dark": "#0284C7",
        "grey_deep": "#334155",
        "piping": "#38BDF8",
        "zipper_pull": "#FACC15",
        "panel_bg": "#F8FAFC",
        "panel_border": "#7DD3FC",
        "motto_bg": "#0D2B6B",
        "motto_text": "#FFFFFF",
        "swatches": [
            ("Slate Grey Body", "#64748B"),
            ("Sky Blue Trim & Mesh", "#0EA5E9"),
            ("Sunny Yellow Pocket", "#FACC15"),
        ],
    },
    {
        "id": "Option_3_Sunny_Yellow_Star",
        "badge": "OPTION 3 • HIGH VISIBILITY",
        "title": "Sunny Yellow Star + Sky Blue Pocket & Grey",
        "subtitle": "Stand-out Sunny Yellow body (easy to spot kids in vans/events) with Sky Blue pocket & Grey base",
        "body_top": "#FEF08A",
        "body_mid": "#FACC15",
        "body_dark": "#EAB308",
        "body_stroke": "#CA8A04",
        "pocket_top": "#7DD3FC",
        "pocket_mid": "#38BDF8",
        "pocket_dark": "#0EA5E9",
        "pocket_stroke": "#0284C7",
        "grey_light": "#94A3B8",
        "grey_mid": "#64748B",
        "grey_dark": "#475569",
        "grey_deep": "#334155",
        "piping": "#0EA5E9",
        "zipper_pull": "#0D2B6B",
        "panel_bg": "#FFFFFF",
        "panel_border": "#FDE047",
        "motto_bg": "#0D2B6B",
        "motto_text": "#FACC15",
        "swatches": [
            ("Sunny Yellow Body", "#FACC15"),
            ("Sky Blue Pocket", "#38BDF8"),
            ("Cool Grey Base & Mesh", "#64748B"),
        ],
    },
]


def render_backpack_svg(cfg: dict, uid: str, logo_top: str, sub1: str, sub2: str, boy: str, girl: str) -> str:
    """
    Renders a realistic 3D-shaded preschool backpack SVG + crisp HTML overlay inside SVG foreignObject
    or native SVG layers so every text, logo, address, motto & mascot renders razor-sharp.
    ViewBox: 0 0 560 680
    """
    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 680" width="100%" height="100%" style="overflow:visible;">
      <defs>
        <!-- Subtle woven canvas fabric pattern -->
        <pattern id="weave_{uid}" width="6" height="6" patternUnits="userSpaceOnUse">
          <path d="M 0 3 L 6 3 M 3 0 L 3 6" stroke="#000000" stroke-width="0.45" opacity="0.045"/>
          <path d="M 0 0 L 6 6" stroke="#FFFFFF" stroke-width="0.35" opacity="0.04"/>
        </pattern>
        <!-- Side mesh pattern -->
        <pattern id="mesh_{uid}" width="8" height="8" patternUnits="userSpaceOnUse">
          <path d="M0 4 L4 0 L8 4 L4 8 Z" fill="none" stroke="#0F172A" stroke-width="0.8" opacity="0.22"/>
        </pattern>

        <!-- Main Body 3D Gradient -->
        <radialGradient id="bodyGrad_{uid}" cx="48%" cy="32%" r="65%" fx="45%" fy="25%">
          <stop offset="0%" stop-color="{cfg['body_top']}"/>
          <stop offset="55%" stop-color="{cfg['body_mid']}"/>
          <stop offset="100%" stop-color="{cfg['body_dark']}"/>
        </radialGradient>

        <!-- Front Pocket 3D Gradient -->
        <linearGradient id="pocketGrad_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="{cfg['pocket_top']}"/>
          <stop offset="45%" stop-color="{cfg['pocket_mid']}"/>
          <stop offset="100%" stop-color="{cfg['pocket_dark']}"/>
        </linearGradient>

        <!-- Grey Side/Base Gradient -->
        <linearGradient id="greyGrad_{uid}" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{cfg['grey_light']}"/>
          <stop offset="55%" stop-color="{cfg['grey_mid']}"/>
          <stop offset="100%" stop-color="{cfg['grey_dark']}"/>
        </linearGradient>

        <!-- Base Bumper Gradient -->
        <linearGradient id="baseGrad_{uid}" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="{cfg['grey_dark']}"/>
          <stop offset="100%" stop-color="{cfg['grey_deep']}"/>
        </linearGradient>

        <!-- Strap Gradient -->
        <linearGradient id="strapGrad_{uid}" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#334155"/>
          <stop offset="50%" stop-color="#64748B"/>
          <stop offset="100%" stop-color="#1E293B"/>
        </linearGradient>

        <!-- Shadows -->
        <filter id="dropShadow_{uid}" x="-15%" y="-10%" width="130%" height="130%">
          <feDropShadow dx="0" dy="14" stdDeviation="14" flood-color="#0F172A" flood-opacity="0.18"/>
        </filter>
        <filter id="softShadow_{uid}" x="-20%" y="-20%" width="140%" height="140%">
          <feDropShadow dx="0" dy="4" stdDeviation="5" flood-color="#0F172A" flood-opacity="0.22"/>
        </filter>
        <filter id="mascotGlow_{uid}" x="-15%" y="-15%" width="130%" height="130%">
          <feDropShadow dx="0" dy="3" stdDeviation="3.5" flood-color="#0F172A" flood-opacity="0.25"/>
        </filter>

        <!-- Clip for Front Pocket -->
        <clipPath id="pocketClip_{uid}">
          <path d="M 118 395 C 118 364, 146 348, 280 348 C 414 348, 442 364, 442 395 L 446 575 C 446 604, 422 618, 280 618 C 138 618, 114 604, 114 575 Z"/>
        </clipPath>
        <!-- Clip for Main Bag Silhouette -->
        <clipPath id="bagClip_{uid}">
          <path d="M 112 200 C 112 106, 175 68, 280 68 C 385 68, 448 106, 448 200 L 468 545 C 470 598, 434 624, 280 624 C 126 624, 90 598, 92 545 Z"/>
        </clipPath>
      </defs>

      <!-- Studio Floor Shadow -->
      <ellipse cx="280" cy="642" rx="195" ry="22" fill="#0F172A" opacity="0.14"/>
      <ellipse cx="280" cy="638" rx="145" ry="12" fill="#0F172A" opacity="0.12"/>

      <!-- Padded Shoulder Straps Peeking Behind -->
      <path d="M 135 130 C 90 155, 68 290, 74 475 C 76 515, 95 545, 112 545 L 128 530 C 114 480, 108 300, 140 160 Z"
            fill="url(#strapGrad_{uid})" stroke="#1E293B" stroke-width="2"/>
      <path d="M 425 130 C 470 155, 492 290, 486 475 C 484 515, 465 545, 448 545 L 432 530 C 446 480, 452 300, 420 160 Z"
            fill="url(#strapGrad_{uid})" stroke="#1E293B" stroke-width="2"/>

      <!-- Top Carry Handle Loop -->
      <path d="M 226 84 C 224 30, 336 30, 334 84" fill="none" stroke="#334155" stroke-width="24" stroke-linecap="round"/>
      <path d="M 226 84 C 224 30, 336 30, 334 84" fill="none" stroke="#64748B" stroke-width="16" stroke-linecap="round"/>
      <path d="M 232 78 C 232 38, 328 38, 328 78" fill="none" stroke="#94A3B8" stroke-width="3" stroke-dasharray="5 4" opacity="0.65"/>
      <!-- Handle Stitched Tabs -->
      <rect x="212" y="68" width="30" height="22" rx="6" fill="#334155"/>
      <rect x="318" y="68" width="30" height="22" rx="6" fill="#334155"/>

      <!-- Left & Right Side Water-Bottle Pockets (3D Gusset) -->
      <g filter="url(#softShadow_{uid})">
        <!-- Left Pocket -->
        <path d="M 96 368 C 72 374, 62 408, 62 470 C 62 538, 76 574, 108 584 L 116 370 Z"
              fill="url(#greyGrad_{uid})" stroke="#334155" stroke-width="2"/>
        <path d="M 96 392 C 74 398, 66 424, 66 472 C 66 532, 78 566, 106 576 L 112 392 Z"
              fill="url(#mesh_{uid})"/>
        <!-- Left Elastic Trim -->
        <path d="M 67 398 Q 88 388 108 394" fill="none" stroke="{cfg['piping']}" stroke-width="6" stroke-linecap="round"/>

        <!-- Right Pocket -->
        <path d="M 464 368 C 488 374, 498 408, 498 470 C 498 538, 484 574, 452 584 L 444 370 Z"
              fill="url(#greyGrad_{uid})" stroke="#334155" stroke-width="2"/>
        <path d="M 464 392 C 486 398, 494 424, 494 472 C 494 532, 482 566, 454 576 L 448 392 Z"
              fill="url(#mesh_{uid})"/>
        <!-- Right Elastic Trim -->
        <path d="M 493 398 Q 472 388 452 394" fill="none" stroke="{cfg['piping']}" stroke-width="6" stroke-linecap="round"/>
      </g>

      <!-- MAIN BACKPACK BODY -->
      <g filter="url(#dropShadow_{uid})">
        <path d="M 112 200 C 112 106, 175 68, 280 68 C 385 68, 448 106, 448 200 L 468 545 C 470 598, 434 624, 280 624 C 126 624, 90 598, 92 545 Z"
              fill="url(#bodyGrad_{uid})" stroke="{cfg['body_stroke']}" stroke-width="2.5"/>
      </g>

      <!-- Clipped Interior Shading, Reinforced Base & Seam Piping -->
      <g clip-path="url(#bagClip_{uid})">
        <!-- Fabric Weave Texture -->
        <rect x="80" y="60" width="400" height="580" fill="url(#weave_{uid})"/>

        <!-- Top Gusset Hood Depth Shading -->
        <path d="M 112 162 C 155 110, 405 110, 448 162 L 448 60 L 112 60 Z" fill="#0F172A" opacity="0.14"/>
        <!-- Main Zipper Seam Line -->
        <path d="M 122 152 C 170 104, 390 104, 438 152" fill="none" stroke="#1E293B" stroke-width="6" stroke-linecap="round"/>
        <path d="M 122 152 C 170 104, 390 104, 438 152" fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="4 3"/>

        <!-- Side Rim 3D Highlight & Shadow -->
        <path d="M 112 200 L 92 545" fill="none" stroke="#FFFFFF" stroke-width="10" opacity="0.18"/>
        <path d="M 448 200 L 468 545" fill="none" stroke="#0F172A" stroke-width="14" opacity="0.16"/>

        <!-- Reinforced Bottom Base Panel (Grey) -->
        <path d="M 80 562 Q 280 578 480 562 L 480 635 L 80 635 Z" fill="url(#baseGrad_{uid})"/>
        <path d="M 85 564 Q 280 580 475 564" fill="none" stroke="#94A3B8" stroke-width="2" stroke-dasharray="6 4" opacity="0.7"/>

        <!-- Decorative Arch Piping on Upper Body -->
        <path d="M 128 196 C 145 130, 415 130, 432 196" fill="none" stroke="{cfg['piping']}" stroke-width="4.5" opacity="0.9"/>
      </g>

      <!-- Main Zipper Pulls (Top Left & Right) -->
      <g filter="url(#softShadow_{uid})">
        <rect x="130" y="128" width="13" height="22" rx="4.5" transform="rotate(-32 136 139)" fill="{cfg['zipper_pull']}" stroke="#FFFFFF" stroke-width="1.5"/>
        <rect x="417" y="128" width="13" height="22" rx="4.5" transform="rotate(32 423 139)" fill="{cfg['zipper_pull']}" stroke="#FFFFFF" stroke-width="1.5"/>
      </g>

      <!-- UPPER BRAND PANEL: LOGO + PHONE + ADDRESS BELOW LOGO -->
      <g filter="url(#softShadow_{uid})">
        <rect x="128" y="164" width="304" height="168" rx="26" fill="{cfg['panel_bg']}" stroke="{cfg['panel_border']}" stroke-width="3.5"/>
      </g>
      <!-- Subtle Inner Stitching on Upper Brand Panel -->
      <rect x="134" y="170" width="292" height="156" rx="21" fill="none" stroke="#CBD5E1" stroke-width="1.2" stroke-dasharray="4 4"/>

      <!-- Logo + Phone & Address directly below Logo -->
      <foreignObject x="136" y="168" width="288" height="160">
        <div xmlns="http://www.w3.org/1999/xhtml" style="width:288px;height:160px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:'Inter',sans-serif;text-align:center;padding:4px 8px;">
          <!-- Official Logo without (R) -->
          <img src="{logo_top}" style="width:176px;height:auto;display:block;margin-bottom:2px;"/>
          <img src="{sub1}" style="width:132px;height:auto;display:block;margin-bottom:2px;"/>
          <img src="{sub2}" style="width:140px;height:auto;display:block;margin-bottom:5px;"/>

          <!-- Phone & Address directly below Logo -->
          <div style="width:100%;border-top:1.5px solid #E2E8F0;padding-top:4px;display:flex;flex-direction:column;align-items:center;gap:1.5px;">
            <div style="font-size:11.5px;font-weight:900;color:#0D2B6B;letter-spacing:0.2px;line-height:1.15;">
              📞 +91 85117 41151
            </div>
            <div style="font-size:7.6px;font-weight:700;color:#334155;line-height:1.22;max-width:268px;">
              Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate,<br/>Kasindra, Ahmedabad – 382210
            </div>
          </div>
        </div>
      </foreignObject>

      <!-- FRONT LOWER ZIPPER POCKET (MASCOTS + MOTTO) -->
      <g filter="url(#softShadow_{uid})">
        <!-- Pocket Outer Piping Rim -->
        <path d="M 114 396 C 114 360, 144 342, 280 342 C 416 342, 446 360, 446 396 L 450 578 C 450 610, 424 622, 280 622 C 136 622, 110 610, 110 578 Z"
              fill="{cfg['piping']}" stroke="{cfg['pocket_stroke']}" stroke-width="2"/>
        <!-- Pocket Main Face -->
        <path d="M 118 395 C 118 364, 146 348, 280 348 C 414 348, 442 364, 442 395 L 446 575 C 446 604, 422 618, 280 618 C 138 618, 114 604, 114 575 Z"
              fill="url(#pocketGrad_{uid})"/>
      </g>

      <g clip-path="url(#pocketClip_{uid})">
        <rect x="110" y="340" width="340" height="290" fill="url(#weave_{uid})"/>
        <!-- Pocket Top Highlight -->
        <path d="M 118 395 C 118 364, 146 348, 280 348 C 414 348, 442 364, 442 395" fill="none" stroke="#FFFFFF" stroke-width="5" opacity="0.45"/>
        <!-- Pocket Inner Stitching -->
        <path d="M 124 398 C 124 370, 150 355, 280 355 C 410 355, 436 370, 436 398 L 440 572 C 440 598, 418 611, 280 611 C 142 611, 120 598, 120 572 Z"
              fill="none" stroke="#0F172A" stroke-width="1.5" stroke-dasharray="5 4" opacity="0.28"/>

        <!-- Soft Cloud/Sunburst Glow Behind Mascots -->
        <ellipse cx="280" cy="466" rx="135" ry="96" fill="#FFFFFF" opacity="0.32"/>

        <!-- Front Pocket Zipper Seam & Pull -->
        <path d="M 128 380 C 165 352, 395 352, 432 380" fill="none" stroke="#1E293B" stroke-width="4.5" opacity="0.85"/>
        <path d="M 128 380 C 165 352, 395 352, 432 380" fill="none" stroke="#CBD5E1" stroke-width="1.5" stroke-dasharray="4 3"/>
      </g>

      <!-- Front Pocket Zipper Pull -->
      <g filter="url(#softShadow_{uid})">
        <rect x="273" y="346" width="14" height="24" rx="5" fill="{cfg['zipper_pull']}" stroke="#FFFFFF" stroke-width="1.5"/>
      </g>

      <!-- BOTH MASCOTS + MOTTO ON FRONT POCKET -->
      <g filter="url(#mascotGlow_{uid})">
        <image href="{boy}" x="132" y="380" width="148" height="168" preserveAspectRatio="xMidYMid meet"/>
        <image href="{girl}" x="280" y="380" width="148" height="168" preserveAspectRatio="xMidYMid meet"/>
      </g>

      <!-- Motto Pill Banner at Bottom of Front Pocket -->
      <foreignObject x="128" y="550" width="304" height="46">
        <div xmlns="http://www.w3.org/1999/xhtml" style="width:304px;height:46px;display:flex;align-items:center;justify-content:center;font-family:'Inter',sans-serif;">
          <div style="background:{cfg['motto_bg']};color:{cfg['motto_text']};padding:7px 18px;border-radius:999px;font-size:12.5px;font-weight:900;letter-spacing:0.6px;box-shadow:0 4px 10px rgba(15,23,42,0.22);border:2px solid #FFFFFF;white-space:nowrap;">
            Play • Learn • Explore • Grow
          </div>
        </div>
      </foreignObject>
    </svg>
    """


def build_comparison_html(logo_top: str, sub1: str, sub2: str, boy: str, girl: str) -> str:
    cards_html = []
    for idx, cfg in enumerate(CONCEPTS, 1):
        bag_svg = render_backpack_svg(cfg, f"cmp_{idx}", logo_top, sub1, sub2, boy, girl)
        swatches_html = "".join(
            f'<div class="swatch"><span class="dot" style="background:{hx};"></span><span>{lbl}</span></div>'
            for lbl, hx in cfg["swatches"]
        )
        cards_html.append(
            f"""
            <div class="card">
              <div class="card-top">
                <span class="opt-badge">{cfg['badge']}</span>
                <h2>{cfg['title']}</h2>
                <p>{cfg['subtitle']}</p>
              </div>
              <div class="bag-stage">
                {bag_svg}
              </div>
              <div class="swatch-row">
                {swatches_html}
              </div>
            </div>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — School Bag Design Concepts</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1920px;
    height: 1180px;
    font-family: 'Inter', sans-serif;
    background: linear-gradient(145deg, #F0F9FF 0%, #FEFCE8 52%, #F1F5F9 100%);
    color: #0F172A;
    padding: 36px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #FFFFFF;
    border-radius: 22px;
    padding: 18px 30px;
    box-shadow: 0 8px 28px rgba(13, 43, 107, 0.08);
    border: 2px solid #E2E8F0;
  }}
  .header-left {{
    display: flex;
    align-items: center;
    gap: 20px;
  }}
  .header-logo {{
    height: 58px;
    width: auto;
  }}
  .title-block h1 {{
    font-size: 25px;
    font-weight: 900;
    color: #0D2B6B;
    letter-spacing: -0.4px;
    white-space: nowrap;
  }}
  .title-block p {{
    font-size: 14.5px;
    font-weight: 600;
    color: #475569;
    margin-top: 3px;
  }}
  .checklist-pills {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }}
  .pill {{
    background: #F8FAFC;
    border: 1.5px solid #CBD5E1;
    color: #0D2B6B;
    font-size: 12.5px;
    font-weight: 800;
    padding: 8px 14px;
    border-radius: 999px;
  }}
  .pill.accent {{
    background: #FEF9C3;
    border-color: #FACC15;
    color: #0D2B6B;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 28px;
    flex: 1;
    margin: 22px 0;
  }}
  .card {{
    background: #FFFFFF;
    border-radius: 26px;
    padding: 22px 22px 18px;
    box-shadow: 0 12px 32px rgba(15, 23, 42, 0.08);
    border: 2px solid #E2E8F0;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .card-top {{
    text-align: center;
  }}
  .opt-badge {{
    display: inline-block;
    background: #0D2B6B;
    color: #FACC15;
    font-size: 11px;
    font-weight: 900;
    letter-spacing: 0.7px;
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 8px;
  }}
  .card-top h2 {{
    font-size: 19px;
    font-weight: 900;
    color: #0F172A;
  }}
  .card-top p {{
    font-size: 12.5px;
    font-weight: 500;
    color: #475569;
    margin-top: 4px;
    line-height: 1.35;
    min-height: 34px;
  }}
  .bag-stage {{
    height: 675px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 4px 0;
  }}
  .swatch-row {{
    display: flex;
    justify-content: center;
    gap: 12px;
    flex-wrap: wrap;
    padding-top: 10px;
    border-top: 1.5px solid #F1F5F9;
  }}
  .swatch {{
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11.5px;
    font-weight: 700;
    color: #334155;
    background: #F8FAFC;
    padding: 5px 10px;
    border-radius: 999px;
    border: 1px solid #E2E8F0;
  }}
  .dot {{
    width: 12px;
    height: 12px;
    border-radius: 50%;
    border: 1px solid rgba(0,0,0,0.18);
    display: inline-block;
  }}
  .footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #0D2B6B;
    color: #FFFFFF;
    padding: 13px 28px;
    border-radius: 16px;
    font-size: 13px;
    font-weight: 600;
  }}
  .footer strong {{ color: #FACC15; }}
</style>
</head>
<body>
  <div class="header">
    <div class="header-left">
      <img src="{logo_top}" class="header-logo"/>
      <div class="title-block">
        <h1>School Bag Concept Designs — Yellow • Sky Blue • Grey</h1>
        <p>Visual concept sheet for your review — showing exact placement of Logo, Phone &amp; Address, Both Mascots &amp; Motto</p>
      </div>
    </div>
    <div class="checklist-pills">
      <span class="pill accent">✓ Colors: Yellow, Sky Blue &amp; Grey</span>
      <span class="pill">✓ Logo + Phone &amp; Address Below</span>
      <span class="pill">✓ Both Boy &amp; Girl Mascots</span>
      <span class="pill">✓ Play • Learn • Explore • Grow</span>
    </div>
  </div>

  <div class="grid">
    {"".join(cards_html)}
  </div>

  <div class="footer">
    <div><strong>Hugs and Giggles</strong> — Pre-Primary School &amp; Day Care Facility • Hall 2, 2nd Floor, Parthvi Prime, Opp. Kasindra Gate, Kasindra, Ahmedabad – 382210</div>
    <div><strong>Call / WhatsApp:</strong> +91 85117 41151 &nbsp;|&nbsp; Concept Preview (For Understanding)</div>
  </div>
</body>
</html>"""


def build_single_html(cfg: dict, logo_top: str, sub1: str, sub2: str, boy: str, girl: str) -> str:
    bag_svg = render_backpack_svg(cfg, f"single_{cfg['id']}", logo_top, sub1, sub2, boy, girl)
    swatches_html = "".join(
        f'<div class="swatch"><span class="dot" style="background:{hx};"></span><span>{lbl}</span></div>'
        for lbl, hx in cfg["swatches"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{cfg['title']}</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1100px;
    height: 1320px;
    font-family: 'Inter', sans-serif;
    background: radial-gradient(circle at 50% 45%, #FFFFFF 0%, #F0F9FF 60%, #E2E8F0 100%);
    padding: 36px 44px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
  }}
  .top {{
    text-align: center;
    width: 100%;
    background: #FFFFFF;
    padding: 20px 28px;
    border-radius: 22px;
    box-shadow: 0 8px 24px rgba(13,43,107,0.08);
    border: 2px solid #E2E8F0;
  }}
  .badge {{
    display: inline-block;
    background: #0D2B6B;
    color: #FACC15;
    font-size: 12px;
    font-weight: 900;
    letter-spacing: 0.8px;
    padding: 6px 16px;
    border-radius: 999px;
    margin-bottom: 8px;
  }}
  h1 {{ font-size: 28px; font-weight: 900; color: #0D2B6B; }}
  p {{ font-size: 14px; font-weight: 600; color: #475569; margin-top: 5px; }}
  .stage {{
    width: 760px;
    height: 920px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .bottom {{
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #FFFFFF;
    padding: 16px 26px;
    border-radius: 18px;
    border: 2px solid #E2E8F0;
    box-shadow: 0 6px 18px rgba(15,23,42,0.06);
  }}
  .swatches {{ display: flex; gap: 12px; }}
  .swatch {{
    display: flex; align-items: center; gap: 8px;
    font-size: 13px; font-weight: 700; color: #1E293B;
    background: #F8FAFC; padding: 7px 14px; border-radius: 999px; border: 1.5px solid #CBD5E1;
  }}
  .dot {{ width: 14px; height: 14px; border-radius: 50%; border: 1px solid rgba(0,0,0,0.2); }}
  .note {{ font-size: 12.5px; font-weight: 700; color: #0D2B6B; }}
</style>
</head>
<body>
  <div class="top">
    <span class="badge">{cfg['badge']}</span>
    <h1>{cfg['title']}</h1>
    <p>{cfg['subtitle']}</p>
  </div>

  <div class="stage">
    {bag_svg}
  </div>

  <div class="bottom">
    <div class="swatches">{swatches_html}</div>
    <div class="note">Hugs and Giggles • +91 85117 41151</div>
  </div>
</body>
</html>"""


def build_selected_hero_html(cfg: dict, logo_top: str, sub1: str, sub2: str, boy: str, girl: str) -> str:
    """Clean, full-frame studio product photo of the selected Option 1 school bag (no comparison labels)."""
    bag_svg = render_backpack_svg(cfg, f"hero_{cfg['id']}", logo_top, sub1, sub2, boy, girl)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Hugs and Giggles — Selected School Bag</title>
{FONTS_LINK}
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
  body {{
    width: 1000px;
    height: 1200px;
    font-family: 'Inter', sans-serif;
    background: radial-gradient(circle at 50% 44%, #FFFFFF 0%, #F0F9FF 58%, #E2E8F0 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 28px 30px 18px;
  }}
  .hero-stage {{
    width: 940px;
    height: 1140px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
</style>
</head>
<body>
  <div class="hero-stage">
    {bag_svg}
  </div>
</body>
</html>"""


def wait_for_fonts(driver) -> None:
    driver.execute_async_script(
        """
        const cb = arguments[arguments.length - 1];
        Promise.race([
          document.fonts.ready,
          new Promise(res => setTimeout(res, 4000))
        ]).then(() => setTimeout(cb, 450));
        """
    )


def capture_png(driver, port: int, html_name: str, out_png: Path, w: int, h: int, scale: int = 2) -> None:
    driver.execute_cdp_cmd(
        "Emulation.setDeviceMetricsOverride",
        {"width": w, "height": h, "deviceScaleFactor": scale, "mobile": False},
    )
    driver.get(f"http://127.0.0.1:{port}/{html_name}")
    wait_for_fonts(driver)
    shot = driver.execute_cdp_cmd(
        "Page.captureScreenshot",
        {"format": "png", "fromSurface": True, "clip": {"x": 0, "y": 0, "width": w, "height": h, "scale": 1}},
    )
    out_png.write_bytes(base64.b64decode(shot["data"]))


def main() -> None:
    logo_top = b64_uri(ASSETS_BOARD / "logo_top_noR.png")
    sub1 = b64_uri(ASSETS_BANNER / "logo_sub1.png")
    sub2 = b64_uri(ASSETS_BANNER / "logo_sub2.png")
    boy = clean_mascot_b64(ASSETS_KIT / "orig_boy_clean.png")
    girl = clean_mascot_b64(ASSETS_KIT / "orig_girl_clean.png")

    tmp_files = []
    cmp_html_path = BASE_DIR / "_tmp_bag_cmp.html"
    cmp_html_path.write_text(build_comparison_html(logo_top, sub1, sub2, boy, girl), encoding="utf-8")
    tmp_files.append(cmp_html_path)

    single_jobs = []
    for cfg in CONCEPTS:
        fname = f"_tmp_{cfg['id']}.html"
        p = BASE_DIR / fname
        p.write_text(build_single_html(cfg, logo_top, sub1, sub2, boy, girl), encoding="utf-8")
        tmp_files.append(p)
        single_jobs.append((cfg, fname))

    hero_html_path = BASE_DIR / "_tmp_selected_hero.html"
    hero_html_path.write_text(build_selected_hero_html(CONCEPTS[0], logo_top, sub1, sub2, boy, girl), encoding="utf-8")
    tmp_files.append(hero_html_path)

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

    generated_pngs = []
    try:
        cmp_png = BASE_DIR / "Hugs_and_Giggles_School_Bag_Concepts_Comparison.png"
        capture_png(driver, port, cmp_html_path.name, cmp_png, 1920, 1180, scale=2)
        generated_pngs.append(cmp_png)
        print("Saved:", cmp_png.name, Image.open(cmp_png).size)

        for cfg, fname in single_jobs:
            out_png = BASE_DIR / f"Hugs_and_Giggles_Bag_{cfg['id']}.png"
            capture_png(driver, port, fname, out_png, 1100, 1320, scale=2)
            generated_pngs.append(out_png)
            print("Saved:", out_png.name, Image.open(out_png).size)

        # Full-size high-resolution standalone shareable photo of Selected Option 1 (3000 x 3600 px)
        hero_png = BASE_DIR / "Hugs_and_Giggles_Selected_School_Bag_HD.png"
        capture_png(driver, port, hero_html_path.name, hero_png, 1000, 1200, scale=3)
        im_hero = Image.open(hero_png)
        im_hero.save(hero_png, "PNG", optimize=True, dpi=(300, 300))
        print("Saved:", hero_png.name, im_hero.size)

        # Build a clean multi-page PDF booklet for easy viewing / sharing on WhatsApp
        pdf_out = BASE_DIR / "Hugs_and_Giggles_School_Bag_Concepts.pdf"
        pil_pages = [Image.open(p).convert("RGB") for p in generated_pngs]
        pil_pages[0].save(pdf_out, "PDF", resolution=150.0, save_all=True, append_images=pil_pages[1:])
        print("Saved:", pdf_out.name, pdf_out.stat().st_size, "bytes")
    finally:
        driver.quit()
        server.shutdown()
        for p in tmp_files:
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
