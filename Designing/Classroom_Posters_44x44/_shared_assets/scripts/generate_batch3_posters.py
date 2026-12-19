"""Generate 6 stunning Creative V2 classroom posters (44x44 in @ 300 DPI JPGs ONLY)
for Junior KG (5 posters) and Senior KG (1 Transport mural).

Modes:
  python generate_batch3_posters.py preview [ids...]   -> fast 1200x1200 PNG previews in scratch
  python generate_batch3_posters.py export  [ids...]   -> 13,200x13,200 px @ 300 DPI JPGs in class folders
"""
import base64
import os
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
SCRATCH_PREV = Path(r"C:\Users\Dell\.gemini\antigravity\brain\0bf97a1b-e99f-40d0-8599-7d803d188fcb\scratch\batch3_previews")
SCRATCH_PREV.mkdir(parents=True, exist_ok=True)
LOGO_NO_R = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"

NAVY = "#0D2B6B"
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
  width: 1200px; height: 1200px; overflow: hidden;
  font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}
.canvas { position: relative; width: 1200px; height: 1200px; overflow: hidden; }
.mini-logo { position: absolute; top: 22px; left: 28px; z-index: 40; }
.mini-logo img { height: 44px; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(255,255,255,0.9)); }
.mini-footer {
  position: absolute; bottom: 14px; left: 34px; right: 34px; z-index: 40;
  display: flex; align-items: center; justify-content: space-between;
  font-size: 13px; font-weight: 800; letter-spacing: 0.03em;
}
.sticker {
  filter: drop-shadow(0 0 2px #fff) drop-shadow(0 0 2px #fff) drop-shadow(0 6px 10px rgba(13,43,107,0.16));
}
.sticker-soft { filter: drop-shadow(0 5px 10px rgba(13,43,107,0.16)); }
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
# 1. JUNIOR KG: Flowers — Botanical Watercolor Art Print (12 Flowers!)
# ===========================================================================
def build_j1_flowers() -> tuple[str, str, str]:
    flowers = [
        ("Lotus", "fl_lotus", 215, 300, 206, -4, "#FCE7F3", "#BE185D"),
        ("Rose", "fl_rose", 600, 286, 202, 4, "#FEE2E2", "#B91C1C"),
        ("Sunflower", "fl_sunflower", 972, 298, 210, -3, "#FEF08A", "#B45309"),

        ("Marigold", "fl_marigold", 180, 560, 198, 3, "#FFEDD5", "#C2410C"),
        ("Jasmine", "fl_jasmine", 462, 548, 206, -4, "#DCFCE7", "#15803D"),
        ("Hibiscus", "fl_hibiscus", 748, 560, 204, 5, "#FFE4E6", "#BE123C"),
        ("Tulip", "fl_tulip", 1028, 554, 198, -5, "#FCE7F3", "#DB2777"),

        ("Daisy", "fl_daisy", 220, 826, 204, -3, "#FEF9C3", "#A16207"),
        ("Lily", "fl_lily", 600, 816, 208, 3, "#F3E8FF", "#6D28D9"),
        ("Lavender", "fl_lavender", 972, 824, 212, -4, "#EDE9FE", "#7C3AED"),

        ("Daffodil", "fl_daffodil", 392, 1024, 198, 3, "#FEF08A", "#CA8A04"),
        ("Orchid", "fl_orchid", 812, 1024, 206, -3, "#FAE8FF", "#A21CAF"),
    ]
    nodes = "".join(
        f"""<div class="fl-n" style="left:{cx-120}px; top:{cy-118}px;">
          <div class="fl-w" style="background:radial-gradient(circle, {wash} 0%, transparent 72%);"></div>
          <img class="sticker-soft" src="{item(st)}" style="width:{sz}px; height:{sz*0.86:.0f}px; object-fit:contain; transform:rotate({tilt}deg); position:relative; z-index:2;" alt="{name}"/>
          <div class="fl-l" style="color:{lcol};">{name}</div>
        </div>"""
        for name, st, cx, cy, sz, tilt, wash, lcol in flowers
    )
    extra_css = """
    .canvas { background: #FFFDF7; }
    .bg { position: absolute; inset: 0; width: 1200px; height: 1200px; object-fit: cover; z-index: 0; }
    .hdr { position: absolute; top: 34px; left: 0; right: 0; text-align: center; z-index: 20; }
    .title { font-size: 72px; font-weight: 900; color: #14532D; letter-spacing: -0.03em; line-height: 0.96; text-shadow: 0 4px 0 #fff; }
    .title span { color: #DB2777; }
    .sub { font-size: 16px; font-weight: 800; letter-spacing: 0.28em; color: #D97706; margin-top: 8px; text-transform: uppercase; }
    .fl-n { position: absolute; z-index: 12; width: 240px; height: 224px; display: flex; flex-direction: column; align-items: center; justify-content: center; }
    .fl-w { position: absolute; width: 210px; height: 210px; border-radius: 50%; opacity: 0.62; z-index: 0; }
    .fl-l { position: relative; z-index: 3; margin-top: 2px; font-size: 24px; font-weight: 900; text-shadow: 0 2px 0 #fff, 0 0 8px #fff; }
    """
    body = f"""
    <img class="bg" src="{uri(BG_DIR / 'bg_fruits.jpg')}" alt="Botanical BG"/>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Beautiful <span>Flowers</span></div>
      <div class="sub">Blooming Colours of Nature</div>
    </div>
    {nodes}
    <div class="mini-footer" style="color:#166534;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Junior_KG", "2_Flowers_44x44in_300DPI.jpg", html_wrap("Beautiful Flowers", body, extra_css)


# ===========================================================================
# 2. JUNIOR KG: Domestic Animals — Sunny Farm Meadow Mural (15 Animals!)
# ===========================================================================
def build_j2_domestic() -> tuple[str, str, str]:
    animals = [
        ("Cow", "dom_cow", 160, 326, 178, -3),
        ("Horse", "dom_horse", 448, 314, 184, 3),
        ("Buffalo", "dom_buffalo", 748, 322, 182, -2),
        ("Camel", "dom_camel", 1036, 308, 176, 3),

        ("Goat", "dom_goat", 142, 576, 168, 3),
        ("Sheep", "dom_sheep", 374, 582, 166, -3),
        ("Donkey", "dom_donkey", 602, 572, 168, 2),
        ("Pig", "dom_pig", 832, 582, 162, -3),
        ("Dog", "az_d_dog", 1054, 580, 152, 4),

        ("Cat", "az_c_cat", 150, 842, 152, -3),
        ("Rabbit", "az_r_rabbit", 364, 840, 150, 3),
        ("Hen", "dom_hen", 582, 840, 158, -2),
        ("Duck", "dom_duck", 796, 842, 156, 3),
        ("Rooster", "dom_rooster", 1022, 834, 164, -3),
    ]
    nodes = "".join(
        f"""<div class="an-n" style="left:{cx-100}px; top:{cy-100}px;">
          <img class="sticker" src="{item(st)}" style="width:{sz}px; height:{sz*0.86:.0f}px; object-fit:contain; transform:rotate({tilt}deg);" alt="{name}"/>
          <div class="an-l">{name}</div>
        </div>"""
        for name, st, cx, cy, sz, tilt in animals
    )
    extra_css = """
    .canvas { background: linear-gradient(180deg, #E0F2FE 0%, #FFFDF2 30%, #DCFCE7 60%, #86EFAC 100%); }
    .bg-s { position: absolute; inset: 0; z-index: 0; }
    .hdr { position: absolute; top: 26px; left: 0; right: 0; text-align: center; z-index: 20; }
    .title { font-size: 66px; font-weight: 900; color: #7C2D12; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #16A34A; }
    .sub { display: inline-block; margin-top: 8px; background: #EA580C; color: #fff; font-size: 14px; font-weight: 800; letter-spacing: 0.2em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .an-n { position: absolute; z-index: 14; width: 200px; height: 200px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }
    .an-l { margin-top: 2px; background: rgba(255,255,255,0.94); color: #0D2B6B; font-size: 19px; font-weight: 900; padding: 3px 16px; border-radius: 999px; box-shadow: 0 4px 10px rgba(13,43,107,0.14); }
    .barn-bg { position: absolute; left: 460px; top: 966px; width: 280px; z-index: 6; opacity: 0.24; }
    """
    body = f"""
    <svg class="bg-s" viewBox="0 0 1200 1200">
      <circle cx="1090" cy="96" r="56" fill="#FDE047" opacity="0.68"/>
      <g fill="#FFFFFF" opacity="0.88">
        <circle cx="230" cy="120" r="36"/><circle cx="272" cy="112" r="46"/><circle cx="318" cy="124" r="34"/>
        <circle cx="920" cy="138" r="34"/><circle cx="964" cy="128" r="44"/>
      </g>
      <path d="M0,410 Q320,355 640,415 T1200,385 L1200,1200 L0,1200 Z" fill="#E9F9E6"/>
      <path d="M0,665 Q300,615 620,670 T1200,645 L1200,1200 L0,1200 Z" fill="#BBF7D0"/>
      <path d="M0,925 Q360,875 720,930 T1200,905 L1200,1200 L0,1200 Z" fill="#86EFAC"/>
      <path d="M0,1085 Q320,1050 640,1090 T1200,1070 L1200,1200 L0,1200 Z" fill="#4ADE80" opacity="0.6"/>
      <!-- Soft distant wooden fence posts -->
      <g fill="#D6A979" opacity="0.45">
        <rect x="40" y="998" width="12" height="62" rx="3"/><rect x="90" y="998" width="12" height="62" rx="3"/><rect x="140" y="998" width="12" height="62" rx="3"/>
        <rect x="30" y="1014" width="134" height="8" rx="3"/><rect x="30" y="1038" width="134" height="8" rx="3"/>
        <rect x="1040" y="998" width="12" height="62" rx="3"/><rect x="1090" y="998" width="12" height="62" rx="3"/><rect x="1140" y="998" width="12" height="62" rx="3"/>
        <rect x="1030" y="1014" width="134" height="8" rx="3"/><rect x="1030" y="1038" width="134" height="8" rx="3"/>
      </g>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Domestic <span>Animals</span></div>
      <div class="sub">Friendly Farm &amp; Pet Friends</div>
    </div>
    {nodes}
    <div class="mini-footer" style="color:#14532D;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Junior_KG", "3_Domestic_Animals_44x44in_300DPI.jpg", html_wrap("Domestic Animals", body, extra_css)


# ===========================================================================
# 3. JUNIOR KG: Wild Animals — Lush Jungle Safari Mural (15 Animals!)
# ===========================================================================
def build_j3_wild() -> tuple[str, str, str]:
    animals = [
        ("Giraffe", "wld_giraffe", 156, 318, 194, -3),
        ("Elephant", "az_e_elephant", 422, 336, 178, 3),
        ("Lion", "az_l_lion", 686, 336, 168, -2),
        ("Tiger", "az_t_tiger", 936, 338, 164, 3),
        ("Zebra", "az_z_zebra", 1094, 586, 152, -3),

        ("Rhino", "wld_rhino", 142, 586, 174, 2),
        ("Hippo", "wld_hippo", 378, 594, 166, -3),
        ("Bear", "wld_bear", 614, 586, 166, 2),
        ("Kangaroo", "wld_kangaroo", 854, 578, 172, -3),

        ("Deer", "wld_deer", 152, 854, 166, -2),
        ("Monkey", "wld_monkey", 376, 856, 160, 3),
        ("Fox", "wld_fox", 602, 858, 160, -3),
        ("Panda", "wld_panda", 826, 858, 160, 2),
        ("Crocodile", "wld_crocodile", 1044, 868, 178, -2),
        ("Snake", "wld_snake", 600, 1046, 140, 2),
    ]
    # Better 3x5 balanced spacing for zero crowding!
    animals = [
        ("Giraffe", "wld_giraffe", 146, 316, 186, -3),
        ("Elephant", "az_e_elephant", 378, 330, 176, 2),
        ("Lion", "az_l_lion", 606, 332, 166, -2),
        ("Tiger", "az_t_tiger", 832, 334, 162, 3),
        ("Zebra", "az_z_zebra", 1054, 334, 162, -3),

        ("Rhino", "wld_rhino", 148, 608, 174, 2),
        ("Hippo", "wld_hippo", 376, 616, 162, -3),
        ("Bear", "wld_bear", 602, 608, 166, 2),
        ("Kangaroo", "wld_kangaroo", 828, 600, 170, -3),
        ("Panda", "wld_panda", 1052, 610, 160, 3),

        ("Deer", "wld_deer", 148, 892, 164, -2),
        ("Monkey", "wld_monkey", 374, 898, 158, 3),
        ("Fox", "wld_fox", 602, 896, 158, -3),
        ("Crocodile", "wld_crocodile", 836, 912, 182, 2),
        ("Snake", "wld_snake", 1056, 898, 152, -2),
    ]
    nodes = "".join(
        f"""<div class="wd-n" style="left:{cx-100}px; top:{cy-100}px;">
          <img class="sticker" src="{item(st)}" style="width:{sz}px; height:{sz*0.86:.0f}px; object-fit:contain; transform:rotate({tilt}deg);" alt="{name}"/>
          <div class="wd-l">{name}</div>
        </div>"""
        for name, st, cx, cy, sz, tilt in animals
    )
    extra_css = """
    .canvas { background: linear-gradient(180deg, #FEF9C3 0%, #ECFDF5 36%, #A7F3D0 72%, #6EE7B7 100%); }
    .bg-s { position: absolute; inset: 0; z-index: 0; }
    .hdr { position: absolute; top: 24px; left: 0; right: 0; text-align: center; z-index: 20; }
    .title { font-size: 68px; font-weight: 900; color: #14532D; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #D97706; }
    .sub { display: inline-block; margin-top: 8px; background: #14532D; color: #FDE047; font-size: 14px; font-weight: 800; letter-spacing: 0.22em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .wd-n { position: absolute; z-index: 14; width: 200px; height: 200px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }
    .wd-l { margin-top: 2px; background: rgba(255,255,255,0.94); color: #14532D; font-size: 19px; font-weight: 900; padding: 3px 15px; border-radius: 999px; box-shadow: 0 4px 10px rgba(20,83,45,0.16); }
    """
    body = f"""
    <svg class="bg-s" viewBox="0 0 1200 1200">
      <!-- Tropical leaf corners -->
      <g fill="#16A34A" opacity="0.22">
        <ellipse cx="30" cy="40" rx="140" ry="52" transform="rotate(32 30 40)"/>
        <ellipse cx="1170" cy="40" rx="140" ry="52" transform="rotate(-32 1170 40)"/>
        <ellipse cx="1160" cy="180" rx="110" ry="42" transform="rotate(-14 1160 180)"/>
      </g>
      <path d="M0,455 Q300,400 620,455 T1200,425 L1200,1200 L0,1200 Z" fill="#D1FAE5"/>
      <path d="M0,745 Q340,695 700,750 T1200,720 L1200,1200 L0,1200 Z" fill="#86EFAC" opacity="0.72"/>
      <path d="M0,1045 Q320,995 640,1050 T1200,1025 L1200,1200 L0,1200 Z" fill="#22C55E" opacity="0.45"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Wild <span>Animals</span></div>
      <div class="sub">Jungle &amp; Safari Explorers</div>
    </div>
    {nodes}
    <div class="mini-footer" style="color:#064E3B;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Junior_KG", "4_Wild_Animals_44x44in_300DPI.jpg", html_wrap("Wild Animals", body, extra_css)


# ===========================================================================
# 4. JUNIOR KG: Animals & Homes — 10 Matching Storyboard Pairs!
# ===========================================================================
def build_j4_homes() -> tuple[str, str, str]:
    pairs = [
        ("Dog", "az_d_dog", "Kennel", "hm_kennel", "#F97316", "#FFF7ED"),
        ("Cow", "dom_cow", "Shed / Barn", "hm_barn", "#EF4444", "#FEF2F2"),
        ("Horse", "dom_horse", "Stable", "hm_stable", "#D97706", "#FFFBEB"),
        ("Lion", "az_l_lion", "Den", "hm_den", "#78350F", "#FEF3C7"),
        ("Parrot", "az_p_parrot", "Nest", "az_n_nest", "#16A34A", "#F0FDF4"),
        ("Rabbit", "az_r_rabbit", "Burrow", "hm_burrow", "#0EA5E9", "#F0F9FF"),
        ("Hen", "dom_hen", "Coop", "hm_coop", "#EA580C", "#FFF7ED"),
        ("Duck", "dom_duck", "Pond", "hm_pond", "#0284C7", "#E0F2FE"),
        ("Fish", "az_f_fish", "Fishbowl", "hm_fishbowl", "#0D9488", "#F0FDFA"),
        ("Owl", "wld_owl", "Tree Hollow", "hm_hollow", "#7C3AED", "#F5F3FF"),
    ]
    cards = []
    for i, (an, an_s, hm, hm_s, col, soft) in enumerate(pairs):
        tilt = -1.3 if i % 2 == 0 else 1.3
        cards.append(f"""
        <div class="pr" style="background:{soft}; border-color:{col}55; transform:rotate({tilt}deg);">
          <div class="pr-side">
            <img class="sticker pr-img" src="{item(an_s)}" alt="{an}"/>
            <span class="pr-lbl" style="color:{NAVY};">{an}</span>
          </div>
          <div class="pr-arr" style="color:{col};">➔</div>
          <div class="pr-side">
            <img class="sticker pr-img" src="{item(hm_s)}" alt="{hm}"/>
            <span class="pr-tag" style="background:{col};">{hm}</span>
          </div>
        </div>""")
    extra_css = """
    .canvas { background: linear-gradient(180deg, #FFFDF5 0%, #F0FDF4 100%); }
    .hdr { text-align: center; padding-top: 22px; position: relative; z-index: 10; }
    .title { font-size: 62px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .title span { color: #16A34A; }
    .sub { font-size: 14px; font-weight: 800; letter-spacing: 0.22em; color: #64748B; text-transform: uppercase; margin-top: 6px; }
    .grid { margin: 18px 38px 0 38px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px 26px; position: relative; z-index: 10; }
    .pr { height: 182px; border-radius: 36px 20px 36px 20px; border: 4px solid; display: flex; align-items: center; justify-content: space-between; padding: 8px 24px; box-shadow: 0 6px 0 rgba(13,43,107,0.06); }
    .pr-side { width: 205px; display: flex; flex-direction: column; align-items: center; gap: 2px; }
    .pr-img { width: 132px; height: 120px; object-fit: contain; }
    .pr-lbl { font-size: 18px; font-weight: 900; }
    .pr-tag { color: #fff; font-size: 16px; font-weight: 800; padding: 3px 14px; border-radius: 999px; }
    .pr-arr { font-size: 38px; font-weight: 900; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Animals <span>&amp;</span> Homes</div>
      <div class="sub">Where Do Our Animal Friends Live?</div>
    </div>
    <div class="grid">{"".join(cards)}</div>
    <div class="mini-footer" style="color:#14532D;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Junior_KG", "5_Animals_and_Homes_44x44in_300DPI.jpg", html_wrap("Animals & Homes", body, extra_css)


# ===========================================================================
# 5. JUNIOR KG: Animals & Babies — 12 Adorable Parent → Baby Pairs!
# ===========================================================================
def build_j5_babies() -> tuple[str, str, str]:
    pairs = [
        ("Cow", "dom_cow", "Calf", "bb_calf", "#D97706", "#FFFBEB"),
        ("Horse", "dom_horse", "Foal", "bb_foal", "#B45309", "#FEF3C7"),
        ("Goat", "dom_goat", "Kid", "bb_kid", "#0D9488", "#F0FDFA"),
        ("Sheep", "dom_sheep", "Lamb", "bb_lamb", "#0EA5E9", "#F0F9FF"),
        ("Duck", "dom_duck", "Duckling", "bb_duckling", "#EAB308", "#FEFCE8"),
        ("Hen", "dom_hen", "Chick", "bb_chick", "#F97316", "#FFF7ED"),
        ("Lion", "az_l_lion", "Cub", "bb_cub", "#EA580C", "#FFF7ED"),
        ("Elephant", "az_e_elephant", "Calf", "bb_ele_calf", "#64748B", "#F8FAFC"),
        ("Deer", "wld_deer", "Fawn", "bb_fawn", "#16A34A", "#F0FDF4"),
        ("Kangaroo", "wld_kangaroo", "Joey", "bb_joey", "#92400E", "#FEFCE8"),
        ("Pig", "dom_pig", "Piglet", "bb_piglet", "#EC4899", "#FDF2F8"),
        ("Bear", "wld_bear", "Cub", "bb_bear_cub", "#7C3AED", "#F5F3FF"),
    ]
    cards = []
    for i, (an, an_s, bb, bb_s, col, soft) in enumerate(pairs):
        tilt = -1.2 if i % 2 == 0 else 1.2
        cards.append(f"""
        <div class="bp" style="background:{soft}; border-color:{col}55; transform:rotate({tilt}deg);">
          <div class="bp-p">
            <img class="sticker bp-big" src="{item(an_s)}" alt="{an}"/>
            <span>{an}</span>
          </div>
          <div class="bp-h" style="color:{col};">♥</div>
          <div class="bp-p">
            <img class="sticker bp-sm" src="{item(bb_s)}" alt="{bb}"/>
            <b style="background:{col};">{bb}</b>
          </div>
        </div>""")
    extra_css = """
    .canvas { background: linear-gradient(180deg, #FFF5F7 0%, #FFFDF5 50%, #F0F9FF 100%); }
    .hdr { text-align: center; padding-top: 20px; position: relative; z-index: 10; }
    .title { font-size: 60px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; }
    .title span { color: #EC4899; }
    .sub { font-size: 14px; font-weight: 800; letter-spacing: 0.22em; color: #64748B; text-transform: uppercase; margin-top: 5px; }
    .grid { margin: 16px 36px 0 36px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px 24px; position: relative; z-index: 10; }
    .bp { height: 152px; border-radius: 32px 18px 32px 18px; border: 4px solid; display: flex; align-items: flex-end; justify-content: space-between; padding: 8px 26px 10px 26px; box-shadow: 0 5px 0 rgba(13,43,107,0.06); }
    .bp-p { width: 196px; display: flex; flex-direction: column; align-items: center; gap: 2px; }
    .bp-big { width: 112px; height: 102px; object-fit: contain; }
    .bp-sm { width: 92px; height: 86px; object-fit: contain; }
    .bp-p span { font-size: 17px; font-weight: 900; color: #0D2B6B; }
    .bp-p b { color: #fff; font-size: 16px; font-weight: 800; padding: 2px 14px; border-radius: 999px; }
    .bp-h { font-size: 32px; align-self: center; opacity: 0.85; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Animals <span>&amp;</span> Babies</div>
      <div class="sub">Little Ones &amp; Their Loving Parents</div>
    </div>
    <div class="grid">{"".join(cards)}</div>
    <div class="mini-footer" style="color:#9D174D;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Junior_KG", "6_Animals_and_Babies_44x44in_300DPI.jpg", html_wrap("Animals & Babies", body, extra_css)


# ===========================================================================
# 6. SENIOR KG: Road, Water & Air Transport — 3-Band World Mural!
# ===========================================================================
def build_s6_transport() -> tuple[str, str, str]:
    air = [
        ("Airplane", "tr_airplane", 170, 260, 224, -4),
        ("Helicopter", "tr_helicopter", 495, 290, 212, 3),
        ("Hot Air Balloon", "tr_balloon", 806, 254, 198, -2),
        ("Rocket", "tr_rocket", 1054, 264, 174, 8),
    ]
    road = [
        ("Bus", "tr_bus", 136, 566, 188, 0),
        ("Car", "num_4_car", 360, 574, 138, 0),
        ("Auto-Rickshaw", "tr_auto", 576, 576, 148, 0),
        ("Van", "az_v_van", 796, 576, 152, 0),
        ("Truck", "tr_truck", 1036, 566, 184, 0),
        ("Train", "tr_train", 252, 770, 224, 0),
        ("Bicycle", "tr_bicycle", 848, 766, 166, 0),
    ]
    water = [
        ("Sailboat", "tr_sailboat", 278, 956, 186, -2),
        ("Cruise Ship", "tr_ship", 638, 954, 240, 0),
        ("Submarine", "tr_submarine", 996, 1022, 200, 2),
    ]

    def place(arr, lbl_cls="tr-l"):
        return "".join(
            f"""<div class="tr-n" style="left:{cx-125}px; top:{cy-100}px;">
              <img class="sticker" src="{item(st)}" style="width:{sz}px; height:{sz*0.76:.0f}px; object-fit:contain; transform:rotate({t}deg);" alt="{n}"/>
              <div class="{lbl_cls}">{n}</div>
            </div>"""
            for n, st, cx, cy, sz, t in arr
        )

    extra_css = """
    .canvas { background: #E0F2FE; }
    .bg { position: absolute; inset: 0; z-index: 0; }
    .hdr { position: absolute; top: 18px; left: 0; right: 0; text-align: center; z-index: 25; }
    .title { font-size: 56px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #F97316; }
    .band-tag {
      position: absolute; left: 22px; z-index: 25;
      color: #FFFFFF; font-size: 15px; font-weight: 900; letter-spacing: 0.14em;
      padding: 6px 18px; border-radius: 999px; text-transform: uppercase;
      box-shadow: 0 4px 10px rgba(0,0,0,0.18);
    }
    .tr-n { position: absolute; z-index: 15; width: 250px; height: 190px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; }
    .tr-l { position: relative; z-index: 22; margin-top: 2px; background: rgba(255,255,255,0.94); color: #0D2B6B; font-size: 17px; font-weight: 900; padding: 2px 14px; border-radius: 999px; box-shadow: 0 3px 8px rgba(13,43,107,0.14); white-space: nowrap; }
    .tr-l-w { position: relative; z-index: 22; margin-top: 2px; background: rgba(12,74,110,0.84); color: #FFFFFF; font-size: 17px; font-weight: 900; padding: 2px 14px; border-radius: 999px; border: 2px solid rgba(186,230,253,0.6); white-space: nowrap; }
    """
    body = f"""
    <svg class="bg" viewBox="0 0 1200 1200">
      <!-- AIR: Sunny Sky Band -->
      <rect x="0" y="0" width="1200" height="450" fill="url(#skyG)"/>
      <defs>
        <linearGradient id="skyG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#7DD3FC"/><stop offset="100%" stop-color="#E0F2FE"/>
        </linearGradient>
        <linearGradient id="seaG" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#38BDF8"/><stop offset="35%" stop-color="#0284C7"/><stop offset="100%" stop-color="#075985"/>
        </linearGradient>
      </defs>
      <g fill="#FFFFFF" opacity="0.86">
        <circle cx="120" cy="190" r="42"/><circle cx="168" cy="182" r="52"/><circle cx="218" cy="196" r="38"/>
        <circle cx="640" cy="148" r="34"/><circle cx="684" cy="140" r="44"/><circle cx="728" cy="152" r="32"/>
        <circle cx="940" cy="230" r="38"/><circle cx="990" cy="222" r="48"/>
      </g>
      <!-- ROAD: Sunny Hills + Highway + Railway Track -->
      <rect x="0" y="438" width="1200" height="432" fill="#DCFCE7"/>
      <path d="M0,458 Q300,422 600,458 T1200,444 L1200,490 L0,490 Z" fill="#86EFAC"/>
      <!-- Asphalt Highway -->
      <rect x="0" y="544" width="1200" height="106" fill="#475569"/>
      <rect x="0" y="544" width="1200" height="6" fill="#CBD5E1"/>
      <rect x="0" y="644" width="1200" height="6" fill="#CBD5E1"/>
      <line x1="0" y1="597" x2="1200" y2="597" stroke="#FACC15" stroke-width="6" stroke-dasharray="32 26"/>
      <!-- Railway Tracks & Secondary Lane -->
      <rect x="0" y="756" width="1200" height="64" fill="#E2E8F0"/>
      <line x1="0" y1="774" x2="1200" y2="774" stroke="#64748B" stroke-width="5"/>
      <line x1="0" y1="802" x2="1200" y2="802" stroke="#64748B" stroke-width="5"/>
      <!-- WATER: Ocean Wave Band -->
      <path d="M0,884 Q60,860 120,884 T240,884 T360,884 T480,884 T600,884 T720,884 T840,884 T960,884 T1080,884 T1200,884 L1200,1200 L0,1200 Z" fill="url(#seaG)"/>
      <path d="M0,992 Q80,972 160,992 T320,992 T480,992 T640,992 T800,992 T960,992 T1120,992 T1200,992" fill="none" stroke="#BAE6FD" stroke-width="3" opacity="0.35"/>
      <path d="M0,1084 Q90,1066 180,1084 T360,1084 T540,1084 T720,1084 T900,1084 T1080,1084 T1200,1084" fill="none" stroke="#7DD3FC" stroke-width="2.5" opacity="0.28"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Means of <span>Transport</span></div>
    </div>
    <div class="band-tag" style="top:112px; background:#0284C7;">✈ Air Transport</div>
    <div class="band-tag" style="top:460px; background:#EA580C;">🚌 Road &amp; Rail Transport</div>
    <div class="band-tag" style="top:898px; background:#0369A1;">🚢 Water Transport</div>
    {place(air)}
    {place(road)}
    {place(water, "tr-l-w")}
    <div class="mini-footer" style="color:#E0F2FE;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "Senior_KG", "6_Road_Water_Air_Transport_44x44in_300DPI.jpg", html_wrap("Means of Transport", body, extra_css)


BUILDERS = [
    build_j1_flowers,
    build_j2_domestic,
    build_j3_wild,
    build_j4_homes,
    build_j5_babies,
    build_s6_transport,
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


def run_chrome(browser: str, html_path: Path, png_out: Path, dsf: int = 1, timeout_s: int = 180):
    profile = tempfile.mkdtemp(prefix="hg_b3_")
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
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_b3_work_"))
    try:
        for idx, fn in enumerate(BUILDERS, start=1):
            if only is not None and idx not in only:
                continue
            folder, fname, html_text = fn()
            html_file = tmp_dir / f"p{idx}.html"
            html_file.write_text(html_text, encoding="utf-8")

            if mode == "preview":
                out_png = SCRATCH_PREV / f"{idx:02d}_{fname.replace('.jpg', '_PREVIEW.png')}"
                run_chrome(browser, html_file, out_png, dsf=1, timeout_s=90)
                print(f"PREVIEW {idx}/6: {out_png.name}", flush=True)
            else:
                raw_png = tmp_dir / f"raw_{idx}.png"
                run_chrome(browser, html_file, raw_png, dsf=4, timeout_s=120)
                with Image.open(raw_png) as raw:
                    hi = raw.convert("RGB").resize((13200, 13200), Image.Resampling.LANCZOS)
                    dest = ROOT_DIR / folder / fname
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    hi.save(dest, "JPEG", quality=92, subsampling=0, dpi=(300, 300), optimize=True)
                    mb = dest.stat().st_size / (1024 * 1024)
                    print(f"EXPORT {idx}/6 -> {folder}/{fname} | 13200x13200 @ 300 DPI | {mb:.2f} MB", flush=True)
                if raw_png.exists():
                    raw_png.unlink()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
