"""Generate 6 unique, creative, English-only PREVIEW posters (1200x1200 px)
for classroom walls — NO Gujarati, NO class name, NO age label, minimal H&G logo (no ®).

Wait for founder confirmation before generating 6600x6600 print JPGs and 1:10 PDFs!
"""
import base64
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = BASE_DIR.parent.parent.parent
ITEMS_DIR = BASE_DIR / "assets" / "items"
BG_DIR = BASE_DIR / "assets" / "mural_bgs"
OUT_DIR = BASE_DIR / "V2_Creative_Previews"
BG_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

ARTIFACT_DIR = Path(r"C:\Users\Dell\.gemini\antigravity\brain\0bf97a1b-e99f-40d0-8599-7d803d188fcb")
LOGO_NO_R = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"

MURAL_SOURCES = {
    "bg_patterns.jpg": "preschool_mural_background_1797666136850.jpg",
    "bg_fruits.jpg": "fruits_poster_watercolor_bg_1797666140541.jpg",
    "bg_veg.jpg": "vegetable_garden_mural_bg_1797666140707.jpg",
}
for dst_name, src_name in MURAL_SOURCES.items():
    src = ARTIFACT_DIR / src_name
    dst = BG_DIR / dst_name
    if src.exists() and not dst.exists():
        shutil.copy2(src, dst)

NAVY = "#0D2B6B"
ORANGE = "#F97316"
CORAL = "#F43F5E"
YELLOW = "#FACC15"
AMBER = "#F59E0B"
GREEN = "#16A34A"
SKY = "#0EA5E9"
BLUE = "#2563EB"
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
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@500;600;700;800;900&display=swap');
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 1200px;
  height: 1200px;
  overflow: hidden;
  font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
.canvas {
  position: relative;
  width: 1200px;
  height: 1200px;
  overflow: hidden;
}
.mini-logo {
  position: absolute;
  z-index: 40;
  display: flex;
  align-items: center;
  gap: 8px;
}
.mini-logo img {
  height: 46px;
  width: auto;
  object-fit: contain;
  filter: drop-shadow(0 2px 6px rgba(255,255,255,0.85));
}
.mini-footer {
  position: absolute;
  bottom: 14px;
  left: 34px;
  right: 34px;
  z-index: 40;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
  font-weight: 800;
  letter-spacing: 0.03em;
}
.sticker {
  filter: drop-shadow(0 0 2px #fff) drop-shadow(0 0 2px #fff) drop-shadow(0 6px 10px rgba(13,43,107,0.16));
}
.sticker-soft {
  filter: drop-shadow(0 5px 10px rgba(13,43,107,0.15));
}
"""


def html_wrap(title: str, body: str, extra_css: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>{title}</title>
<style>
{BASE_CSS}
{extra_css}
</style>
</head>
<body>
<div class="canvas">
{body}
</div>
</body>
</html>"""


# ===========================================================================
# 1. ALPHABET WONDERLAND (A to Z) — Bunting Banner + Tilted Die-Cut Stickers
# ===========================================================================
def build_1_alphabet() -> tuple[str, str]:
    items = [
        ("A", "a", "Apple", "az_a_apple", "#EF4444"),
        ("B", "b", "Ball", "az_b_ball", "#0EA5E9"),
        ("C", "c", "Cat", "az_c_cat", "#F97316"),
        ("D", "d", "Dog", "az_d_dog", "#D97706"),
        ("E", "e", "Elephant", "az_e_elephant", "#64748B"),
        ("F", "f", "Fish", "az_f_fish", "#EA580C"),
        ("G", "g", "Grapes", "az_g_grapes", "#8B5CF6"),
        ("H", "h", "Hat", "az_h_hat", "#0284C7"),
        ("I", "i", "Ice Cream", "az_i_icecream", "#EC4899"),
        ("J", "j", "Jug", "az_j_jug", "#2563EB"),
        ("K", "k", "Kite", "az_k_kite", "#14B8A6"),
        ("L", "l", "Lion", "az_l_lion", "#D97706"),
        ("M", "m", "Mango", "az_m_mango", "#EA580C"),
        ("N", "n", "Nest", "az_n_nest", "#92400E"),
        ("O", "o", "Orange", "az_o_orange", "#F97316"),
        ("P", "p", "Parrot", "az_p_parrot", "#16A34A"),
        ("Q", "q", "Queen", "az_q_queen", "#7C3AED"),
        ("R", "r", "Rabbit", "az_r_rabbit", "#DB2777"),
        ("S", "s", "Sun", "az_s_sun", "#EAB308"),
        ("T", "t", "Tiger", "az_t_tiger", "#F97316"),
        ("U", "u", "Umbrella", "az_u_umbrella", "#2563EB"),
        ("V", "v", "Van", "az_v_van", "#CA8A04"),
        ("W", "w", "Watch", "az_w_watch", "#0EA5E9"),
        ("X", "x", "Xylophone", "az_x_xylophone", "#9333EA"),
        ("Y", "y", "Yak", "az_y_yak", "#78350F"),
        ("Z", "z", "Zebra", "az_z_zebra", "#0D2B6B"),
    ]

    # Playful organic tilts & slight vertical wave offsets — zero rigid grid!
    tilts = [-3.2, 2.5, -2.0, 3.0, -2.6, 2.2]
    y_wave = [6, -6, 8, -4, 7, -5]

    rows = []
    for r in range(4):
        row_cards = []
        for c in range(6):
            up, lo, lbl, stem, col = items[r * 6 + c]
            t = tilts[(r + c) % 6]
            dy = y_wave[(r * 2 + c) % 6]
            row_cards.append(f"""
            <div class="ab-item" style="transform: rotate({t}deg) translateY({dy}px);">
              <div class="ab-letter" style="color:{col};">
                {up}<span class="ab-lo">{lo}</span>
              </div>
              <img class="sticker ab-pic" src="{item(stem)}" alt="{lbl}"/>
              <div class="ab-tag" style="background:{col};">{lbl}</div>
            </div>""")
        rows.append(f'<div class="ab-row">{"".join(row_cards)}</div>')

    # Bottom grassy hill row with Boy, Y, Z, Girl!
    last_two = []
    for idx, rot in ((24, -2.6), (25, 2.8)):
        up, lo, lbl, stem, col = items[idx]
        last_two.append(f"""
        <div class="ab-item ab-item-big" style="transform: rotate({rot}deg);">
          <div class="ab-letter" style="color:{col};">
            {up}<span class="ab-lo">{lo}</span>
          </div>
          <img class="sticker ab-pic" src="{item(stem)}" alt="{lbl}"/>
          <div class="ab-tag" style="background:{col};">{lbl}</div>
        </div>""")

    # Rainbow bunting across the top corners!
    bunting_colors = ["#FB7185", "#FACC15", "#38BDF8", "#4ADE80", "#A78BFA", "#FB923C"]
    flags_l = "".join(
        f'<polygon points="{i*52},{22 + i*3} {i*52+46},{26 + i*3} {i*52+23},{76 + i*2}" fill="{bunting_colors[i%6]}" opacity="0.92"/>'
        for i in range(7)
    )
    flags_r = "".join(
        f'<polygon points="{1200-i*52},{22 + i*3} {1200-i*52-46},{26 + i*3} {1200-i*52-23},{76 + i*2}" fill="{bunting_colors[(i+2)%6]}" opacity="0.92"/>'
        for i in range(7)
    )

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 18%, rgba(254,240,138,0.65) 0%, transparent 40%),
        radial-gradient(circle at 88% 14%, rgba(186,230,253,0.65) 0%, transparent 42%),
        linear-gradient(180deg, #E8F6FF 0%, #FFFDF2 45%, #FFF8E1 86%, #DCFCE7 100%);
    }
    .ab-svg-bg { position: absolute; inset: 0; z-index: 0; pointer-events: none; }
    .ab-title-wrap {
      position: relative; z-index: 10;
      text-align: center;
      padding-top: 26px;
      height: 146px;
    }
    .ab-rainbow-title {
      display: inline-flex; align-items: baseline; gap: 10px;
      font-size: 76px; font-weight: 900; letter-spacing: -0.03em; line-height: 1;
      text-shadow: 0 5px 0 #FFFFFF, 0 8px 18px rgba(13,43,107,0.12);
    }
    .ab-subtitle {
      font-size: 18px; font-weight: 800; letter-spacing: 0.24em;
      color: #0D2B6B; margin-top: 6px; text-transform: uppercase;
    }
    .ab-wrap {
      position: relative; z-index: 10;
      padding: 4px 36px 0 36px;
      display: flex; flex-direction: column; gap: 14px;
    }
    .ab-row {
      display: flex; justify-content: space-between; align-items: center;
      gap: 10px;
    }
    .ab-item {
      position: relative;
      width: 176px; height: 188px;
      display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
      padding-bottom: 6px;
    }
    .ab-item-big { width: 196px; height: 196px; }
    .ab-letter {
      position: absolute; top: -4px; left: 4px;
      font-size: 56px; font-weight: 900; line-height: 0.9;
      z-index: 4;
      -webkit-text-stroke: 4px #FFFFFF;
      paint-order: stroke fill;
      filter: drop-shadow(0 4px 6px rgba(13,43,107,0.16));
    }
    .ab-lo { font-size: 38px; font-weight: 800; margin-left: 2px; }
    .ab-pic {
      max-width: 132px; max-height: 122px;
      object-fit: contain;
      z-index: 2;
      margin-bottom: 4px;
    }
    .ab-item-big .ab-pic { max-width: 144px; max-height: 130px; }
    .ab-tag {
      z-index: 5;
      color: #FFFFFF;
      font-size: 16px; font-weight: 800;
      padding: 4px 14px;
      border-radius: 999px;
      box-shadow: 0 3px 0 rgba(13,43,107,0.16);
      letter-spacing: 0.01em;
    }
    .ab-bottom {
      position: absolute; left: 0; right: 0; bottom: 26px;
      z-index: 12;
      display: flex; align-items: flex-end; justify-content: space-between;
      padding: 0 58px;
      height: 220px;
    }
    .ab-mascot {
      height: 214px; object-fit: contain;
      filter: drop-shadow(0 10px 16px rgba(13,43,107,0.16));
    }
    .ab-yz {
      display: flex; gap: 68px; align-items: flex-end; padding-bottom: 18px;
    }
    .mini-logo { top: 82px; left: 32px; }
    .mini-logo img { height: 42px; }
    """

    body = f"""
    <svg class="ab-svg-bg" viewBox="0 0 1200 1200">
      <!-- Soft pastel rainbow peeking behind title -->
      <path d="M230,220 A370,320 0 0,1 970,220" fill="none" stroke="#FDA4AF" stroke-width="26" opacity="0.28"/>
      <path d="M262,220 A338,290 0 0,1 938,220" fill="none" stroke="#FDE047" stroke-width="26" opacity="0.34"/>
      <path d="M294,220 A306,260 0 0,1 906,220" fill="none" stroke="#86EFAC" stroke-width="26" opacity="0.28"/>
      <path d="M326,220 A274,230 0 0,1 874,220" fill="none" stroke="#7DD3FC" stroke-width="26" opacity="0.30"/>
      <!-- Soft clouds left & right -->
      <g fill="#FFFFFF" opacity="0.88">
        <circle cx="80" cy="210" r="46"/><circle cx="130" cy="202" r="54"/><circle cx="182" cy="216" r="40"/>
        <circle cx="1010" cy="196" r="40"/><circle cx="1062" cy="184" r="56"/><circle cx="1116" cy="200" r="44"/>
        <circle cx="96" cy="640" r="38"/><circle cx="140" cy="634" r="44"/><circle cx="184" cy="646" r="32"/>
        <circle cx="1030" cy="610" r="44"/><circle cx="1084" cy="598" r="52"/>
      </g>
      <!-- Top playful pennant bunting -->
      <path d="M0,20 Q200,38 380,44" fill="none" stroke="#94A3B8" stroke-width="3"/>
      <path d="M1200,20 Q1000,38 820,44" fill="none" stroke="#94A3B8" stroke-width="3"/>
      {flags_l}
      {flags_r}
      <!-- Soft rolling meadow hills along bottom -->
      <path d="M0,995 Q280,915 620,975 T1200,955 L1200,1200 L0,1200 Z" fill="#BBF7D0"/>
      <path d="M0,1045 Q360,980 720,1045 T1200,1015 L1200,1200 L0,1200 Z" fill="#86EFAC"/>
      <path d="M0,1115 Q320,1075 640,1120 T1200,1095 L1200,1200 L0,1200 Z" fill="#4ADE80" opacity="0.55"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="ab-title-wrap">
      <div class="ab-rainbow-title">
        <span style="color:#EF4444;">A</span>
        <span style="color:#F97316;">to</span>
        <span style="color:#0EA5E9;">Z</span>
      </div>
      <div class="ab-subtitle">Alphabet Wonderland</div>
    </div>
    <div class="ab-wrap">
      {"".join(rows)}
    </div>
    <div class="ab-bottom">
      <img class="ab-mascot" src="{uri(BOY_PNG)}" alt="Boy"/>
      <div class="ab-yz">{"".join(last_two)}</div>
      <img class="ab-mascot" src="{uri(GIRL_PNG)}" alt="Girl"/>
    </div>
    <div class="mini-footer" style="color:#14532D;">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "1_Alphabet_A_to_Z_Creative_PREVIEW", html_wrap("Alphabet A to Z", body, extra_css)


# ===========================================================================
# 2. NUMBERS 1 TO 10 — Layered Paper-Cut Rolling Hills + Winding Journey Path
# ===========================================================================
def build_2_numbers() -> tuple[str, str]:
    # 10 stations placed organically across a winding S-curve hillside world!
    # (n, word, obj_lbl, stem, color, nx, ny, icons_layout[(dx,dy,sz),...])
    def row_pts(count, cx, cy, gap, sz):
        start = cx - (count - 1) * gap / 2
        return [(start + i * gap, cy, sz) for i in range(count)]

    stations = [
        (1, "One", "Sun", "num_1_sun", "#F59E0B", 118, 222, [(240, 224, 114)]),
        (2, "Two", "Ducks", "num_2_duck", "#F97316", 698, 206, row_pts(2, 875, 224, 92, 84)),
        (3, "Three", "Balloons", "num_3_balloon", "#EF4444", 108, 412, [(212, 396, 82), (288, 372, 86), (364, 404, 82)]),
        (4, "Four", "Cars", "num_4_car", "#0EA5E9", 618, 394, row_pts(4, 895, 418, 86, 78)),
        (5, "Five", "Stars", "num_5_star", "#EAB308", 98, 594, row_pts(5, 344, 598, 70, 68)),
        (6, "Six", "Flowers", "num_6_flower", "#EC4899", 672, 578, row_pts(3, 898, 566, 68, 62) + row_pts(3, 898, 632, 68, 62)),
        (7, "Seven", "Butterflies", "num_7_butterfly", "#8B5CF6", 96, 784, row_pts(4, 336, 768, 72, 64) + row_pts(3, 336, 828, 72, 62)),
        (8, "Eight", "Cupcakes", "num_8_cupcake", "#DB2777", 652, 774, row_pts(4, 898, 760, 68, 60) + row_pts(4, 898, 824, 68, 60)),
        (9, "Nine", "Strawberries", "num_9_strawberry", "#DC2626", 96, 982, row_pts(5, 354, 962, 62, 54) + row_pts(4, 354, 1024, 62, 54)),
        (10, "Ten", "Ladybugs", "num_10_ladybug", "#16A34A", 656, 976, row_pts(5, 922, 958, 64, 54) + row_pts(5, 922, 1020, 64, 54)),
    ]

    nodes = []
    for n, word, obj_lbl, stem, col, nx, ny, pts in stations:
        u = item(stem)
        icons_html = "".join(
            f'<img class="sticker-soft nm-obj" src="{u}" style="left:{x - sz/2:.0f}px; top:{y - sz/2:.0f}px; width:{sz}px; height:{sz}px;"/>'
            for (x, y, sz) in pts
        )
        # Word badge + playful object count tag directly beneath numeral
        nodes.append(f"""
        <div class="nm-badge" style="left:{nx - 62}px; top:{ny - 62}px;">
          <div class="nm-num" style="background:{col};">{n}</div>
          <div class="nm-word" style="color:{col};">{word}</div>
          <div class="nm-sub">{obj_lbl}</div>
        </div>
        {icons_html}
        """)

    extra_css = """
    .canvas { background: #E0F2FE; }
    .nm-bg { position: absolute; inset: 0; z-index: 0; }
    .nm-header {
      position: absolute; top: 22px; left: 0; right: 0;
      text-align: center; z-index: 20;
    }
    .nm-title {
      font-size: 68px; font-weight: 900; color: #0D2B6B;
      letter-spacing: -0.03em; line-height: 1;
      text-shadow: 0 4px 0 #FFFFFF;
    }
    .nm-title span { color: #F97316; }
    .nm-tag {
      display: inline-block; margin-top: 6px;
      background: #0D2B6B; color: #FACC15;
      font-size: 14px; font-weight: 800; letter-spacing: 0.2em;
      padding: 5px 18px; border-radius: 999px;
      text-transform: uppercase;
    }
    .nm-badge {
      position: absolute; z-index: 15;
      width: 124px;
      display: flex; flex-direction: column; align-items: center;
    }
    .nm-num {
      width: 98px; height: 98px;
      border-radius: 30px;
      border: 5px solid #FFFFFF;
      color: #FFFFFF;
      font-size: 56px; font-weight: 900; line-height: 1;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 8px 0 rgba(13,43,107,0.14);
      transform: rotate(-4deg);
    }
    .nm-word {
      margin-top: -10px;
      background: #FFFFFF;
      font-size: 17px; font-weight: 900;
      padding: 3px 14px; border-radius: 999px;
      box-shadow: 0 3px 8px rgba(13,43,107,0.12);
      z-index: 2;
    }
    .nm-sub {
      margin-top: 2px;
      font-size: 12px; font-weight: 800; color: #334155;
      letter-spacing: 0.03em;
    }
    .nm-obj {
      position: absolute; z-index: 14;
      object-fit: contain;
    }
    .mini-logo { top: 24px; left: 28px; }
    """

    body = f"""
    <svg class="nm-bg" viewBox="0 0 1200 1200">
      <!-- Layered paper-cut hills sweeping top to bottom -->
      <rect width="1200" height="1200" fill="#E6F4FE"/>
      <!-- Soft clouds -->
      <g fill="#FFFFFF" opacity="0.82">
        <circle cx="980" cy="70" r="44"/><circle cx="1032" cy="64" r="54"/><circle cx="1090" cy="76" r="42"/>
        <circle cx="480" cy="110" r="32"/><circle cx="520" cy="100" r="42"/><circle cx="562" cy="114" r="30"/>
      </g>
      <path d="M0,275 Q300,220 620,285 T1200,255 L1200,1200 L0,1200 Z" fill="#FFF7D6"/>
      <path d="M0,470 Q360,425 740,485 T1200,455 L1200,1200 L0,1200 Z" fill="#FFE8DC"/>
      <path d="M0,665 Q280,625 650,675 T1200,645 L1200,1200 L0,1200 Z" fill="#F0E8FF"/>
      <path d="M0,865 Q340,825 700,875 T1200,845 L1200,1200 L0,1200 Z" fill="#DCFCE7"/>
      <path d="M0,1080 Q320,1050 640,1095 T1200,1070 L1200,1200 L0,1200 Z" fill="#86EFAC" opacity="0.65"/>
      <!-- Winding playful dashed stepping-stone trail linking 1 to 10 -->
      <path d="M120,222 C440,210 520,206 698,206
               C980,206 1080,310 618,394
               C220,460 100,320 108,412
               C108,520 500,520 672,578
               C920,655 340,560 98,594
               C-40,700 400,720 652,774
               C960,840 300,760 96,784
               C-30,890 420,930 656,976"
            fill="none" stroke="#FFFFFF" stroke-width="12" stroke-linecap="round" stroke-dasharray="6 24" opacity="0.42"/>
      <!-- Divider soft grass tufts between left & right zones -->
      <line x1="590" y1="150" x2="590" y2="1080" stroke="#0D2B6B" stroke-width="2" stroke-dasharray="6 14" opacity="0.08"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="nm-header">
      <div class="nm-title">Count <span>1</span> to <span>10</span></div>
      <div class="nm-tag">Point • Count • Discover</div>
    </div>
    {"".join(nodes)}
    <div class="mini-footer" style="color:#14532D;">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "2_Numbers_1_to_10_Creative_PREVIEW", html_wrap("Count 1 to 10", body, extra_css)


# ===========================================================================
# 3. FUN WITH SHAPES — Modern Matisse / Bauhaus Art Print Collage
# ===========================================================================
def shape_svg(kind: str, fill: str, stroke: str) -> str:
    if kind == "circle":
        return f'<circle cx="90" cy="90" r="74" fill="{fill}" stroke="{stroke}" stroke-width="8"/>'
    if kind == "square":
        return f'<rect x="20" y="20" width="140" height="140" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="8"/>'
    if kind == "triangle":
        return f'<polygon points="90,14 168,158 12,158" fill="{fill}" stroke="{stroke}" stroke-width="8" stroke-linejoin="round"/>'
    if kind == "rectangle":
        return f'<rect x="8" y="38" width="164" height="104" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="8"/>'
    if kind == "oval":
        return f'<ellipse cx="90" cy="90" rx="58" ry="76" fill="{fill}" stroke="{stroke}" stroke-width="8"/>'
    if kind == "star":
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = 76 if i % 2 == 0 else 34
            pts.append(f"{90 + math.cos(a)*r:.1f},{94 + math.sin(a)*r:.1f}")
        return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="8" stroke-linejoin="round"/>'
    if kind == "heart":
        return (
            f'<path d="M90,158 C12,106 10,40 50,28 C70,22 84,36 90,48 '
            f'C96,36 110,22 130,28 C170,40 168,106 90,158 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="8" stroke-linejoin="round"/>'
        )
    return f'<polygon points="90,12 156,90 90,168 24,90" fill="{fill}" stroke="{stroke}" stroke-width="8" stroke-linejoin="round"/>'


def build_3_shapes() -> tuple[str, str]:
    # Asymmetric editorial art-print placement (zero card grid!)
    pairs = [
        # (kind, name, obj_word, stem, fill, stroke, blob_bg, left, top, rot)
        ("circle", "Circle", "Clock", "sh_circle_clock", "#FACC15", "#B45309", "#FEF08A", 56, 198, -3),
        ("square", "Square", "Gift Box", "sh_square_gift", "#FB923C", "#C2410C", "#FED7AA", 626, 174, 2.8),
        ("triangle", "Triangle", "Tent", "sh_triangle_tent", "#F87171", "#B91C1C", "#FECACA", 96, 434, 2.2),
        ("rectangle", "Rectangle", "Envelope", "sh_rect_envelope", "#38BDF8", "#0369A1", "#BAE6FD", 604, 416, -2.5),
        ("oval", "Oval", "Egg", "sh_oval_egg", "#A78BFA", "#6D28D9", "#DDD6FE", 62, 678, -2.2),
        ("star", "Star", "Magic Wand", "sh_star_wand", "#FBBF24", "#B45309", "#FDE68A", 632, 660, 2.6),
        ("heart", "Heart", "Balloon", "sh_heart_balloon", "#F472B6", "#BE185D", "#FBCFE8", 94, 916, 2.0),
        ("diamond", "Diamond", "Kite", "sh_diamond_kite", "#34D399", "#047857", "#A7F3D0", 608, 902, -2.8),
    ]

    blocks = []
    for kind, name, obj_w, stem, fill, stroke, blob, x, y, rot in pairs:
        blocks.append(f"""
        <div class="sh-pair" style="left:{x}px; top:{y}px; transform:rotate({rot}deg);">
          <div class="sh-blob" style="background:{blob};"></div>
          <div class="sh-left">
            <svg width="150" height="150" viewBox="0 0 180 180">{shape_svg(kind, fill, stroke)}</svg>
            <div class="sh-word" style="color:{NAVY};">{name}</div>
          </div>
          <svg class="sh-conn" width="68" height="44" viewBox="0 0 68 44">
            <path d="M4,28 Q34,2 60,22" fill="none" stroke="{stroke}" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="6 8"/>
            <path d="M51,14 L63,23 L49,29" fill="none" stroke="{stroke}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <div class="sh-right">
            <img class="sticker sh-img" src="{item(stem)}" alt="{obj_w}"/>
            <div class="sh-obj-lbl" style="background:{stroke};">{obj_w}</div>
          </div>
        </div>""")

    extra_css = """
    .canvas { background: #FCF8F1; }
    .sh-deco { position: absolute; inset: 0; z-index: 0; pointer-events: none; }
    .sh-header {
      position: absolute; top: 26px; left: 0; right: 0; z-index: 20;
      text-align: center;
    }
    .sh-title {
      display: inline-flex; gap: 10px; align-items: center;
      font-size: 66px; font-weight: 900; letter-spacing: -0.02em;
    }
    .sh-chip {
      display: inline-flex; align-items: center; justify-content: center;
      width: 78px; height: 78px; color: #FFFFFF;
      box-shadow: 0 7px 0 rgba(13,43,107,0.14);
    }
    .sh-sub {
      font-size: 16px; font-weight: 800; letter-spacing: 0.24em;
      color: #475569; margin-top: 8px; text-transform: uppercase;
    }
    .sh-pair {
      position: absolute; z-index: 10;
      width: 500px; height: 210px;
      display: flex; align-items: center; justify-content: space-between;
      padding: 0 18px;
    }
    .sh-blob {
      position: absolute; inset: 18px 8px 18px 8px;
      border-radius: 62% 38% 55% 45% / 48% 58% 42% 52%;
      opacity: 0.52;
      z-index: 0;
    }
    .sh-left, .sh-right {
      position: relative; z-index: 2;
      display: flex; flex-direction: column; align-items: center; gap: 4px;
    }
    .sh-conn { position: relative; z-index: 2; margin-bottom: 24px; }
    .sh-word {
      font-size: 32px; font-weight: 900; letter-spacing: -0.02em;
      line-height: 1;
    }
    .sh-img {
      width: 158px; height: 146px; object-fit: contain;
    }
    .sh-obj-lbl {
      color: #FFFFFF;
      font-size: 16px; font-weight: 800;
      padding: 4px 16px; border-radius: 999px;
      box-shadow: 0 3px 0 rgba(13,43,107,0.12);
    }
    .mini-logo { top: 28px; left: 32px; }
    """

    body = f"""
    <svg class="sh-deco" viewBox="0 0 1200 1200">
      <!-- Subtle playful Matisse confetti cutouts -->
      <circle cx="1135" cy="95" r="95" fill="#FDE047" opacity="0.24"/>
      <rect x="-40" y="340" width="130" height="130" rx="22" fill="#BAE6FD" opacity="0.34" transform="rotate(22 25 405)"/>
      <polygon points="1160,510 1240,650 1080,650" fill="#FBCFE8" opacity="0.34"/>
      <circle cx="40" cy="1160" r="110" fill="#A7F3D0" opacity="0.32"/>
      <circle cx="1150" cy="1140" r="80" fill="#DDD6FE" opacity="0.34"/>
      <!-- Soft vertical art accent dots -->
      <circle cx="598" cy="310" r="9" fill="#F97316" opacity="0.35"/>
      <circle cx="598" cy="560" r="9" fill="#0EA5E9" opacity="0.35"/>
      <circle cx="598" cy="810" r="9" fill="#8B5CF6" opacity="0.35"/>
      <circle cx="598" cy="1050" r="9" fill="#16A34A" opacity="0.35"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="sh-header">
      <div class="sh-title">
        <span class="sh-chip" style="background:#EF4444; border-radius:50%;">S</span>
        <span class="sh-chip" style="background:#F97316; border-radius:18px; transform:rotate(-5deg);">H</span>
        <span class="sh-chip" style="background:#EAB308; border-radius:50% 50% 18px 18px;">A</span>
        <span class="sh-chip" style="background:#16A34A; border-radius:18px; transform:rotate(4deg);">P</span>
        <span class="sh-chip" style="background:#0EA5E9; border-radius:50%;">E</span>
        <span class="sh-chip" style="background:#8B5CF6; border-radius:18px; transform:rotate(-4deg);">S</span>
      </div>
      <div class="sh-sub">All Around Our World</div>
    </div>
    {"".join(blocks)}
    <div class="mini-footer" style="color:#475569;">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "3_Fun_With_Shapes_Creative_PREVIEW", html_wrap("Shapes All Around", body, extra_css)


# ===========================================================================
# 4. PRE-WRITING PATTERNS — Hand-Painted Sky, Hill & Ocean Adventure Mural!
# ===========================================================================
def build_4_patterns() -> tuple[str, str]:
    extra_css = """
    .canvas {
      background: #E6F3FF;
    }
    .pt-bg {
      position: absolute; inset: 0; width: 1200px; height: 1200px;
      object-fit: cover; z-index: 0;
    }
    .pt-overlay { position: absolute; inset: 0; z-index: 5; }
    .pt-header {
      position: absolute; top: 24px; left: 0; right: 0; text-align: center; z-index: 20;
    }
    .pt-title {
      font-size: 62px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1;
      text-shadow: 0 4px 0 rgba(255,255,255,0.92);
    }
    .pt-sub {
      display: inline-block; margin-top: 8px;
      background: rgba(255,255,255,0.88);
      color: #EA580C; font-size: 15px; font-weight: 800; letter-spacing: 0.14em;
      padding: 5px 18px; border-radius: 999px;
      text-transform: uppercase;
      box-shadow: 0 3px 8px rgba(13,43,107,0.08);
    }
    .pt-lbl {
      position: absolute; z-index: 20;
      background: rgba(255,255,255,0.92);
      border-radius: 999px;
      padding: 5px 16px;
      font-size: 16px; font-weight: 900;
      box-shadow: 0 4px 10px rgba(13,43,107,0.12);
      display: inline-flex; align-items: center; gap: 7px;
      white-space: nowrap;
    }
    .pt-dot { width: 11px; height: 11px; border-radius: 50%; display: inline-block; }
    .pt-icon { position: absolute; z-index: 15; object-fit: contain; }
    .mini-logo { top: 22px; left: 26px; }
    """

    body = f"""
    <img class="pt-bg" src="{uri(BG_DIR / 'bg_patterns.jpg')}" alt="Sky Mural"/>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="pt-header">
      <div class="pt-title">Trace &amp; Play Lines</div>
      <div class="pt-sub">Follow the Green Dots with Your Finger!</div>
    </div>

    <!-- REAL STORYBOOK ADVENTURE TRACING OVERLAY -->
    <svg class="pt-overlay" viewBox="0 0 1200 1200">
      <defs>
        <marker id="arB" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#0284C7"/>
        </marker>
        <marker id="arO" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#EA580C"/>
        </marker>
        <marker id="arG" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#16A34A"/>
        </marker>
        <marker id="arP" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#7C3AED"/>
        </marker>
        <marker id="arR" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#E11D48"/>
        </marker>
        <marker id="arK" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#DB2777"/>
        </marker>
        <marker id="arA" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#D97706"/>
        </marker>
        <marker id="arT" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M1,1 L9,5 L1,9 z" fill="#0D9488"/>
        </marker>
      </defs>

      <!-- 1. STANDING LINE: falling rain from left cloud! -->
      <line x1="90" y1="242" x2="90" y2="395" stroke="#0284C7" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arB)"/>
      <line x1="154" y1="242" x2="154" y2="395" stroke="#0284C7" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arB)"/>
      <line x1="218" y1="242" x2="218" y2="395" stroke="#0284C7" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arB)"/>
      <circle cx="90" cy="242" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="154" cy="242" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="218" cy="242" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 2. SLEEPING LINE: breezy sky flight across top! -->
      <line x1="350" y1="230" x2="860" y2="230" stroke="#EA580C" stroke-width="8" stroke-linecap="round" stroke-dasharray="4 18" marker-end="url(#arO)"/>
      <line x1="350" y1="294" x2="860" y2="294" stroke="#EA580C" stroke-width="8" stroke-linecap="round" marker-end="url(#arO)"/>
      <circle cx="350" cy="230" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="350" cy="294" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 3. RIGHT SLANTING LINE: soaring kite string! -->
      <line x1="948" y1="432" x2="1080" y2="262" stroke="#16A34A" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arG)"/>
      <line x1="1018" y1="432" x2="1150" y2="262" stroke="#16A34A" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arG)"/>
      <circle cx="948" cy="432" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="1018" cy="432" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 4. LEFT SLANTING LINE: fun slide swooshing down! -->
      <line x1="305" y1="448" x2="438" y2="612" stroke="#7C3AED" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arP)"/>
      <line x1="382" y1="448" x2="515" y2="612" stroke="#7C3AED" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 18" marker-end="url(#arP)"/>
      <circle cx="305" cy="448" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="382" cy="448" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 5. LEFT & RIGHT CURVES (Butterfly wings / C curves)! -->
      <path d="M126,472 C52,502 52,592 126,620" fill="none" stroke="#DB2777" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#arK)"/>
      <path d="M174,472 C248,502 248,592 174,620" fill="none" stroke="#DB2777" stroke-width="8" stroke-linecap="round" stroke-dasharray="3 16" marker-end="url(#arK)"/>
      <circle cx="126" cy="472" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="174" cy="472" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 6. UP & DOWN CURVES: rainbow hop & happy smile across the sky! -->
      <path d="M582,585 C636,440 760,440 812,580" fill="none" stroke="#D97706" stroke-width="8.5" stroke-linecap="round" stroke-dasharray="4 17" marker-end="url(#arA)"/>
      <path d="M876,476 C930,618 1054,618 1106,480" fill="none" stroke="#D97706" stroke-width="8.5" stroke-linecap="round" stroke-dasharray="4 17" marker-end="url(#arA)"/>
      <circle cx="582" cy="585" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>
      <circle cx="876" cy="476" r="10" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 7. ZIG-ZAG LINE: bouncy mountain peaks across the green hills! -->
      <polyline points="82,866 218,742 354,866 490,742 626,866 762,742 898,866 1034,742 1126,826"
                fill="none" stroke="#E11D48" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="5 18" marker-end="url(#arR)"/>
      <circle cx="82" cy="866" r="11" fill="#16A34A" stroke="#fff" stroke-width="3"/>

      <!-- 8. WAVE LINE: gentle ocean waves along the turquoise sea! -->
      <path d="M74,1048 Q164,974 254,1048 T434,1048 T614,1048 T794,1048 T974,1048 T1128,1048"
            fill="none" stroke="#0D9488" stroke-width="9.5" stroke-linecap="round" stroke-dasharray="5 18" marker-end="url(#arT)"/>
      <circle cx="74" cy="1048" r="11" fill="#16A34A" stroke="#fff" stroke-width="3"/>
    </svg>

    <!-- Cute storybook helper icons matching each path! -->
    <img class="pt-icon sticker" src="{item('az_s_sun')}" style="left:1058px; top:112px; width:96px;"/>
    <img class="pt-icon sticker" src="{item('az_u_umbrella')}" style="left:238px; top:306px; width:80px;"/>
    <img class="pt-icon sticker" src="{item('sh_diamond_kite')}" style="left:1060px; top:188px; width:92px;"/>
    <img class="pt-icon sticker" src="{item('num_7_butterfly')}" style="left:108px; top:522px; width:84px;"/>
    <img class="pt-icon sticker" src="{item('az_f_fish')}" style="left:1032px; top:1076px; width:86px;"/>

    <!-- Floating crisp pill labels -->
    <div class="pt-lbl" style="left:58px; top:182px; color:#0284C7;"><span class="pt-dot" style="background:#0284C7;"></span>1. Standing Line</div>
    <div class="pt-lbl" style="left:510px; top:172px; color:#EA580C;"><span class="pt-dot" style="background:#EA580C;"></span>2. Sleeping Line</div>
    <div class="pt-lbl" style="left:896px; top:456px; color:#16A34A;"><span class="pt-dot" style="background:#16A34A;"></span>3. Right Slant /</div>
    <div class="pt-lbl" style="left:328px; top:626px; color:#7C3AED;"><span class="pt-dot" style="background:#7C3AED;"></span>4. Left Slant \</div>
    <div class="pt-lbl" style="left:46px; top:632px; color:#DB2777;"><span class="pt-dot" style="background:#DB2777;"></span>5. Left &amp; Right Curves</div>
    <div class="pt-lbl" style="left:708px; top:606px; color:#D97706;"><span class="pt-dot" style="background:#D97706;"></span>6. Up &amp; Down Curves</div>
    <div class="pt-lbl" style="left:488px; top:872px; color:#E11D48;"><span class="pt-dot" style="background:#E11D48;"></span>7. Zig-Zag Mountains</div>
    <div class="pt-lbl" style="left:498px; top:1098px; color:#0D9488;"><span class="pt-dot" style="background:#0D9488;"></span>8. Ocean Waves</div>

    <div class="mini-footer" style="color:#0F766E;">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "4_Pre_Writing_Patterns_Creative_PREVIEW", html_wrap("Trace & Play Lines", body, extra_css)


# ===========================================================================
# 5. YUMMY FRUITS — Boutique Botanical Watercolor Art Print (English ONLY!)
# ===========================================================================
def build_5_fruits() -> tuple[str, str]:
    # Organic editorial orchard arrangement on watercolor paper — ZERO grid boxes!
    # (eng, stem, cx, cy, size, tilt, wash_color, label_color)
    fruits = [
        ("Apple", "fr_apple", 215, 290, 212, -5, "#FEE2E2", "#B91C1C"),
        ("Mango", "fr_mango", 590, 272, 210, 6, "#FEF08A", "#B45309"),
        ("Banana", "fr_banana", 965, 286, 224, -4, "#FEF9C3", "#A16207"),

        ("Grapes", "fr_grapes", 185, 558, 218, 4, "#EDE9FE", "#6D28D9"),
        ("Orange", "fr_orange", 472, 540, 198, -3, "#FFEDD5", "#C2410C"),
        ("Watermelon", "fr_watermelon", 765, 554, 232, 5, "#FFE4E6", "#BE123C"),
        ("Strawberry", "fr_strawberry", 1030, 548, 178, -6, "#FCE7F3", "#BE185D"),

        ("Papaya", "fr_papaya", 220, 845, 220, -4, "#FFEDD5", "#C2410C"),
        ("Guava", "fr_guava", 545, 818, 220, 3, "#DCFCE7", "#15803D"),
        ("Pineapple", "fr_pineapple", 848, 822, 228, -5, "#FEF3C7", "#B45309"),
        ("Pomegranate", "fr_pomegranate", 390, 1020, 196, 4, "#FFE4E6", "#9F1239"),
        ("Chikoo", "fr_chikoo", 992, 1022, 184, -3, "#FEF3C7", "#78350F"),
    ]
    # Note: bottom center area keeps balanced spacing — let's adjust last row to 3 clean well-spaced items + 2nd row 4!
    fruits = [
        ("Apple", "fr_apple", 220, 300, 210, -5, "#FEE2E2", "#B91C1C"),
        ("Mango", "fr_mango", 600, 285, 212, 6, "#FEF08A", "#B45309"),
        ("Banana", "fr_banana", 965, 300, 226, -4, "#FEF9C3", "#A16207"),

        ("Grapes", "fr_grapes", 180, 565, 210, 4, "#EDE9FE", "#6D28D9"),
        ("Orange", "fr_orange", 460, 555, 194, -3, "#FFEDD5", "#C2410C"),
        ("Watermelon", "fr_watermelon", 748, 568, 224, 5, "#FFE4E6", "#BE123C"),
        ("Strawberry", "fr_strawberry", 1028, 560, 178, -6, "#FCE7F3", "#BE185D"),

        ("Papaya", "fr_papaya", 222, 838, 216, -4, "#FFEDD5", "#C2410C"),
        ("Guava", "fr_guava", 600, 822, 222, 3, "#DCFCE7", "#15803D"),
        ("Pineapple", "fr_pineapple", 968, 822, 226, -5, "#FEF3C7", "#B45309"),

        ("Pomegranate", "fr_pomegranate", 390, 1030, 198, 3, "#FFE4E6", "#9F1239"),
        ("Chikoo", "fr_chikoo", 806, 1032, 188, -3, "#FEF3C7", "#78350F"),
    ]

    nodes = []
    for eng, stem, cx, cy, sz, tilt, wash, lcol in fruits:
        nodes.append(f"""
        <div class="fr-node" style="left:{cx - 125}px; top:{cy - 125}px;">
          <div class="fr-wash" style="background:radial-gradient(circle, {wash} 0%, transparent 72%);"></div>
          <img class="fr-pic sticker-soft" src="{item(stem)}" style="width:{sz}px; height:{sz*0.86:.0f}px; transform:rotate({tilt}deg);" alt="{eng}"/>
          <div class="fr-lbl" style="color:{lcol}; transform:rotate({-tilt*0.35:.1f}deg);">{eng}</div>
        </div>""")

    extra_css = """
    .canvas { background: #FFFDF7; }
    .fr-bg { position: absolute; inset: 0; width: 1200px; height: 1200px; object-fit: cover; z-index: 0; }
    .fr-header {
      position: absolute; top: 34px; left: 0; right: 0; z-index: 20;
      text-align: center;
    }
    .fr-title {
      font-size: 74px; font-weight: 900; color: #14532D;
      letter-spacing: -0.03em; line-height: 0.96;
      text-shadow: 0 4px 0 #FFFFFF;
    }
    .fr-title span { color: #E11D48; }
    .fr-sub {
      font-size: 16px; font-weight: 800; letter-spacing: 0.28em;
      color: #D97706; margin-top: 8px; text-transform: uppercase;
    }
    .fr-node {
      position: absolute; z-index: 12;
      width: 250px; height: 230px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .fr-wash {
      position: absolute; width: 226px; height: 226px; border-radius: 50%;
      opacity: 0.65; z-index: 0;
    }
    .fr-pic {
      position: relative; z-index: 2; object-fit: contain;
    }
    .fr-lbl {
      position: relative; z-index: 3;
      margin-top: 2px;
      font-size: 24px; font-weight: 900; letter-spacing: -0.01em;
      text-shadow: 0 2px 0 #FFFFFF, 0 0 8px #FFFFFF;
    }
    .mini-logo { top: 28px; left: 34px; }
    """

    body = f"""
    <img class="fr-bg" src="{uri(BG_DIR / 'bg_fruits.jpg')}" alt="Botanical Watercolor"/>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="fr-header">
      <div class="fr-title">Yummy <span>Fruits</span></div>
      <div class="fr-sub">Sweet • Fresh • Nature's Candy</div>
    </div>
    {"".join(nodes)}
    <div class="mini-footer" style="color:#166534;">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "5_Yummy_Fruits_Creative_PREVIEW", html_wrap("Yummy Fruits", body, extra_css)


# ===========================================================================
# 6. HEALTHY VEGETABLES — Garden Cross-Section Mural (Roots in Soil!)
# ===========================================================================
def build_6_vegetables() -> tuple[str, str]:
    # Placed NATURALLY in the real garden world!
    # Upper terrace (morning sky/top vines) -> title + Tomato/Brinjal/Capsicum
    # Rolling green garden hills -> Peas, Cabbage, Cauliflower, Ladyfinger, Cucumber, Spinach
    # Warm brown SOIL CROSS-SECTION BED -> Potato, Carrot, Onion nestled right in the earth!
    veggies = [
        # Upper garden row (along upper hill line)
        ("Tomato", "vg_tomato", 205, 420, 178, -5, "#B91C1C"),
        ("Brinjal", "vg_brinjal", 510, 405, 190, 5, "#6D28D9"),
        ("Capsicum", "vg_capsicum", 845, 412, 200, -4, "#DC2626"),
        ("Green Peas", "vg_peas", 1045, 588, 186, -7, "#15803D"),

        # Lush green meadow terrace
        ("Cabbage", "vg_cabbage", 172, 628, 198, -4, "#166534"),
        ("Cauliflower", "vg_cauliflower", 442, 616, 208, 3, "#0F766E"),
        ("Spinach", "vg_spinach", 726, 618, 198, -3, "#14532D"),
        ("Ladyfinger", "vg_ladyfinger", 336, 800, 198, 4, "#15803D"),
        ("Cucumber", "vg_cucumber", 760, 796, 212, -5, "#047857"),

        # ROOT VEGETABLES NESTLED IN THE WARM BROWN SOIL BED!
        ("Potato", "vg_potato", 242, 1026, 194, -4, "#FFFFFF"),
        ("Carrot", "vg_carrot", 600, 1028, 190, 6, "#FFFFFF"),
        ("Onion", "vg_onion", 954, 1022, 190, -3, "#FFFFFF"),
    ]

    nodes = []
    for eng, stem, cx, cy, sz, tilt, col in veggies:
        is_soil = cy > 920
        lbl_cls = "vg-lbl-soil" if is_soil else "vg-lbl"
        nodes.append(f"""
        <div class="vg-node" style="left:{cx - 120}px; top:{cy - 115}px;">
          <img class="vg-pic sticker" src="{item(stem)}" style="width:{sz}px; height:{sz*0.84:.0f}px; transform:rotate({tilt}deg);" alt="{eng}"/>
          <div class="{lbl_cls}" style="color:{col};">{eng}</div>
        </div>""")

    extra_css = """
    .canvas { background: #FFFDF5; }
    .vg-bg { position: absolute; inset: 0; width: 1200px; height: 1200px; object-fit: cover; z-index: 0; }
    .vg-header {
      position: absolute; top: 58px; left: 0; right: 0; z-index: 20;
      text-align: center;
    }
    .vg-title {
      font-size: 72px; font-weight: 900; color: #14532D;
      letter-spacing: -0.03em; line-height: 0.98;
      text-shadow: 0 5px 0 #FFFFFF;
    }
    .vg-title span { color: #EA580C; }
    .vg-sub {
      display: inline-block; margin-top: 8px;
      background: #16A34A; color: #FFFFFF;
      font-size: 14px; font-weight: 800; letter-spacing: 0.2em;
      padding: 5px 18px; border-radius: 999px;
      text-transform: uppercase;
      box-shadow: 0 4px 10px rgba(20,83,45,0.22);
    }
    .soil-badge {
      position: absolute; top: 896px; left: 50%; transform: translateX(-50%);
      z-index: 22;
      background: #FEF3C7; color: #78350F;
      font-size: 13px; font-weight: 900; letter-spacing: 0.16em;
      padding: 4px 16px; border-radius: 999px;
      border: 2px solid #D97706;
      text-transform: uppercase;
      box-shadow: 0 3px 8px rgba(0,0,0,0.18);
    }
    .vg-node {
      position: absolute; z-index: 15;
      width: 240px; height: 215px;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
    }
    .vg-pic { object-fit: contain; }
    .vg-lbl {
      margin-top: 2px;
      font-size: 21px; font-weight: 900;
      background: rgba(255,255,255,0.92);
      padding: 3px 15px; border-radius: 999px;
      box-shadow: 0 3px 8px rgba(13,43,107,0.14);
    }
    .vg-lbl-soil {
      margin-top: 2px;
      font-size: 22px; font-weight: 900;
      text-shadow: 0 2px 6px rgba(0,0,0,0.55);
      background: rgba(120,53,15,0.72);
      padding: 3px 16px; border-radius: 999px;
      border: 2px solid rgba(254,243,199,0.55);
    }
    .mini-logo { top: 24px; left: 32px; }
    """

    body = f"""
    <img class="vg-bg" src="{uri(BG_DIR / 'bg_veg.jpg')}" alt="Garden Cross Section"/>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="Hugs and Giggles"/></div>
    <div class="vg-header">
      <div class="vg-title">Healthy <span>Vegetables</span></div>
      <div class="vg-sub">Fresh From Our Garden Patch</div>
    </div>
    <div class="soil-badge">Underground Roots</div>
    {"".join(nodes)}
    <div class="mini-footer" style="color:#FEF3C7; text-shadow:0 2px 4px rgba(0,0,0,0.5);">
      <span>Hugs and Giggles</span>
      <span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "6_Healthy_Vegetables_Creative_PREVIEW", html_wrap("Healthy Vegetables", body, extra_css)


BUILDERS = [
    build_1_alphabet,
    build_2_numbers,
    build_3_shapes,
    build_4_patterns,
    build_5_fruits,
    build_6_vegetables,
]


def find_browser() -> str:
    for c in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Chrome/Edge not found.")


def run_chrome(browser: str, args: list, out_file: Path):
    profile = tempfile.mkdtemp(prefix="hg_v2_prev_")
    try:
        if out_file.exists():
            out_file.unlink()
        subprocess.run(
            [
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                f"--user-data-dir={profile}",
            ] + args,
            check=True, timeout=90,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def main():
    browser = find_browser()
    only = [int(a) for a in sys.argv[1:]] if len(sys.argv) > 1 else None
    for idx, fn in enumerate(BUILDERS, start=1):
        if only is not None and idx not in only:
            continue
        name, html_text = fn()
        html_file = OUT_DIR / f"{name}.html"
        png_file = OUT_DIR / f"{name}.png"
        html_file.write_text(html_text, encoding="utf-8")
        run_chrome(browser, [
            "--force-device-scale-factor=1", "--window-size=1200,1200",
            "--virtual-time-budget=6000", f"--screenshot={png_file}", html_file.as_uri(),
        ], png_file)
        print(f"PREVIEW {idx}/6 READY: {png_file.name}")


if __name__ == "__main__":
    main()
