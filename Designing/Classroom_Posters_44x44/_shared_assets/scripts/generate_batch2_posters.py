"""Generate 11 unique Creative V2 classroom posters (44x44 in) for Nursery, Junior KG & Senior KG.

Modes:
  python generate_batch2_posters.py preview [ids...]   -> fast 1200x1200 PNG previews in scratch
  python generate_batch2_posters.py export  [ids...]   -> ONLY 13,200x13,200 px @ 300 DPI JPGs in class folders (no PDF!)

Rules locked (19 Dec 2026):
  - English-only (except explicitly requested Hindi Swar/Varnmala)
  - ZERO class names, ZERO age labels anywhere on posters
  - Minimal transparent H&G logo (without ®) + motto footer only
  - Creative mural / art-print worlds (NO ordinary rounded card grids!)
"""
import base64
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent.parent        # Designing/Classroom_Posters_44x44
WORKSPACE_DIR = ROOT_DIR.parent.parent     # Workspace root
ITEMS_DIR = ROOT_DIR / "_shared_assets" / "items"
BG_DIR = ROOT_DIR / "_shared_assets" / "mural_bgs"
SCRATCH_PREV = Path(r"C:\Users\Dell\.gemini\antigravity\brain\0bf97a1b-e99f-40d0-8599-7d803d188fcb\scratch\batch2_previews")
SCRATCH_PREV.mkdir(parents=True, exist_ok=True)

LOGO_NO_R = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"

NAVY = "#0D2B6B"
ORANGE = "#F97316"
YELLOW = "#FACC15"
GREEN = "#16A34A"
SKY = "#0EA5E9"
PURPLE = "#8B5CF6"
PINK = "#EC4899"
RED = "#EF4444"
TEAL = "#14B8A6"

_CACHE = {}


def uri(path: Path) -> str:
    k = str(path)
    if k not in _CACHE:
        data = path.read_bytes()
        mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
        _CACHE[k] = f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"
    return _CACHE[k]


def item(stem: str) -> str:
    return uri(ITEMS_DIR / f"{stem}.png")


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800;900&family=Noto+Sans+Devanagari:wght@600;700;800;900&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1200px; height: 1200px; overflow: hidden;
  font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
.hi { font-family: 'Noto Sans Devanagari', 'Nirmala UI', 'Mangal', sans-serif; }
.canvas { position: relative; width: 1200px; height: 1200px; overflow: hidden; }
.mini-logo { position: absolute; top: 22px; left: 28px; z-index: 40; }
.mini-logo img { height: 44px; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(255,255,255,0.85)); }
.mini-footer {
  position: absolute; bottom: 14px; left: 34px; right: 34px; z-index: 40;
  display: flex; align-items: center; justify-content: space-between;
  font-size: 13px; font-weight: 800; letter-spacing: 0.03em;
}
.sticker {
  filter: drop-shadow(0 0 2px #fff) drop-shadow(0 0 2px #fff) drop-shadow(0 6px 10px rgba(13,43,107,0.16));
}
.sticker-soft { filter: drop-shadow(0 5px 10px rgba(13,43,107,0.15)); }
"""


def html_wrap(title: str, body: str, extra_css: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<style>{BASE_CSS}{extra_css}</style>
</head>
<body><div class="canvas">{body}</div></body>
</html>"""


# ===========================================================================
# 1. NURSERY: Patterns & Mountain Tracing Mural
# ===========================================================================
def build_n1_patterns() -> tuple[list[tuple[str, str]], str]:
    extra_css = """
    .canvas { background: #E6F3FF; }
    .bg { position: absolute; inset: 0; width: 1200px; height: 1200px; object-fit: cover; z-index: 0; }
    .ov { position: absolute; inset: 0; z-index: 6; }
    .hdr { position: absolute; top: 22px; left: 0; right: 0; text-align: center; z-index: 20; }
    .title { font-size: 58px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 rgba(255,255,255,0.92); }
    .sub { display: inline-block; margin-top: 7px; background: rgba(255,255,255,0.9); color: #EA580C; font-size: 14px; font-weight: 800; letter-spacing: 0.14em; padding: 5px 16px; border-radius: 999px; text-transform: uppercase; }
    .lbl { position: absolute; z-index: 20; background: rgba(255,255,255,0.93); border-radius: 999px; padding: 4px 14px; font-size: 15px; font-weight: 900; box-shadow: 0 3px 9px rgba(13,43,107,0.12); display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
    .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    .ico { position: absolute; z-index: 15; object-fit: contain; }
    """
    body = f"""
    <img class="bg" src="{uri(BG_DIR / 'bg_patterns.jpg')}" alt="Sky Mural"/>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Patterns &amp; Mountains</div>
      <div class="sub">Start at Every Green Dot &amp; Trace the Lines!</div>
    </div>
    <svg class="ov" viewBox="0 0 1200 1200">
      <defs>
        <marker id="mB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#0284C7"/></marker>
        <marker id="mO" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#EA580C"/></marker>
        <marker id="mG" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#16A34A"/></marker>
        <marker id="mP" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#7C3AED"/></marker>
        <marker id="mR" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#E11D48"/></marker>
        <marker id="mK" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#DB2777"/></marker>
        <marker id="mA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#D97706"/></marker>
        <marker id="mT" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto"><path d="M1,1 L9,5 L1,9 z" fill="#0D9488"/></marker>
      </defs>

      <!-- 1. Standing & Sleeping -->
      <line x1="80" y1="215" x2="80" y2="338" stroke="#0284C7" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mB)"/>
      <line x1="138" y1="215" x2="138" y2="338" stroke="#0284C7" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mB)"/>
      <circle cx="80" cy="215" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="138" cy="215" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <line x1="258" y1="224" x2="606" y2="224" stroke="#EA580C" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mO)"/>
      <line x1="258" y1="286" x2="606" y2="286" stroke="#EA580C" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mO)"/>
      <circle cx="258" cy="224" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="258" cy="286" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 2. Slanting Lines (/ and \) -->
      <line x1="696" y1="322" x2="778" y2="206" stroke="#16A34A" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mG)"/>
      <line x1="766" y1="322" x2="848" y2="206" stroke="#16A34A" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mG)"/>
      <line x1="874" y1="206" x2="956" y2="322" stroke="#16A34A" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mG)"/>
      <line x1="944" y1="206" x2="1026" y2="322" stroke="#16A34A" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#mG)"/>
      <circle cx="696" cy="322" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="766" cy="322" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="874" cy="206" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="944" cy="206" r="9" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 3. Castle / Square Battlement Pattern -->
      <polyline points="72,516 72,418 156,418 156,516 240,516 240,418 324,418 324,516 408,516 408,418 492,418 492,516"
                fill="none" stroke="#7C3AED" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="4 16" marker-end="url(#mP)"/>
      <circle cx="72" cy="516" r="9.5" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 4. Looping Ribbon Pattern (e loops!) -->
      <path d="M582,508 C610,410 668,410 652,478 C638,528 706,528 726,458 C752,380 806,396 784,478 C768,528 842,528 866,458 C892,382 948,396 926,478 C912,526 992,526 1020,462 C1046,404 1094,412 1106,466"
            fill="none" stroke="#DB2777" stroke-width="7.5" stroke-linecap="round" stroke-dasharray="4 16" marker-end="url(#mK)"/>
      <circle cx="582" cy="508" r="9.5" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 5. HERO: BIG MOUNTAIN PEAKS (Explicit Nursery Syllabus Feature!) -->
      <polygon points="90,825 225,620 360,825" fill="#FFFFFF" opacity="0.26"/>
      <polygon points="360,825 505,585 650,825" fill="#FFFFFF" opacity="0.30"/>
      <polygon points="650,825 795,620 940,825" fill="#FFFFFF" opacity="0.26"/>
      <polygon points="940,825 1045,655 1135,825" fill="#FFFFFF" opacity="0.22"/>
      <!-- Snow caps -->
      <polygon points="225,620 185,680 212,670 225,688 238,670 265,680" fill="#FFFFFF" opacity="0.88"/>
      <polygon points="505,585 458,660 488,648 505,672 522,648 552,660" fill="#FFFFFF" opacity="0.92"/>
      <polygon points="795,620 755,680 782,670 795,688 808,670 835,680" fill="#FFFFFF" opacity="0.88"/>
      <polyline points="82,828 225,618 360,828 505,584 650,828 795,618 940,828 1045,654 1126,808"
                fill="none" stroke="#E11D48" stroke-width="9.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="5 18" marker-end="url(#mR)"/>
      <circle cx="82" cy="828" r="11" fill="#16A34A" stroke="#fff" stroke-width="3.5"/>

      <!-- 6. Bumps / Hump Curve Pattern -->
      <path d="M84,964 C132,870 202,870 250,964 C298,870 368,870 416,964 C464,870 534,870 582,964"
            fill="none" stroke="#D97706" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 16" marker-end="url(#mA)"/>
      <circle cx="84" cy="964" r="9.5" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 7. Ocean Wave Pattern -->
      <path d="M82,1074 Q166,1012 250,1074 T418,1074 T586,1074 T754,1074 T922,1074 T1108,1074"
            fill="none" stroke="#0D9488" stroke-width="9" stroke-linecap="round" stroke-dasharray="5 17" marker-end="url(#mT)"/>
      <circle cx="82" cy="1074" r="10.5" fill="#16A34A" stroke="#fff" stroke-width="3"/>
    </svg>

    <img class="ico sticker" src="{item('az_s_sun')}" style="left:1058px; top:112px; width:96px;"/>
    <img class="ico sticker" src="{item('az_u_umbrella')}" style="left:158px; top:278px; width:76px;"/>
    <img class="ico sticker" src="{item('sh_diamond_kite')}" style="left:1054px; top:216px; width:82px;"/>
    <img class="ico sticker" src="{item('az_f_fish')}" style="left:1038px; top:1090px; width:78px;"/>
    <img class="ico sticker" src="{item('num_7_butterfly')}" style="left:642px; top:888px; width:82px;"/>

    <div class="lbl" style="left:50px; top:166px; color:#0284C7;"><span class="dot" style="background:#0284C7;"></span>Standing</div>
    <div class="lbl" style="left:350px; top:168px; color:#EA580C;"><span class="dot" style="background:#EA580C;"></span>Sleeping</div>
    <div class="lbl" style="left:770px; top:154px; color:#16A34A;"><span class="dot" style="background:#16A34A;"></span>Slanting / &amp; \</div>
    <div class="lbl" style="left:188px; top:534px; color:#7C3AED;"><span class="dot" style="background:#7C3AED;"></span>Castle / Square Pattern</div>
    <div class="lbl" style="left:764px; top:534px; color:#DB2777;"><span class="dot" style="background:#DB2777;"></span>Loop Pattern</div>
    <div class="lbl" style="left:418px; top:838px; color:#E11D48; font-size:17px;"><span class="dot" style="background:#E11D48;"></span>Mountain Pattern (Zig-Zag Peaks)</div>
    <div class="lbl" style="left:238px; top:974px; color:#D97706;"><span class="dot" style="background:#D97706;"></span>Hump / Rainbow Curves</div>
    <div class="lbl" style="left:498px; top:1110px; color:#0D9488;"><span class="dot" style="background:#0D9488;"></span>Ocean Waves</div>

    <div class="mini-footer" style="color:#0F766E;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Nursery", "1_Patterns_and_Mountains_44x44in_300DPI.jpg")], html_wrap("Patterns & Mountains", body, extra_css)


# ===========================================================================
# 2. NURSERY: Numbers 1 to 50 — Winding Rainbow Stepping-Stone Pebbles!
# ===========================================================================
def build_n2_numbers50() -> tuple[list[tuple[str, str]], str]:
    # 5 joyful color-coded rows of 10 numbers in a snake path (1→10, 20←11? No: always left→right for clarity for kids!)
    bands = [
        ("#F59E0B", "#FEF3C7", "#FDE68A", 1),
        ("#F97316", "#FFEDD5", "#FED7AA", 11),
        ("#0EA5E9", "#E0F2FE", "#BAE6FD", 21),
        ("#8B5CF6", "#F3E8FF", "#DDD6FE", 31),
        ("#16A34A", "#DCFCE7", "#BBF7D0", 41),
    ]
    rows_html = []
    for idx, (col, bg_soft, ring, start) in enumerate(bands):
        pebbles = []
        for offset in range(10):
            n = start + offset
            tilt = ((n * 7) % 9) - 4
            dy = -5 if offset % 2 == 0 else 5
            is_ten = (n % 10 == 0)
            extra_cls = "pb-ten" if is_ten else ""
            bg_c = col if is_ten else "#FFFFFF"
            fg_c = "#FFFFFF" if is_ten else NAVY
            bdr_c = "#FFFFFF" if is_ten else col
            pebbles.append(f"""
            <div class="pb {extra_cls}" style="background:{bg_c}; color:{fg_c}; border-color:{bdr_c}; transform:rotate({tilt}deg) translateY({dy}px);">
              {n}
            </div>""")
        rows_html.append(f"""
        <div class="n50-band" style="background:{bg_soft};">
          <div class="n50-row-tag" style="background:{col};">{start}–{start+9}</div>
          <div class="n50-pebbles">{"".join(pebbles)}</div>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 10% 10%, #FEF08A88 0%, transparent 38%),
        radial-gradient(circle at 92% 14%, #BAE6FD88 0%, transparent 40%),
        #FFFDF5;
    }
    .n50-hdr { text-align: center; padding-top: 28px; position: relative; z-index: 10; }
    .n50-title { font-size: 72px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .n50-title span { color: #F97316; }
    .n50-sub { display: inline-block; margin-top: 8px; background: #0D2B6B; color: #FACC15; font-size: 14px; font-weight: 800; letter-spacing: 0.22em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .n50-wrap {
      position: relative; z-index: 10;
      margin: 28px 34px 0 34px;
      display: flex; flex-direction: column; gap: 22px;
    }
    .n50-band {
      position: relative;
      height: 168px;
      border-radius: 999px;
      display: flex; align-items: center;
      padding: 0 28px 0 20px;
      gap: 14px;
      box-shadow: 0 8px 0 rgba(13,43,107,0.05);
    }
    .n50-row-tag {
      width: 82px; height: 82px; flex: 0 0 82px;
      border-radius: 50%;
      color: #FFFFFF;
      font-size: 19px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 5px 0 rgba(13,43,107,0.14);
    }
    .n50-pebbles {
      flex: 1; display: flex; align-items: center; justify-content: space-between;
    }
    .pb {
      width: 86px; height: 86px;
      border-radius: 44% 56% 52% 48% / 50% 44% 56% 50%;
      border: 5px solid;
      display: flex; align-items: center; justify-content: center;
      font-size: 38px; font-weight: 900;
      letter-spacing: -0.03em;
      box-shadow: 0 6px 0 rgba(13,43,107,0.10);
    }
    .pb-ten {
      width: 94px; height: 94px;
      font-size: 40px;
      box-shadow: 0 8px 0 rgba(13,43,107,0.16);
    }
    .deco { position: absolute; z-index: 2; pointer-events: none; }
    """
    body = f"""
    <svg class="deco" width="1200" height="1200" viewBox="0 0 1200 1200">
      <circle cx="1120" cy="70" r="46" fill="#FDE047" opacity="0.45"/>
      <circle cx="240" cy="112" r="10" fill="#FB7185" opacity="0.6"/>
      <circle cx="960" cy="118" r="12" fill="#38BDF8" opacity="0.6"/>
      <path d="M0,1135 Q300,1095 600,1135 T1200,1115 L1200,1200 L0,1200 Z" fill="#DCFCE7" opacity="0.7"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="n50-hdr">
      <div class="n50-title">Numbers <span>1</span> to <span>50</span></div>
      <div class="n50-sub">Count Every Stepping Stone!</div>
    </div>
    <div class="n50-wrap">{"".join(rows_html)}</div>
    <div class="mini-footer" style="color:#166534;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Nursery", "2_Numbers_1_to_50_44x44in_300DPI.jpg")], html_wrap("Numbers 1 to 50", body, extra_css)


# ===========================================================================
# 3. NURSERY: Big & Small Concept — Dramatic Scale Contrast Split Mural!
# ===========================================================================
def build_n3_big_small() -> tuple[list[tuple[str, str]], str]:
    pairs = [
        ("Elephant", "az_e_elephant", "Ladybug", "num_10_ladybug", "#EFF6FF", "#0EA5E9"),
        ("Watermelon", "fr_watermelon", "Strawberry", "fr_strawberry", "#FFF1F2", "#E11D48"),
        ("Van", "az_v_van", "Car", "num_4_car", "#FEFCE8", "#CA8A04"),
        ("Lion", "az_l_lion", "Cat", "az_c_cat", "#FFF7ED", "#EA580C"),
        ("Pineapple", "fr_pineapple", "Grapes", "fr_grapes", "#F5F3FF", "#7C3AED"),
        ("Sun", "num_1_sun", "Star", "num_5_star", "#FFFBEB", "#D97706"),
        ("Rabbit", "az_r_rabbit", "Butterfly", "num_7_butterfly", "#FDF2F8", "#DB2777"),
        ("Umbrella", "az_u_umbrella", "Balloon", "num_3_balloon", "#ECFDF5", "#059669"),
    ]
    blocks = []
    for i, (bl, bs, sl, ss, tint, col) in enumerate(pairs):
        tilt = -2.2 if i % 2 == 0 else 2.2
        blocks.append(f"""
        <div class="bs-pair" style="background:{tint}; transform:rotate({tilt}deg);">
          <div class="bs-side">
            <img class="sticker bs-big" src="{item(bs)}" alt="{bl}"/>
            <div class="bs-tag" style="background:{col};">BIG <small>{bl}</small></div>
          </div>
          <div class="bs-vs" style="color:{col};">vs</div>
          <div class="bs-side bs-side-sm">
            <img class="sticker bs-small" src="{item(ss)}" alt="{sl}"/>
            <div class="bs-tag-sm" style="color:{col}; border-color:{col};">small <small>{sl}</small></div>
          </div>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 18% 10%, #FEF08A66 0%, transparent 40%),
        radial-gradient(circle at 86% 88%, #BBF7D066 0%, transparent 42%),
        #FFFDF6;
    }
    .bs-hdr { text-align: center; padding-top: 26px; position: relative; z-index: 10; }
    .bs-title { font-size: 66px; font-weight: 900; letter-spacing: -0.03em; line-height: 1; display: flex; align-items: baseline; justify-content: center; gap: 16px; }
    .bs-title .w-big { font-size: 80px; color: #0D2B6B; }
    .bs-title .w-amp { font-size: 46px; color: #F97316; }
    .bs-title .w-sm { font-size: 46px; color: #16A34A; }
    .bs-sub { font-size: 15px; font-weight: 800; letter-spacing: 0.22em; color: #64748B; text-transform: uppercase; margin-top: 4px; }
    .bs-grid {
      position: relative; z-index: 10;
      margin: 22px 44px 0 44px;
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 24px 34px;
    }
    .bs-pair {
      height: 222px;
      border-radius: 46px 26px 46px 26px;
      padding: 12px 24px;
      display: flex; align-items: flex-end; justify-content: space-between;
      box-shadow: 0 8px 0 rgba(13,43,107,0.06);
    }
    .bs-side { display: flex; flex-direction: column; align-items: center; justify-content: flex-end; height: 100%; flex: 1; }
    .bs-side-sm { flex: 0.72; }
    .bs-big { max-width: 170px; max-height: 154px; object-fit: contain; margin-bottom: 4px; }
    .bs-small { max-width: 84px; max-height: 80px; object-fit: contain; margin-bottom: 10px; }
    .bs-vs { font-size: 20px; font-weight: 900; font-style: italic; opacity: 0.65; align-self: center; padding: 0 4px; }
    .bs-tag { color: #FFFFFF; font-size: 15px; font-weight: 900; padding: 4px 14px; border-radius: 999px; letter-spacing: 0.04em; }
    .bs-tag small, .bs-tag-sm small { font-weight: 700; opacity: 0.9; font-size: 13px; margin-left: 4px; }
    .bs-tag-sm { background: #FFFFFF; border: 2.5px solid; font-size: 13px; font-weight: 900; padding: 3px 12px; border-radius: 999px; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="bs-hdr">
      <div class="bs-title"><span class="w-big">BIG</span><span class="w-amp">&amp;</span><span class="w-sm">small</span></div>
      <div class="bs-sub">Compare the Sizes All Around Us!</div>
    </div>
    <div class="bs-grid">{"".join(blocks)}</div>
    <div class="mini-footer" style="color:#475569;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Nursery", "3_Big_and_Small_44x44in_300DPI.jpg")], html_wrap("Big & Small", body, extra_css)


# ===========================================================================
# 4. NURSERY: Colours All Around — Artist Paint-Splash Studio Mural!
# ===========================================================================
def splash_svg(color: str, stroke: str = "none") -> str:
    return (
        f'<svg class="sp-svg" viewBox="0 0 320 260">'
        f'<path d="M164,22 C210,14 236,48 264,54 C298,62 314,102 292,138 '
        f'C314,174 286,216 242,216 C224,248 168,252 134,230 '
        f'C88,248 34,224 38,176 C10,144 20,92 64,74 C66,30 118,28 164,22 Z" '
        f'fill="{color}" stroke="{stroke}" stroke-width="5"/>'
        f'<circle cx="292" cy="40" r="11" fill="{color}" stroke="{stroke}" stroke-width="3"/>'
        f'<circle cx="32" cy="212" r="9" fill="{color}" stroke="{stroke}" stroke-width="3"/>'
        f'<circle cx="272" cy="236" r="8" fill="{color}" stroke="{stroke}" stroke-width="3"/>'
        f'</svg>'
    )


def build_n4_colours() -> tuple[list[tuple[str, str]], str]:
    cols = [
        ("RED", "#EF4444", "#FEE2E2", "#FFFFFF", "none", "fr_apple", "vg_tomato"),
        ("YELLOW", "#FACC15", "#FEF9C3", "#78350F", "none", "num_1_sun", "fr_banana"),
        ("BLUE", "#0EA5E9", "#E0F2FE", "#FFFFFF", "none", "az_j_jug", "num_4_car"),
        ("GREEN", "#16A34A", "#DCFCE7", "#FFFFFF", "none", "vg_peas", "az_p_parrot"),
        ("ORANGE", "#F97316", "#FFEDD5", "#FFFFFF", "none", "fr_orange", "vg_carrot"),
        ("PURPLE", "#8B5CF6", "#EDE9FE", "#FFFFFF", "none", "fr_grapes", "vg_brinjal"),
        ("PINK", "#EC4899", "#FCE7F3", "#FFFFFF", "none", "num_8_cupcake", "num_6_flower"),
        ("BROWN", "#92400E", "#FEF3C7", "#FFFFFF", "none", "vg_potato", "fr_chikoo"),
        ("WHITE", "#FFFFFF", "#F1F5F9", "#0D2B6B", "#94A3B8", "az_r_rabbit", "vg_cauliflower"),
    ]
    nodes = []
    for i, (name, sp_col, _soft, text_c, stroke, s1, s2) in enumerate(cols):
        tilt = [-4, 3, -2, 3.5, -3, 2.5, -2.5, 4, -3][i]
        nodes.append(f"""
        <div class="cl-cell" style="transform:rotate({tilt}deg);">
          {splash_svg(sp_col, stroke)}
          <div class="cl-pics">
            <img class="sticker cl-img" src="{item(s1)}" alt="{name} 1"/>
            <img class="sticker cl-img" src="{item(s2)}" alt="{name} 2"/>
          </div>
          <div class="cl-name" style="color:{text_c}; {'text-shadow:none;' if name in ('YELLOW','WHITE') else 'text-shadow:0 3px 6px rgba(0,0,0,0.22);'}">{name}</div>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 8% 12%, #FEE2E266 0%, transparent 32%),
        radial-gradient(circle at 92% 16%, #E0F2FE66 0%, transparent 32%),
        radial-gradient(circle at 12% 88%, #DCFCE766 0%, transparent 32%),
        radial-gradient(circle at 90% 88%, #F3E8FF66 0%, transparent 32%),
        #FCF9F2;
    }
    .cl-hdr { text-align: center; padding-top: 26px; position: relative; z-index: 10; }
    .cl-title { font-size: 68px; font-weight: 900; letter-spacing: -0.03em; line-height: 1; }
    .cl-sub { font-size: 15px; font-weight: 800; letter-spacing: 0.24em; color: #475569; text-transform: uppercase; margin-top: 6px; }
    .cl-grid {
      position: relative; z-index: 10;
      margin: 22px 44px 0 44px;
      display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px 26px;
    }
    .cl-cell {
      position: relative;
      height: 294px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .sp-svg { position: absolute; inset: 0; width: 100%; height: 100%; z-index: 0; filter: drop-shadow(0 8px 14px rgba(13,43,107,0.10)); }
    .cl-pics { position: relative; z-index: 2; display: flex; align-items: center; justify-content: center; gap: 10px; margin-top: -12px; }
    .cl-img { width: 126px; height: 118px; object-fit: contain; }
    .cl-name { position: relative; z-index: 3; font-size: 32px; font-weight: 900; letter-spacing: 0.05em; margin-top: 4px; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="cl-hdr">
      <div class="cl-title">
        <span style="color:#EF4444;">C</span><span style="color:#F97316;">o</span><span style="color:#EAB308;">l</span><span style="color:#16A34A;">o</span><span style="color:#0EA5E9;">u</span><span style="color:#8B5CF6;">r</span><span style="color:#EC4899;">s</span>
        <span style="color:#0D2B6B;"> All Around</span>
      </div>
      <div class="cl-sub">Spot Every Bright Colour!</div>
    </div>
    <div class="cl-grid">{"".join(nodes)}</div>
    <div class="mini-footer" style="color:#475569;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Nursery", "4_Colours_All_Around_44x44in_300DPI.jpg")], html_wrap("Colours All Around", body, extra_css)


# ===========================================================================
# 5. SHARED (Nursery & Jr. KG): A to Z & a to z Combined — Vowel Star Mural!
# ===========================================================================
def build_n5_alpha_combined() -> tuple[list[tuple[str, str]], str]:
    vowels = set("AEIOU")
    palette = ["#EF4444", "#F97316", "#D97706", "#16A34A", "#0EA5E9", "#8B5CF6", "#EC4899", "#0D2B6B"]
    letters = []
    for idx in range(26):
        ch = chr(65 + idx)
        lo = chr(97 + idx)
        col = palette[idx % len(palette)]
        is_v = ch in vowels
        tilt = ((idx * 5) % 9) - 4
        bg = "#FEF08A" if is_v else "#FFFFFF"
        bdr = "#F59E0B" if is_v else col
        star = '<span class="v-star">★</span>' if is_v else ""
        letters.append(f"""
        <div class="ac-tile {'ac-vowel' if is_v else ''}" style="background:{bg}; border-color:{bdr}; transform:rotate({tilt}deg);">
          {star}
          <span class="ac-up" style="color:{col};">{ch}</span>
          <span class="ac-lo" style="color:{col}CC;">{lo}</span>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 16%, #FEF08A77 0%, transparent 42%),
        radial-gradient(circle at 88% 12%, #BAE6FD77 0%, transparent 42%),
        linear-gradient(180deg, #FFFDF5 0%, #F0F9FF 82%, #DCFCE7 100%);
    }
    .ac-hdr { text-align: center; padding-top: 28px; position: relative; z-index: 10; }
    .ac-title { font-size: 68px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .ac-title span { color: #F97316; }
    .ac-legend { display: inline-flex; align-items: center; gap: 10px; margin-top: 10px; background: #FEF3C7; border: 2.5px solid #F59E0B; color: #92400E; padding: 6px 20px; border-radius: 999px; font-size: 16px; font-weight: 800; }
    .ac-grid {
      position: relative; z-index: 10;
      margin: 28px 46px 0 46px;
      display: flex; flex-wrap: wrap; justify-content: center; gap: 22px 20px;
    }
    .ac-tile {
      position: relative;
      width: 164px; height: 152px;
      border-radius: 34px 20px 34px 20px;
      border: 5.5px solid;
      display: flex; align-items: baseline; justify-content: center; gap: 8px;
      padding-top: 26px;
      box-shadow: 0 8px 0 rgba(13,43,107,0.08);
    }
    .ac-vowel { box-shadow: 0 8px 0 rgba(245,158,11,0.28); }
    .v-star { position: absolute; top: -14px; right: -10px; font-size: 28px; color: #F59E0B; text-shadow: 0 2px 0 #FFFFFF; }
    .ac-up { font-size: 74px; font-weight: 900; line-height: 1; }
    .ac-lo { font-size: 56px; font-weight: 800; line-height: 1; }
    .ac-bottom {
      position: absolute; bottom: 26px; left: 66px; right: 66px; z-index: 12;
      display: flex; justify-content: space-between; align-items: flex-end;
    }
    .ac-mascot { height: 220px; object-fit: contain; filter: drop-shadow(0 10px 16px rgba(13,43,107,0.14)); }
    .ac-vowel-strip {
      background: #FFFFFF; border: 4px solid #FACC15; border-radius: 999px;
      padding: 12px 30px; margin-bottom: 34px;
      display: flex; align-items: center; gap: 14px;
      box-shadow: 0 8px 0 rgba(245,158,11,0.18);
    }
    .ac-vowel-strip .lbl { font-size: 16px; font-weight: 900; color: #B45309; letter-spacing: 0.1em; }
    .ac-vowel-strip b { font-size: 32px; font-weight: 900; color: #0D2B6B; letter-spacing: 0.14em; }
    """
    body = f"""
    <svg style="position:absolute;inset:0;z-index:0;" viewBox="0 0 1200 1200">
      <path d="M0,1010 Q320,945 640,1005 T1200,985 L1200,1200 L0,1200 Z" fill="#BBF7D0"/>
      <path d="M0,1075 Q360,1030 720,1085 T1200,1055 L1200,1200 L0,1200 Z" fill="#86EFAC" opacity="0.7"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="ac-hdr">
      <div class="ac-title">Capital <span>&amp;</span> Small Letters</div>
      <div class="ac-legend">★ Yellow Star Cards = Vowels (A, E, I, O, U)</div>
    </div>
    <div class="ac-grid">{"".join(letters)}</div>
    <div class="ac-bottom">
      <img class="ac-mascot" src="{uri(BOY_PNG)}" alt="Boy"/>
      <div class="ac-vowel-strip"><span class="lbl">VOWELS:</span><b>A E I O U</b></div>
      <img class="ac-mascot" src="{uri(GIRL_PNG)}" alt="Girl"/>
    </div>
    <div class="mini-footer" style="color:#14532D;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [
        ("Nursery", "5_Alphabet_Aa_to_Zz_44x44in_300DPI.jpg"),
        ("Junior_KG", "1_Alphabet_Aa_to_Zz_44x44in_300DPI.jpg"),
    ], html_wrap("Capital & Small Letters", body, extra_css)


# ===========================================================================
# 6. SENIOR KG: Multiplication Tables 2, 3, 4, 5 — Studio Ribbon Mural!
# ===========================================================================
def build_s1_tables() -> tuple[list[tuple[str, str]], str]:
    configs = [
        (2, "#F43F5E", "#FFF1F2", -1.4),
        (3, "#0EA5E9", "#F0F9FF", 1.3),
        (4, "#16A34A", "#F0FDF4", 1.2),
        (5, "#8B5CF6", "#F5F3FF", -1.3),
    ]
    panels = []
    for num, col, soft, tilt in configs:
        rows = "".join(
            f'<div class="tb-row"><span>{num} × {m}</span><span class="tb-eq">=</span><b style="color:{col};">{num*m}</b></div>'
            for m in range(1, 11)
        )
        panels.append(f"""
        <div class="tb-panel" style="background:{soft}; border-color:{col}; transform:rotate({tilt}deg);">
          <div class="tb-head" style="background:{col};">Table of {num}</div>
          <div class="tb-body">{rows}</div>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 14%, #FDE04755 0%, transparent 36%),
        radial-gradient(circle at 90% 88%, #BAE6FD66 0%, transparent 36%),
        #FFFDF6;
    }
    .tb-hdr { text-align: center; padding-top: 26px; position: relative; z-index: 10; }
    .tb-title { font-size: 68px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .tb-title span { color: #F97316; }
    .tb-sub { font-size: 16px; font-weight: 800; letter-spacing: 0.24em; color: #64748B; text-transform: uppercase; margin-top: 6px; }
    .tb-grid {
      position: relative; z-index: 10;
      margin: 20px 58px 0 58px;
      display: grid; grid-template-columns: repeat(2, 1fr); gap: 26px 42px;
    }
    .tb-panel {
      border-radius: 30px;
      border: 4.5px solid;
      overflow: hidden;
      box-shadow: 0 8px 0 rgba(13,43,107,0.08);
    }
    .tb-head {
      color: #FFFFFF;
      font-size: 26px; font-weight: 900;
      text-align: center;
      padding: 9px 0;
      letter-spacing: 0.02em;
    }
    .tb-body {
      padding: 8px 30px 10px 30px;
      display: flex; flex-direction: column; gap: 1px;
    }
    .tb-row {
      display: flex; align-items: center; justify-content: space-between;
      font-size: 23px; font-weight: 800; color: #0D2B6B;
      border-bottom: 1.5px dashed rgba(13,43,107,0.12);
      padding: 2px 6px;
      line-height: 1.32;
    }
    .tb-row:last-child { border-bottom: none; }
    .tb-eq { color: #94A3B8; font-weight: 900; }
    .tb-row b { font-size: 26px; font-weight: 900; width: 58px; text-align: right; }
    """
    body = f"""
    <svg style="position:absolute;inset:0;z-index:0;" viewBox="0 0 1200 1200">
      <text x="1080" y="108" font-size="76" font-weight="900" fill="#FDE047" opacity="0.55">×</text>
      <text x="58" y="1140" font-size="64" font-weight="900" fill="#BAE6FD" opacity="0.7">=</text>
      <text x="1110" y="610" font-size="52" font-weight="900" fill="#FBCFE8" opacity="0.7">+</text>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="tb-hdr">
      <div class="tb-title">Times <span>Tables</span></div>
      <div class="tb-sub">Read, Chant &amp; Master 2 • 3 • 4 • 5</div>
    </div>
    <div class="tb-grid">{"".join(panels)}</div>
    <div class="mini-footer" style="color:#475569;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Senior_KG", "1_Tables_2_3_4_5_44x44in_300DPI.jpg")], html_wrap("Times Tables 2-5", body, extra_css)


# ===========================================================================
# 7. SENIOR KG: Hindi Varnmala (Swar & Vyanjan — NO objects as requested!)
# ===========================================================================
def build_s2_varnmala() -> tuple[list[tuple[str, str]], str]:
    swar = ["अ", "आ", "इ", "ई", "उ", "ऊ", "ऋ", "ए", "ऐ", "ओ", "औ", "अं", "अः"]
    v_rows = [
        (["क", "ख", "ग", "घ", "ङ"], "#0EA5E9", "#E0F2FE"),
        (["च", "छ", "ज", "झ", "ञ"], "#16A34A", "#DCFCE7"),
        (["ट", "ठ", "ड", "ढ", "ण"], "#8B5CF6", "#F3E8FF"),
        (["त", "थ", "द", "ध", "न"], "#EC4899", "#FCE7F3"),
        (["प", "फ", "ब", "भ", "म"], "#EA580C", "#FFEDD5"),
        (["य", "र", "ल", "व", "श", "ष", "स", "ह"], "#0D9488", "#CCFBF1"),
        (["क्ष", "त्र", "ज्ञ", "श्र"], "#BE123C", "#FFE4E6"),
    ]
    swar_html = "".join(f'<div class="hv-s hi">{c}</div>' for c in swar)
    v_html = ""
    for chars, col, soft in v_rows:
        small_cls = "hv-v-sm" if len(chars) >= 8 else ""
        chips = "".join(
            f'<div class="hv-v {small_cls} hi" style="color:{col}; border-color:{col}55;">{c}</div>'
            for c in chars
        )
        v_html += f'<div class="hv-row" style="background:{soft};">{chips}</div>'

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 10%, #FDE68A88 0%, transparent 40%),
        radial-gradient(circle at 90% 90%, #FED7AA77 0%, transparent 42%),
        #FFFBF2;
    }
    .hv-frame {
      position: absolute; inset: 22px;
      border-radius: 44px;
      border: 4px solid #F59E0B55;
      pointer-events: none; z-index: 1;
    }
    .hv-hdr { text-align: center; padding-top: 34px; position: relative; z-index: 10; }
    .hv-title { font-size: 62px; font-weight: 900; color: #9A3412; line-height: 1.1; }
    .hv-sub { font-size: 16px; font-weight: 800; letter-spacing: 0.24em; color: #0D2B6B; text-transform: uppercase; margin-top: 2px; }
    .hv-sec {
      position: relative; z-index: 10;
      margin: 18px 48px 0 48px;
    }
    .hv-lbl {
      display: inline-block;
      background: #EA580C; color: #FFFFFF;
      font-size: 20px; font-weight: 800;
      padding: 4px 22px; border-radius: 999px;
      margin-bottom: 10px;
      box-shadow: 0 4px 0 rgba(154,52,18,0.18);
    }
    .hv-swar-band {
      background: #FEF3C7;
      border: 3.5px solid #F59E0B;
      border-radius: 30px;
      padding: 12px 18px;
      display: flex; flex-wrap: nowrap; justify-content: space-between; gap: 6px;
    }
    .hv-s {
      flex: 1; height: 74px;
      background: #FFFFFF; border-radius: 18px;
      display: flex; align-items: center; justify-content: center;
      font-size: 36px; font-weight: 800; color: #B45309;
      box-shadow: 0 4px 0 rgba(217,119,6,0.16);
    }
    .hv-v-wrap { display: flex; flex-direction: column; gap: 11px; margin-top: 6px; }
    .hv-row {
      border-radius: 26px;
      padding: 8px 18px;
      display: flex; justify-content: center; gap: 18px;
    }
    .hv-v {
      width: 114px; height: 76px;
      background: #FFFFFF; border: 3px solid;
      border-radius: 20px;
      display: flex; align-items: center; justify-content: center;
      font-size: 42px; font-weight: 800;
      box-shadow: 0 4px 0 rgba(13,43,107,0.08);
    }
    .hv-v-sm { width: 96px; font-size: 38px; }
    .mini-logo { top: 34px; left: 40px; }
    """
    body = f"""
    <div class="hv-frame"></div>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hv-hdr">
      <div class="hv-title hi">हिन्दी वर्णमाला</div>
      <div class="hv-sub">Swar &amp; Vyanjan</div>
    </div>
    <div class="hv-sec">
      <div class="hv-lbl hi">स्वर (Vowels)</div>
      <div class="hv-swar-band">{swar_html}</div>
    </div>
    <div class="hv-sec" style="margin-top:16px;">
      <div class="hv-lbl hi" style="background:#0D2B6B;">व्यंजन (Consonants)</div>
      <div class="hv-v-wrap">{v_html}</div>
    </div>
    <div class="mini-footer" style="color:#9A3412; bottom:28px;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Senior_KG", "2_Hindi_Varnmala_Swar_Vyanjan_44x44in_300DPI.jpg")], html_wrap("Hindi Varnmala", body, extra_css)


# ===========================================================================
# 8. SENIOR KG: Sight Words — Playful Reading-Cloud Sky Wall Mural!
# ===========================================================================
def build_s3_sight_words() -> tuple[list[tuple[str, str]], str]:
    words = [
        "the", "and", "you", "that", "was", "for", "are", "with",
        "his", "they", "this", "have", "from", "one", "had", "but",
        "not", "what", "all", "were", "when", "your", "can", "said",
        "there", "use", "each", "which", "she", "how", "their", "will",
        "other", "about", "out", "many", "then", "them", "these", "some",
        "her", "would", "make", "like", "him", "into", "time", "has",
        "look", "two", "more", "write", "see", "come",
    ]
    colors = [
        ("#EF4444", "#FEF2F2"), ("#F97316", "#FFF7ED"), ("#D97706", "#FFFBEB"),
        ("#16A34A", "#F0FDF4"), ("#0EA5E9", "#F0F9FF"), ("#8B5CF6", "#F5F3FF"),
        ("#EC4899", "#FDF2F8"), ("#0D9488", "#F0FDFA"),
    ]
    tags = []
    for i, w in enumerate(words):
        fg, bg = colors[i % len(colors)]
        tilt = ((i * 7) % 11) - 5
        sz = 34 if len(w) <= 3 else (30 if len(w) <= 5 else 27)
        tags.append(
            f'<div class="sw-tag" style="background:{bg}; color:{fg}; border-color:{fg}55; '
            f'font-size:{sz}px; transform:rotate({tilt}deg);">{w}</div>'
        )

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 16%, #BAE6FD88 0%, transparent 42%),
        radial-gradient(circle at 88% 12%, #FEF08A88 0%, transparent 42%),
        linear-gradient(180deg, #E8F6FF 0%, #FFFDF8 72%, #DCFCE7 100%);
    }
    .sw-hdr { text-align: center; padding-top: 28px; position: relative; z-index: 10; }
    .sw-title { font-size: 72px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #FFFFFF; }
    .sw-title span { color: #F97316; }
    .sw-sub { display: inline-block; margin-top: 8px; background: #16A34A; color: #FFFFFF; font-size: 15px; font-weight: 800; letter-spacing: 0.2em; padding: 6px 20px; border-radius: 999px; text-transform: uppercase; }
    .sw-wrap {
      position: relative; z-index: 10;
      margin: 28px 46px 0 46px;
      display: flex; flex-wrap: wrap; justify-content: center; align-items: center;
      gap: 20px 22px;
    }
    .sw-tag {
      padding: 12px 28px;
      border-radius: 999px;
      border: 4px solid;
      font-weight: 900;
      letter-spacing: -0.01em;
      box-shadow: 0 7px 0 rgba(13,43,107,0.08);
    }
    """
    body = f"""
    <svg style="position:absolute;inset:0;z-index:0;" viewBox="0 0 1200 1200">
      <path d="M0,1080 Q320,1030 640,1085 T1200,1060 L1200,1200 L0,1200 Z" fill="#BBF7D0" opacity="0.8"/>
      <g fill="#FFFFFF" opacity="0.8">
        <circle cx="960" cy="84" r="44"/><circle cx="1010" cy="76" r="52"/><circle cx="1062" cy="88" r="38"/>
        <circle cx="90" cy="180" r="34"/><circle cx="132" cy="172" r="44"/>
      </g>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="sw-hdr">
      <div class="sw-title">Sight <span>Words</span></div>
      <div class="sw-sub">Read Fast With Your Eyes!</div>
    </div>
    <div class="sw-wrap">{"".join(tags)}</div>
    <div class="mini-footer" style="color:#14532D;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Senior_KG", "3_Sight_Words_44x44in_300DPI.jpg")], html_wrap("Sight Words", body, extra_css)


# ===========================================================================
# 9. SENIOR KG: Body Parts with Spellings — Official Boy Mascot Diagram!
# ===========================================================================
def build_s4_body_parts() -> tuple[list[tuple[str, str]], str]:
    # Official boy mascot centered at left=325, top=250, width=550, height=620 (aspect 324:365)
    # Verified pointer targets relative to 1200x1200 canvas!
    callouts = [
        # Left side: (label, col, box_x, box_y, tx, ty, side)
        ("Hair", "#92400E", 58, 245, 480, 326, "L"),
        ("Eyebrow", "#0284C7", 58, 355, 515, 422, "L"),
        ("Ear", "#EC4899", 58, 465, 444, 526, "L"),
        ("Hand", "#F97316", 58, 575, 392, 578, "L"),
        ("Fingers", "#16A34A", 58, 690, 344, 622, "L"),
        ("Knee", "#8B5CF6", 58, 810, 535, 706, "L"),
        ("Foot", "#0D2B6B", 58, 925, 456, 796, "L"),

        # Right side — cleanly matched anatomical targets with zero overlap
        ("Head", "#D97706", 928, 245, 622, 305, "R"),
        ("Eye", "#2563EB", 928, 348, 650, 426, "R"),
        ("Nose", "#EF4444", 928, 450, 628, 462, "R"),
        ("Cheek", "#EC4899", 928, 552, 678, 484, "R"),
        ("Arm", "#F97316", 928, 654, 770, 520, "R"),
        ("Mouth", "#E11D48", 928, 756, 622, 516, "R"),
        ("Shoulder", "#14B8A6", 928, 858, 706, 560, "R"),
        ("Leg", "#16A34A", 928, 960, 706, 728, "R"),
    ]
    lines_svg = []
    pills_html = []
    for lbl, col, bx, by, tx, ty, side in callouts:
        sx = bx + 214 if side == "L" else bx
        sy = by + 32
        mx = (sx + tx) / 2
        lines_svg.append(
            f'<path d="M{sx},{sy} Q{mx},{sy} {tx},{ty}" fill="none" stroke="{col}" stroke-width="4.5" stroke-dasharray="6 7" stroke-linecap="round"/>'
            f'<circle cx="{tx}" cy="{ty}" r="10" fill="{col}" stroke="#FFFFFF" stroke-width="3.5"/>'
        )
        pills_html.append(
            f'<div class="bp-pill" style="left:{bx}px; top:{by}px; border-color:{col}; color:{col};">{lbl}</div>'
        )

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 50% 48%, #FFFFFF 0%, #E0F2FE 55%, #FEF9E7 100%);
    }
    .bp-hdr { text-align: center; padding-top: 28px; position: relative; z-index: 20; }
    .bp-title { font-size: 68px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .bp-title span { color: #F97316; }
    .bp-sub { display: inline-block; margin-top: 8px; background: #0EA5E9; color: #FFFFFF; font-size: 15px; font-weight: 800; letter-spacing: 0.2em; padding: 6px 20px; border-radius: 999px; text-transform: uppercase; }
    .bp-hero {
      position: absolute; left: 325px; top: 250px; width: 550px; height: 620px;
      object-fit: contain; z-index: 10;
      filter: drop-shadow(0 16px 26px rgba(13,43,107,0.16));
    }
    .bp-halo {
      position: absolute; left: 295px; top: 225px; width: 610px; height: 610px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(254,240,138,0.45) 0%, rgba(186,230,253,0.28) 60%, transparent 74%);
      z-index: 2;
    }
    .bp-lines { position: absolute; inset: 0; z-index: 14; pointer-events: none; }
    .bp-pill {
      position: absolute; z-index: 18;
      width: 214px; height: 64px;
      background: #FFFFFF;
      border: 4.5px solid;
      border-radius: 999px;
      display: flex; align-items: center; justify-content: center;
      font-size: 27px; font-weight: 900;
      box-shadow: 0 7px 0 rgba(13,43,107,0.08);
    }
    """
    body = f"""
    <div class="bp-halo"></div>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="bp-hdr">
      <div class="bp-title">My <span>Body</span> Parts</div>
      <div class="bp-sub">Point, Say &amp; Spell Every Part!</div>
    </div>
    <img class="bp-hero" src="{uri(BOY_PNG)}" alt="Boy Mascot"/>
    <svg class="bp-lines" viewBox="0 0 1200 1200">{"".join(lines_svg)}</svg>
    {"".join(pills_html)}
    <div class="mini-footer" style="color:#475569;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Senior_KG", "4_My_Body_Parts_44x44in_300DPI.jpg")], html_wrap("My Body Parts", body, extra_css)


# ===========================================================================
# 10. SENIOR KG: Solar System Planets — BREATHTAKING Deep-Space Cosmic Mural!
# ===========================================================================
def build_s5_planets() -> tuple[list[tuple[str, str]], str]:
    rng = random.Random(42)
    stars = []
    for _ in range(180):
        x = rng.randint(10, 1190)
        y = rng.randint(10, 1190)
        r = rng.choice([1.1, 1.4, 1.8, 2.2, 2.8])
        op = round(rng.uniform(0.35, 0.98), 2)
        stars.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFFFFF" opacity="{op}"/>')
    # Few 4-point sparkle stars
    for (sx, sy, sz) in [(180, 190, 16), (980, 160, 20), (1090, 320, 14), (260, 960, 18), (940, 990, 16), (540, 200, 12)]:
        stars.append(f'<path d="M{sx},{sy-sz} L{sx+sz*0.24},{sy-sz*0.24} L{sx+sz},{sy} L{sx+sz*0.24},{sy+sz*0.24} L{sx},{sy+sz} L{sx-sz*0.24},{sy+sz*0.24} L{sx-sz},{sy} L{sx-sz*0.24},{sy-sz*0.24} Z" fill="#FEF08A" opacity="0.9"/>')

    # Asteroid belt dots along subtle curve between Mars and Jupiter
    asteroids = []
    for i in range(44):
        t = i / 43.0
        ax = 552 + rng.randint(-12, 12) + math.sin(t * 2.2) * 26
        ay = 260 + t * 620
        ar = rng.uniform(1.6, 3.6)
        asteroids.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="{ar:.1f}" fill="#CBD5E1" opacity="0.48"/>')

    # 8 planets positioned harmoniously along sweeping diagonal cosmos!
    planets = [
        ("Mercury", "1st • Smallest", 216, 480, 24, "radial-gradient(circle at 32% 30%, #E2E8F0, #94A3B8 58%, #475569)"),
        ("Venus", "2nd • Hottest", 308, 632, 38, "radial-gradient(circle at 30% 30%, #FEF3C7, #F59E0B 56%, #B45309)"),
        ("Earth", "3rd • Our Home", 412, 466, 44, "radial-gradient(circle at 30% 30%, #7DD3FC, #0284C7 55%, #1E3A8A)"),
        ("Mars", "4th • Red Planet", 498, 668, 32, "radial-gradient(circle at 30% 30%, #FCA5A5, #DC2626 58%, #7F1D1D)"),
        ("Jupiter", "5th • Largest", 672, 480, 84, "linear-gradient(175deg, #FEF3C7 0%, #D97706 20%, #FDE68A 34%, #B45309 50%, #FCD34D 66%, #92400E 84%, #78350F 100%)"),
        ("Saturn", "6th • Rings!", 846, 678, 64, "linear-gradient(175deg, #FEF9C3 0%, #EAB308 32%, #CA8A04 58%, #A16207 100%)"),
        ("Uranus", "7th • Ice Giant", 986, 456, 44, "radial-gradient(circle at 30% 30%, #E0F2FE, #67E8F9 52%, #0E7490)"),
        ("Neptune", "8th • Farthest", 1096, 648, 42, "radial-gradient(circle at 30% 30%, #93C5FD, #2563EB 55%, #1E3A8A)"),
    ]

    pl_html = []
    for name, sub, cx, cy, r, bg in planets:
        extra = ""
        if name == "Earth":
            extra = (
                '<div style="position:absolute;left:22%;top:24%;width:34%;height:28%;background:#22C55E;border-radius:60% 40% 50% 50%;opacity:0.9;"></div>'
                '<div style="position:absolute;left:50%;top:50%;width:32%;height:26%;background:#16A34A;border-radius:40% 60% 55% 45%;opacity:0.88;"></div>'
                '<div style="position:absolute;left:18%;top:62%;width:42%;height:12%;background:#FFFFFF;border-radius:999px;opacity:0.65;"></div>'
            )
        elif name == "Jupiter":
            extra = '<div style="position:absolute;left:56%;top:56%;width:24%;height:15%;background:#B91C1C;border-radius:50%;border:2px solid #FDE68A88;"></div>'
        ring_html = ""
        if name == "Saturn":
            ring_html = '<div class="saturn-ring"></div>'
        elif name == "Uranus":
            ring_html = '<div class="uranus-ring"></div>'

        pl_html.append(f"""
        <div class="pl-wrap" style="left:{cx-r}px; top:{cy-r}px; width:{r*2}px; height:{r*2}px;">
          {ring_html}
          <div class="pl-ball" style="background:{bg};">{extra}</div>
          <div class="pl-tag" style="top:{r*2 + (24 if name=='Saturn' else 14)}px;">
            <b>{name}</b><span>{sub}</span>
          </div>
        </div>""")

    order_chips = "".join(
        f'<span class="ord-chip">{i+1}. {p[0]}</span>' for i, p in enumerate(planets)
    )

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 8% 54%, rgba(251,146,60,0.42) 0%, transparent 40%),
        radial-gradient(circle at 74% 30%, rgba(139,92,246,0.28) 0%, transparent 42%),
        radial-gradient(circle at 88% 76%, rgba(14,165,233,0.24) 0%, transparent 42%),
        linear-gradient(135deg, #070B24 0%, #0F1A4B 52%, #091233 100%);
    }
    .sp-stars { position: absolute; inset: 0; z-index: 0; }
    .sp-sun {
      position: absolute; left: -176px; top: 318px; width: 320px; height: 500px;
      border-radius: 50%;
      background: radial-gradient(circle at 60% 50%, #FEF9C3 0%, #FACC15 36%, #F97316 70%, #EA580C 100%);
      box-shadow: 0 0 90px 28px rgba(249,115,22,0.55), 0 0 180px 55px rgba(250,204,21,0.28);
      z-index: 4;
    }
    .sun-lbl {
      position: absolute; left: 26px; top: 545px; z-index: 12;
      color: #7C2D12; font-size: 32px; font-weight: 900; letter-spacing: 0.08em;
    }
    .sp-hdr { position: absolute; top: 30px; left: 0; right: 0; text-align: center; z-index: 20; }
    .sp-title { font-size: 70px; font-weight: 900; color: #FFFFFF; letter-spacing: -0.02em; line-height: 1; text-shadow: 0 6px 24px rgba(56,189,248,0.45); }
    .sp-title span { color: #FACC15; }
    .sp-sub { display: inline-block; margin-top: 8px; background: rgba(255,255,255,0.12); border: 1.5px solid rgba(255,255,255,0.28); color: #BAE6FD; font-size: 14px; font-weight: 800; letter-spacing: 0.24em; padding: 6px 22px; border-radius: 999px; text-transform: uppercase; }
    .pl-wrap { position: absolute; z-index: 12; }
    .pl-ball {
      position: relative; width: 100%; height: 100%;
      border-radius: 50%; overflow: hidden;
      box-shadow: inset -12px -10px 22px rgba(0,0,0,0.42), 0 0 28px rgba(255,255,255,0.16);
      z-index: 2;
    }
    .saturn-ring {
      position: absolute; left: -46px; top: 50%; width: calc(100% + 92px); height: 42px;
      margin-top: -21px;
      border-radius: 50%;
      border: 14px solid rgba(253,230,138,0.82);
      border-top-color: rgba(217,119,6,0.42);
      transform: rotate(-16deg);
      z-index: 3;
      pointer-events: none;
      box-shadow: 0 0 0 4px rgba(254,249,199,0.25);
    }
    .uranus-ring {
      position: absolute; left: -18px; top: 50%; width: calc(100% + 36px); height: 18px;
      margin-top: -9px;
      border-radius: 50%;
      border: 4px solid rgba(165,243,252,0.58);
      transform: rotate(74deg);
      z-index: 3;
    }
    .pl-tag {
      position: absolute; left: 50%; transform: translateX(-50%);
      text-align: center; white-space: nowrap;
      color: #FFFFFF;
    }
    .pl-tag b { display: block; font-size: 22px; font-weight: 900; letter-spacing: 0.02em; text-shadow: 0 2px 8px rgba(0,0,0,0.8); }
    .pl-tag span { display: block; font-size: 13px; font-weight: 700; color: #BAE6FD; opacity: 0.92; }
    .ord-bar {
      position: absolute; bottom: 58px; left: 40px; right: 40px; z-index: 20;
      background: rgba(255,255,255,0.09); border: 1.5px solid rgba(255,255,255,0.22);
      border-radius: 999px;
      padding: 12px 24px;
      display: flex; justify-content: space-between; align-items: center;
    }
    .ord-chip { color: #FEF08A; font-size: 15px; font-weight: 800; letter-spacing: 0.02em; }
    .mini-logo img { filter: brightness(1.06) drop-shadow(0 0 12px rgba(255,255,255,0.75)); }
    .mini-logo-pill { background: rgba(255,255,255,0.95); padding: 6px 12px; border-radius: 14px; }
    """
    body = f"""
    <svg class="sp-stars" viewBox="0 0 1200 1200">
      {"".join(stars)}
      <!-- Subtle curved orbit arcs -->
      <ellipse cx="0" cy="568" rx="220" ry="300" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="5 12" opacity="0.18"/>
      <ellipse cx="0" cy="568" rx="340" ry="420" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="5 12" opacity="0.16"/>
      <ellipse cx="0" cy="568" rx="460" ry="520" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="5 12" opacity="0.14"/>
      <ellipse cx="0" cy="568" rx="680" ry="660" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="5 12" opacity="0.12"/>
      <ellipse cx="0" cy="568" rx="880" ry="760" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-dasharray="5 12" opacity="0.10"/>
      {"".join(asteroids)}
    </svg>
    <div class="sp-sun"></div>
    <div class="sun-lbl">SUN</div>
    <div class="mini-logo mini-logo-pill"><img src="{uri(LOGO_NO_R)}" style="height:36px;" alt="H&G"/></div>
    <div class="sp-hdr">
      <div class="sp-title">Our <span>Solar System</span></div>
      <div class="sp-sub">8 Planets Orbiting the Sun</div>
    </div>
    {"".join(pl_html)}
    <div class="ord-bar">{order_chips}</div>
    <div class="mini-footer" style="color:#E2E8F0;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return [("Senior_KG", "5_Our_Solar_System_Planets_44x44in_300DPI.jpg")], html_wrap("Solar System Planets", body, extra_css)


BUILDERS = [
    build_n1_patterns,       # 1
    build_n2_numbers50,      # 2
    build_n3_big_small,      # 3
    build_n4_colours,        # 4
    build_n5_alpha_combined, # 5 (Nursery + Junior_KG!)
    build_s1_tables,         # 6
    build_s2_varnmala,       # 7
    build_s3_sight_words,    # 8
    build_s4_body_parts,     # 9
    build_s5_planets,        # 10
]


def find_browser() -> str:
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Chrome/Edge not found.")


def run_chrome(browser: str, html_path: Path, png_out: Path, dsf: int = 1, timeout_s: int = 150):
    profile = tempfile.mkdtemp(prefix="hg_b2_")
    try:
        if png_out.exists():
            png_out.unlink()
        subprocess.run(
            [
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                f"--user-data-dir={profile}",
                f"--force-device-scale-factor={dsf}",
                "--window-size=1200,1200",
                "--virtual-time-budget=9000",
                f"--screenshot={png_out}",
                html_path.as_uri(),
            ],
            check=True, timeout=timeout_s,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    only = [int(a) for a in sys.argv[2:]] if len(sys.argv) > 2 else None
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_b2_work_"))
    try:
        for idx, fn in enumerate(BUILDERS, start=1):
            if only is not None and idx not in only:
                continue
            targets, html_text = fn()
            html_file = tmp_dir / f"p{idx}.html"
            html_file.write_text(html_text, encoding="utf-8")

            if mode == "preview":
                out_png = SCRATCH_PREV / f"{idx:02d}_{targets[0][1].replace('.jpg', '_PREVIEW.png')}"
                run_chrome(browser, html_file, out_png, dsf=1, timeout_s=90)
                print(f"PREVIEW {idx}/10: {out_png.name}", flush=True)
            else:
                raw_png = tmp_dir / f"raw_{idx}.png"
                run_chrome(browser, html_file, raw_png, dsf=5, timeout_s=180)
                with Image.open(raw_png) as raw:
                    hi = raw.convert("RGB").resize((13200, 13200), Image.Resampling.LANCZOS)
                    for folder, fname in targets:
                        dest = ROOT_DIR / folder / fname
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        hi.save(dest, "JPEG", quality=92, subsampling=0, dpi=(300, 300), optimize=True)
                        mb = dest.stat().st_size / (1024 * 1024)
                        print(f"EXPORT {idx}/10 -> {folder}/{fname} | 13200x13200 @ 300 DPI | {mb:.2f} MB", flush=True)
                if raw_png.exists():
                    raw_png.unlink()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
