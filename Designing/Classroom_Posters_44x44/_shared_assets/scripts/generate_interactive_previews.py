"""Generate 6 LOW-SIZE (700x700 px) INTERACTIVE PASTEL visual-game poster previews
across ALL programs — including 2 brand-new interactive Times Tables concepts!

Rules kept:
  - Soft pastel colorful backgrounds (light yellow, light blue, light pink, light lavender, mint)
  - English-only, ZERO class or age labels, minimal H&G logo (without ®)
  - Low-size previews ONLY + 1 WhatsApp-ready comparison sheet + OPEN_INTERACTIVE_PREVIEWS.html
  - Does NOT modify any existing 300 DPI final poster!
"""
import base64
import math
import os
import random
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent.parent          # Designing/Classroom_Posters_44x44
SHARED_DIR = ROOT_DIR / "_shared_assets"
ITEMS_DIR = SHARED_DIR / "items"
WORKSPACE_DIR = ROOT_DIR.parent.parent
OUT_DIR = ROOT_DIR / "_Interactive_Previews"
OUT_DIR.mkdir(parents=True, exist_ok=True)

LOGO_NO_R = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
BOY_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
GIRL_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"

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
.mini-logo { position: absolute; top: 20px; left: 26px; z-index: 40; }
.mini-logo img { height: 42px; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(255,255,255,0.9)); }
.mini-footer {
  position: absolute; bottom: 13px; left: 32px; right: 32px; z-index: 40;
  display: flex; align-items: center; justify-content: space-between;
  font-size: 13px; font-weight: 800; letter-spacing: 0.03em;
}
.sticker {
  filter: drop-shadow(0 0 2px #fff) drop-shadow(0 0 2px #fff) drop-shadow(0 5px 8px rgba(13,43,107,0.14));
}
"""


def html_wrap(title: str, body: str, extra_css: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><title>{title}</title>
<style>{BASE_CSS}{extra_css}</style></head>
<body><div class="canvas">{body}</div></body></html>"""


# ===========================================================================
# 1. NEW VISUAL GAME TABLES (2, 3, 4, 5 Combined) — Skip-Count Hop + Icon Groups!
# ===========================================================================
def build_1_tables_game() -> tuple[str, str, str]:
    cfgs = [
        (2, "Strawberries", "num_9_strawberry", "#E11D48", "#FFE4EE", "#FFF1F5", "Jump by 2s!"),
        (3, "Stars", "num_5_star", "#0284C7", "#D4EFFF", "#EEF8FF", "Hop by 3s!"),
        (4, "Flowers", "num_6_flower", "#7C3AED", "#E8DCFF", "#F5F0FF", "Skip by 4s!"),
        (5, "Ladybugs", "num_10_ladybug", "#15803D", "#D1F7DC", "#ECFDF1", "High-Five 5s!"),
    ]
    panels = []
    for num, lbl, stem, col, bg, pill_bg, shout in cfgs:
        u = item(stem)
        hops = "".join(
            f'<div class="hop" style="background:{"#fff" if i%2==0 else col}; color:{col if i%2==0 else "#fff"}; border-color:{col};">{num*i}</div>'
            for i in range(1, 11)
        )
        # Visual dot-group row showing 1 group, 2 groups, 3 groups + full crisp equations!
        rows = []
        for m in range(1, 11):
            # Show actual crisp mini icons for m <= 5 (fits super cleanly!), and clean group pill for m >= 6!
            if m <= 3 and (num * m) <= 12:
                # Exact mathematically accurate visual groups!
                grps = "".join(
                    '<span class="grp-pill">' + "".join(f'<img src="{u}" class="mi"/>' for _ in range(num)) + '</span>'
                    for _ in range(m)
                )
                vis = f'<div class="vis-box">{grps}</div>'
            else:
                vis = f'<div class="vis-grp" style="background:{pill_bg}; color:{col};">{m} groups of {num} = {num*m}</div>'
            rows.append(
                f'<div class="eq-row"><b>{num}×{m}</b>{vis}<span class="ans" style="background:{col};">{num*m}</span></div>'
            )
        panels.append(f"""
        <div class="tb-card" style="background:{bg}; border-color:{col}88;">
          <div class="tb-top" style="background:{col};">
            <span class="tb-big">×{num}</span>
            <div>
              <div class="tb-nm">Table of {num}</div>
              <div class="tb-sub">{shout} • Count the {lbl}</div>
            </div>
            <img src="{u}" class="tb-mascot sticker"/>
          </div>
          <div class="hop-strip">{hops}</div>
          <div class="eq-list">{"".join(rows)}</div>
        </div>""")

    extra_css = """
    .canvas { background: linear-gradient(160deg, #FFF5C2 0%, #FFE4EC 52%, #E5DCFF 100%); }
    .hdr { text-align: center; padding-top: 20px; position: relative; z-index: 10; }
    .title { font-size: 56px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 3px 0 #fff; }
    .title span { color: #F97316; }
    .sub { display: inline-block; margin-top: 6px; background: #0D2B6B; color: #FACC15; font-size: 13px; font-weight: 800; letter-spacing: 0.16em; padding: 4px 18px; border-radius: 999px; text-transform: uppercase; }
    .grid { margin: 16px 28px 0 28px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 18px 22px; position: relative; z-index: 10; }
    .tb-card { border-radius: 28px; border: 4px solid; overflow: hidden; box-shadow: 0 8px 0 rgba(13,43,107,0.08); }
    .tb-top { color: #fff; padding: 8px 16px; display: flex; align-items: center; gap: 12px; position: relative; }
    .tb-big { font-size: 38px; font-weight: 900; background: rgba(255,255,255,0.22); padding: 2px 12px; border-radius: 14px; }
    .tb-nm { font-size: 23px; font-weight: 900; line-height: 1.05; }
    .tb-sub { font-size: 12px; font-weight: 700; opacity: 0.94; }
    .tb-mascot { width: 48px; height: 48px; object-fit: contain; margin-left: auto; }
    .hop-strip { display: flex; justify-content: space-between; gap: 4px; padding: 8px 12px 6px 12px; background: rgba(255,255,255,0.55); border-bottom: 2px dashed rgba(13,43,107,0.12); }
    .hop { width: 44px; height: 30px; border-radius: 999px; border: 2px solid; font-size: 14px; font-weight: 900; display: flex; align-items: center; justify-content: center; }
    .eq-list { padding: 6px 14px 10px 14px; display: flex; flex-direction: column; gap: 4px; }
    .eq-row { background: rgba(255,255,255,0.88); border-radius: 10px; padding: 2px 8px 2px 12px; display: flex; align-items: center; gap: 8px; height: 31px; }
    .eq-row b { width: 58px; font-size: 17px; font-weight: 900; color: #0D2B6B; }
    .vis-box { flex: 1; display: flex; align-items: center; gap: 4px; overflow: hidden; }
    .grp-pill { background: #F8FAFC; border: 1.5px solid rgba(13,43,107,0.12); border-radius: 999px; padding: 1px 4px; display: inline-flex; align-items: center; gap: 1px; }
    .mi { width: 17px; height: 17px; object-fit: contain; }
    .vis-grp { flex: 1; font-size: 12.5px; font-weight: 800; padding: 2px 10px; border-radius: 999px; text-align: center; }
    .ans { color: #fff; font-size: 17px; font-weight: 900; width: 44px; height: 25px; border-radius: 999px; display: flex; align-items: center; justify-content: center; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Skip, Hop <span>&amp;</span> Multiply!</div>
      <div class="sub">Interactive Tables Game Board • Point, Hop &amp; Shout the Answer!</div>
    </div>
    <div class="grid">{"".join(panels)}</div>
    <div class="mini-footer" style="color:#475569;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "1_Tables_2_to_5_Visual_Game_PREVIEW.jpg", "1. Tables 2–5 Visual Game Board", html_wrap("Tables Visual Game", body, extra_css)


# ===========================================================================
# 2. OPTION B: GIANT 1-TABLE VISUAL GAME — "Count by 2s! Duck Pond Pairs"
# ===========================================================================
def build_2_table_of_2_game() -> tuple[str, str, str]:
    u = item("num_2_duck")
    palette = ["#FB7185", "#F97316", "#EAB308", "#16A34A", "#0EA5E9", "#6366F1", "#A855F7", "#EC4899", "#14B8A6", "#0D2B6B"]
    cards = []
    for m in range(1, 11):
        # Show m actual PAIRS of ducks inside cozy pond ripples!
        pairs_html = "".join(
            f'<div class="pair"><img src="{u}"/><img src="{u}"/></div>'
            for _ in range(m)
        )
        col = palette[m - 1]
        cards.append(f"""
        <div class="t2-row" style="border-color:{col}88;">
          <div class="t2-eq" style="background:{col};">2 × {m}</div>
          <div class="t2-pond">{pairs_html}</div>
          <div class="t2-ans" style="color:{col}; border-color:{col};">{2*m}</div>
        </div>""")

    extra_css = """
    .canvas { background: linear-gradient(180deg, #C8EBFF 0%, #E2F6FF 46%, #DCF7E8 100%); }
    .hdr { text-align: center; padding-top: 20px; position: relative; z-index: 10; }
    .title { font-size: 56px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 3px 0 #fff; }
    .title span { color: #F97316; }
    .sub { display: inline-block; margin-top: 6px; background: #0284C7; color: #fff; font-size: 13px; font-weight: 800; letter-spacing: 0.16em; padding: 4px 18px; border-radius: 999px; text-transform: uppercase; }
    .list { margin: 14px 36px 0 36px; display: flex; flex-direction: column; gap: 8px; position: relative; z-index: 10; }
    .t2-row { height: 86px; background: rgba(255,255,255,0.88); border: 3.5px solid; border-radius: 999px; display: flex; align-items: center; padding: 0 10px; gap: 14px; box-shadow: 0 5px 0 rgba(13,43,107,0.06); }
    .t2-eq { width: 122px; flex: 0 0 122px; height: 64px; border-radius: 999px; color: #fff; font-size: 30px; font-weight: 900; display: flex; align-items: center; justify-content: center; }
    .t2-pond { flex: 1; display: flex; align-items: center; flex-wrap: nowrap; gap: 4px; overflow: hidden; }
    .pair { background: #E0F2FE; border: 2px dashed #38BDF8; border-radius: 14px; padding: 3px 4px; display: flex; align-items: center; gap: 1px; height: 48px; }
    .pair img { width: 27px; height: 27px; object-fit: contain; }
    .t2-ans { width: 76px; flex: 0 0 76px; height: 64px; border-radius: 50%; background: #fff; border: 4px solid; font-size: 32px; font-weight: 900; display: flex; align-items: center; justify-content: center; }
    .quiz {
      margin: 12px 60px 0 60px; background: #FEF08A; border: 3.5px solid #F59E0B;
      border-radius: 999px; padding: 8px 24px; text-align: center;
      font-size: 18px; font-weight: 900; color: #78350F;
      position: relative; z-index: 10;
    }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Count by <span>2s</span> — Duck Pairs!</div>
      <div class="sub">Touch Every Pair &amp; Count: 2, 4, 6, 8… All the Way to 20!</div>
    </div>
    <div class="list">{"".join(cards)}</div>
    <div class="quiz">🎯 Game Time: Cover the right column &amp; guess! How many ducks in 6 pairs?</div>
    <div class="mini-footer" style="color:#0369A1;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "2_Table_of_2_Duck_Pairs_Game_PREVIEW.jpg", "2. Table of 2 (Duck Pairs Game)", html_wrap("Table of 2 Duck Pairs", body, extra_css)


# ===========================================================================
# 3. INTERACTIVE "I SPY — FIND & COUNT!" Meadow Game (Toddler Visual Game!)
# ===========================================================================
def build_3_i_spy_meadow() -> tuple[str, str, str]:
    # Placed cleanly in a bright pastel picnic meadow — EXACT counts verified!
    # Counts: 1 Sun, 2 Ducks, 3 Apples, 4 Stars, 5 Flowers, 3 Ladybugs, 2 Butterflies, 1 Elephant, 1 Rabbit!
    scattered = [
        ("num_1_sun", 1040, 128, 128, -4),
        ("num_5_star", 160, 210, 72, -12), ("num_5_star", 470, 198, 66, 15),
        ("num_5_star", 812, 194, 70, -8), ("num_5_star", 660, 312, 62, 18),

        ("num_7_butterfly", 290, 310, 96, -10), ("num_7_butterfly", 940, 355, 92, 12),
        ("az_e_elephant", 210, 560, 196, -3),
        ("az_r_rabbit", 985, 596, 156, 4),

        ("fr_apple", 448, 488, 92, -8), ("fr_apple", 760, 486, 88, 10), ("fr_apple", 590, 748, 94, -5),

        ("num_2_duck", 440, 816, 104, 3), ("num_2_duck", 820, 818, 102, -4),

        ("num_6_flower", 102, 790, 76, -8), ("num_6_flower", 252, 845, 82, 10),
        ("num_6_flower", 576, 592, 72, -6), ("num_6_flower", 1070, 824, 78, 8),
        ("num_6_flower", 698, 858, 76, -12),

        ("num_10_ladybug", 142, 396, 70, 16), ("num_10_ladybug", 330, 680, 72, -14),
        ("num_10_ladybug", 944, 756, 68, 12),
    ]
    pics = "".join(
        f'<img src="{item(st)}" class="sticker spy-o" style="left:{x-sz/2:.0f}px; top:{y-sz/2:.0f}px; width:{sz}px; height:{sz}px; transform:rotate({rot}deg);"/>'
        for st, x, y, sz, rot in scattered
    )
    quest = [
        ("1", "Sun", "num_1_sun", "#EAB308"),
        ("2", "Ducks", "num_2_duck", "#F97316"),
        ("3", "Apples", "fr_apple", "#EF4444"),
        ("4", "Stars", "num_5_star", "#8B5CF6"),
        ("5", "Flowers", "num_6_flower", "#EC4899"),
        ("3", "Ladybugs", "num_10_ladybug", "#16A34A"),
        ("2", "Butterflies", "num_7_butterfly", "#0EA5E9"),
    ]
    q_chips = "".join(
        f'<div class="q-chip" style="border-color:{c};"><img src="{item(st)}"/><b style="background:{c};">{n}</b><span>{l}</span></div>'
        for n, l, st, c in quest
    )

    extra_css = """
    .canvas { background: linear-gradient(180deg, #CBEBFF 0%, #FFE8F1 38%, #FFF4BE 66%, #C9F3D2 100%); }
    .hdr { text-align: center; padding-top: 22px; position: relative; z-index: 20; }
    .title { font-size: 62px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #E11D48; }
    .sub { display: inline-block; margin-top: 6px; background: #16A34A; color: #fff; font-size: 14px; font-weight: 800; letter-spacing: 0.16em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .spy-o { position: absolute; z-index: 10; object-fit: contain; }
    .quest-box {
      position: absolute; bottom: 48px; left: 26px; right: 26px; z-index: 25;
      background: rgba(255,255,255,0.94);
      border: 4px solid #F97316;
      border-radius: 30px;
      padding: 12px 16px 14px 16px;
      box-shadow: 0 10px 24px rgba(13,43,107,0.16);
    }
    .q-title { text-align: center; font-size: 16px; font-weight: 900; color: #0D2B6B; margin-bottom: 10px; letter-spacing: 0.08em; text-transform: uppercase; }
    .q-row { display: flex; justify-content: space-between; gap: 8px; }
    .q-chip {
      position: relative; flex: 1; background: #FFFDF7; border: 3px solid;
      border-radius: 18px; padding: 6px 4px;
      display: flex; flex-direction: column; align-items: center; gap: 2px;
    }
    .q-chip img { width: 54px; height: 50px; object-fit: contain; }
    .q-chip b { position: absolute; top: -10px; right: -6px; width: 28px; height: 28px; border-radius: 50%; color: #fff; font-size: 15px; font-weight: 900; display: flex; align-items: center; justify-content: center; border: 2px solid #fff; }
    .q-chip span { font-size: 12.5px; font-weight: 900; color: #0D2B6B; }
    """
    body = f"""
    <svg style="position:absolute;inset:0;z-index:0;" viewBox="0 0 1200 1200">
      <g fill="#fff" opacity="0.82"><circle cx="240" cy="145" r="38"/><circle cx="288" cy="138" r="46"/><circle cx="336" cy="150" r="34"/></g>
      <path d="M0,690 Q320,625 640,695 T1200,665 L1200,1200 L0,1200 Z" fill="#B6EFC5"/>
      <path d="M0,840 Q360,790 740,850 T1200,820 L1200,1200 L0,1200 Z" fill="#8AE3A4"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">I Spy! <span>Find &amp; Count</span></div>
      <div class="sub">Walk Up, Point With Your Finger &amp; Count Every Friend!</div>
    </div>
    {pics}
    <div class="quest-box">
      <div class="q-title">🔍 Can You Find &amp; Count Them All?</div>
      <div class="q-row">{q_chips}</div>
    </div>
    <div class="mini-footer" style="color:#14532D;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "3_I_Spy_Find_and_Count_Game_PREVIEW.jpg", "3. I Spy! Find & Count Game", html_wrap("I Spy Find & Count", body, extra_css)


# ===========================================================================
# 4. INTERACTIVE MATCHING GAME — Animal → Home Wiggly Finger-Trace Maze!
# ===========================================================================
def build_4_animal_home_maze() -> tuple[str, str, str]:
    # Left column animals (shuffled homes on the RIGHT so kids ACTUALLY solve the maze!)
    left = [
        ("Dog", "az_d_dog", 190, "#F97316"),
        ("Cow", "dom_cow", 376, "#E11D48"),
        ("Parrot", "az_p_parrot", 562, "#16A34A"),
        ("Duck", "dom_duck", 748, "#0284C7"),
        ("Rabbit", "az_r_rabbit", 934, "#8B5CF6"),
    ]
    # Shuffled right homes: 0->2 (Kennel at y=562), 1->0 (Barn at y=190), 2->4 (Nest at y=934), 3->1 (Pond at y=376), 4->3 (Burrow at y=748)
    right = [
        ("Barn", "hm_barn", 190, "#E11D48"),
        ("Pond", "hm_pond", 376, "#0284C7"),
        ("Kennel", "hm_kennel", 562, "#F97316"),
        ("Burrow", "hm_burrow", 748, "#8B5CF6"),
        ("Nest", "az_n_nest", 934, "#16A34A"),
    ]
    match_map = [
        (190, 562, "#F97316", "C440,190 730,562 930,562"),
        (376, 190, "#E11D48", "C460,376 700,190 930,190"),
        (562, 934, "#16A34A", "C490,562 680,934 930,934"),
        (748, 376, "#0284C7", "C520,748 660,376 930,376"),
        (934, 748, "#8B5CF6", "C470,934 710,748 930,748"),
    ]
    paths = "".join(
        f'<path d="M270,{y1} {c}" fill="none" stroke="{col}" stroke-width="10" stroke-linecap="round" stroke-dasharray="6 16" opacity="0.88"/>'
        f'<circle cx="270" cy="{y1}" r="13" fill="{col}" stroke="#fff" stroke-width="4"/>'
        f'<circle cx="930" cy="{y2}" r="13" fill="{col}" stroke="#fff" stroke-width="4"/>'
        for y1, y2, col, c in match_map
    )
    left_html = "".join(
        f'<div class="mz-node" style="left:58px; top:{y-74}px; border-color:{col};"><img class="sticker" src="{item(s)}"/><span style="color:{NAVY};">{n}</span></div>'
        for n, s, y, col in left
    )
    right_html = "".join(
        f'<div class="mz-node" style="right:58px; top:{y-74}px; border-color:{col};"><img class="sticker" src="{item(s)}"/><span style="background:{col}; color:#fff; padding:2px 14px; border-radius:999px;">{n}</span></div>'
        for n, s, y, col in right
    )

    extra_css = """
    .canvas { background: linear-gradient(155deg, #F0E4FF 0%, #FFE8F1 48%, #DFF5E8 100%); }
    .hdr { text-align: center; padding-top: 22px; position: relative; z-index: 20; }
    .title { font-size: 58px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #8B5CF6; }
    .sub { display: inline-block; margin-top: 6px; background: #8B5CF6; color: #fff; font-size: 13.5px; font-weight: 800; letter-spacing: 0.14em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .mz-svg { position: absolute; inset: 0; z-index: 8; pointer-events: none; }
    .mz-node {
      position: absolute; z-index: 15; width: 200px; height: 148px;
      background: rgba(255,255,255,0.95); border: 4.5px solid; border-radius: 28px;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px;
      box-shadow: 0 8px 0 rgba(13,43,107,0.08);
    }
    .mz-node img { width: 102px; height: 94px; object-fit: contain; }
    .mz-node span { font-size: 18px; font-weight: 900; }
    .mz-tip {
      position: absolute; bottom: 52px; left: 50%; transform: translateX(-50%); z-index: 20;
      background: #FEF08A; border: 3px solid #F59E0B; border-radius: 999px;
      padding: 6px 24px; font-size: 16px; font-weight: 900; color: #78350F;
      white-space: nowrap;
    }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Help Me <span>Find Home!</span></div>
      <div class="sub">Trace Each Coloured Path With Your Finger!</div>
    </div>
    <svg class="mz-svg" viewBox="0 0 1200 1200">{paths}</svg>
    {left_html}
    {right_html}
    <div class="mz-tip">🖐 Follow a dotted trail from Left to Right — Who lives where?</div>
    <div class="mini-footer" style="color:#4C1D95;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "4_Help_Me_Find_Home_Maze_PREVIEW.jpg", "4. Help Me Find Home (Maze Game)", html_wrap("Find Home Maze", body, extra_css)


# ===========================================================================
# 5. INTERACTIVE "ACTION & ACTIVITY WHEEL" — Move, Point & Say Game!
# ===========================================================================
def build_5_action_challenge() -> tuple[str, str, str]:
    challenges = [
        ("Jump Like a Rabbit!", "Hop 5 times!", "az_r_rabbit", "#EC4899", "#FFE2EF", 300, 340),
        ("Find Something RED!", "Point in the room!", "fr_apple", "#EF4444", "#FFE2E2", 900, 340),
        ("Count Your Fingers!", "1, 2, 3… to 10!", "num_5_star", "#EAB308", "#FFF3B8", 300, 620),
        ("Roar Like a Lion!", "Loud & proud!", "az_l_lion", "#F97316", "#FFE7CC", 900, 620),
        ("Touch a CIRCLE!", "Look around you!", "sh_circle_clock", "#0EA5E9", "#D4EFFF", 300, 900),
        ("Clap 3 Times!", "Clap, clap, clap!", "num_3_balloon", "#8B5CF6", "#E8DCFF", 900, 900),
    ]
    cards = "".join(
        f"""<div class="ac-c" style="left:{x-245}px; top:{y-115}px; background:{bg}; border-color:{col}; transform:rotate({-2 if x<600 else 2}deg);">
          <img class="sticker ac-img" src="{item(st)}" alt="{t}"/>
          <div class="ac-txt">
            <div class="ac-t" style="color:{col};">{t}</div>
            <div class="ac-s">{s}</div>
          </div>
        </div>"""
        for t, s, st, col, bg, x, y in challenges
    )
    extra_css = """
    .canvas { background: linear-gradient(160deg, #FFE4EC 0%, #FFF4BE 50%, #D9EEFF 100%); }
    .hdr { text-align: center; padding-top: 22px; position: relative; z-index: 20; }
    .title { font-size: 58px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #EC4899; }
    .sub { display: inline-block; margin-top: 6px; background: #0D2B6B; color: #FACC15; font-size: 13.5px; font-weight: 800; letter-spacing: 0.16em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .ac-c {
      position: absolute; z-index: 12; width: 490px; height: 222px;
      border-radius: 40px 24px 40px 24px; border: 5px solid;
      padding: 18px 24px; display: flex; align-items: center; gap: 20px;
      box-shadow: 0 10px 0 rgba(13,43,107,0.08);
    }
    .ac-img { width: 146px; height: 146px; object-fit: contain; flex: 0 0 146px; }
    .ac-t { font-size: 32px; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em; }
    .ac-s { margin-top: 8px; font-size: 20px; font-weight: 800; color: #334155; background: rgba(255,255,255,0.85); display: inline-block; padding: 4px 16px; border-radius: 999px; }
    .center-badge {
      position: absolute; left: 50%; top: 620px; transform: translate(-50%, -50%); z-index: 25;
      width: 118px; height: 118px; border-radius: 50%;
      background: #0D2B6B; border: 6px solid #fff;
      color: #FACC15; font-size: 19px; font-weight: 900;
      display: flex; align-items: center; justify-content: center; text-align: center; line-height: 1.1;
      box-shadow: 0 10px 24px rgba(13,43,107,0.28);
    }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title">Let's <span>Play &amp; Move!</span></div>
      <div class="sub">Close Your Eyes, Touch a Card &amp; Do the Challenge!</div>
    </div>
    {cards}
    <div class="center-badge">TAP &amp;<br/>PLAY!</div>
    <div class="mini-footer" style="color:#475569;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "5_Lets_Play_and_Move_Game_PREVIEW.jpg", "5. Let's Play & Move (Wall Game)", html_wrap("Play & Move Game", body, extra_css)


# ===========================================================================
# 6. INTERACTIVE "GUESS THE PLANET & SPACE HOP" — Pastel Lavender Space Game!
# ===========================================================================
def build_6_space_quiz() -> tuple[str, str, str]:
    clues = [
        ("1", "Which planet is the BIGGEST?", "Jupiter", "#D97706", "#FFF3C4", "radial-gradient(circle at 30% 30%, #FDE68A, #D97706 60%, #78350F)"),
        ("2", "Which planet wears giant RINGS?", "Saturn", "#CA8A04", "#FEF9C3", "radial-gradient(circle at 30% 30%, #FEF08A, #CA8A04 70%)"),
        ("3", "Which is the RED planet?", "Mars", "#DC2626", "#FFE4E6", "radial-gradient(circle at 30% 30%, #FCA5A5, #DC2626 65%, #7F1D1D)"),
        ("4", "Which planet is OUR home?", "Earth", "#0284C7", "#D4EFFF", "radial-gradient(circle at 30% 30%, #4ADE80 18%, #0EA5E9 55%, #1D4ED8)"),
        ("5", "Which is HOTTEST & bright?", "Venus", "#EA580C", "#FFEDD5", "radial-gradient(circle at 30% 30%, #FEF3C7, #F97316 65%)"),
        ("6", "Which is FARTHEST away?", "Neptune", "#2563EB", "#E0E7FF", "radial-gradient(circle at 30% 30%, #93C5FD, #2563EB 65%, #1E3A8A)"),
    ]
    cards = "".join(
        f"""<div class="sq-c" style="background:{bg}; border-color:{col}88;">
          <div class="sq-num" style="background:{col};">?{n}</div>
          <div class="sq-planet" style="background:{pbg};">
            {'<div class="s-ring"></div>' if nm=='Saturn' else ''}
          </div>
          <div class="sq-q">{q}</div>
          <div class="sq-a" style="color:{col}; border-color:{col};">⭐ {nm}</div>
        </div>"""
        for n, q, nm, col, bg, pbg in clues
    )
    extra_css = """
    .canvas { background: linear-gradient(155deg, #E3D7FF 0%, #D2E9FF 52%, #FFE2EE 100%); }
    .hdr { text-align: center; padding-top: 22px; position: relative; z-index: 20; }
    .title { font-size: 58px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 4px 0 #fff; }
    .title span { color: #7C3AED; }
    .sub { display: inline-block; margin-top: 6px; background: #7C3AED; color: #FEF08A; font-size: 13.5px; font-weight: 800; letter-spacing: 0.16em; padding: 5px 18px; border-radius: 999px; text-transform: uppercase; }
    .grid { margin: 22px 46px 0 46px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 28px 26px; position: relative; z-index: 10; }
    .sq-c {
      position: relative; height: 392px; border-radius: 36px; border: 4.5px solid;
      padding: 24px 18px 20px 18px;
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      box-shadow: 0 10px 0 rgba(13,43,107,0.08);
    }
    .sq-num { position: absolute; top: -16px; left: 20px; padding: 4px 14px; border-radius: 999px; color: #fff; font-size: 18px; font-weight: 900; border: 3px solid #fff; }
    .sq-planet { position: relative; width: 146px; height: 146px; border-radius: 50%; margin-top: 12px; box-shadow: inset -12px -10px 20px rgba(0,0,0,0.28), 0 8px 18px rgba(13,43,107,0.16); }
    .s-ring { position: absolute; left: -34px; top: 50%; width: 214px; height: 34px; margin-top: -17px; border-radius: 50%; border: 10px solid rgba(253,230,138,0.88); transform: rotate(-16deg); }
    .sq-q { text-align: center; font-size: 23px; font-weight: 900; color: #0D2B6B; line-height: 1.18; }
    .sq-a { background: #fff; border: 3px solid; border-radius: 999px; padding: 6px 20px; font-size: 20px; font-weight: 900; }
    .rocket { position: absolute; right: 26px; top: 18px; width: 92px; transform: rotate(22deg); z-index: 30; }
    """
    body = f"""
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <img class="rocket sticker" src="{item('tr_rocket')}" alt="Rocket"/>
    <div class="hdr">
      <div class="title">Space <span>Quiz Game!</span></div>
      <div class="sub">Read the Clue, Cover the Answer &amp; Blast Off!</div>
    </div>
    <div class="grid">{cards}</div>
    <div class="mini-footer" style="color:#4C1D95;"><span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span></div>
    """
    return "6_Space_Quiz_Game_PREVIEW.jpg", "6. Space Quiz Game (Pastel Lavender)", html_wrap("Space Quiz Game", body, extra_css)


BUILDERS = [
    build_1_tables_game,
    build_2_table_of_2_game,
    build_3_i_spy_meadow,
    build_4_animal_home_maze,
    build_5_action_challenge,
    build_6_space_quiz,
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


def render_700(browser: str, html_text: str, out_jpg: Path, tmp_dir: Path):
    scale = 700.0 / 1200.0
    scaled = html_text.replace(
        "</style>",
        f"""
        html, body {{ width: 700px !important; height: 700px !important; overflow: hidden !important; }}
        .canvas {{ transform: scale({scale:.6f}); transform-origin: top left; }}
        </style>""",
        1,
    )
    tmp_html = tmp_dir / "p.html"
    tmp_png = tmp_dir / "p.png"
    tmp_html.write_text(scaled, encoding="utf-8")
    profile = tempfile.mkdtemp(prefix="hg_int_")
    try:
        if tmp_png.exists():
            tmp_png.unlink()
        subprocess.run(
            [
                browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                f"--user-data-dir={profile}",
                "--force-device-scale-factor=1",
                "--window-size=700,700",
                "--virtual-time-budget=6000",
                f"--screenshot={tmp_png}",
                tmp_html.as_uri(),
            ],
            check=True, timeout=90,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        Image.open(tmp_png).convert("RGB").save(out_jpg, "JPEG", quality=86, optimize=True)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def make_sheet(saved: list[tuple[Path, str]], out_path: Path):
    cw, ch, pad, label_h = 560, 560, 24, 38
    W = pad + 3 * (cw + pad)
    H = 66 + 2 * (ch + label_h + pad) + pad
    sheet = Image.new("RGB", (W, H), (245, 247, 250))
    draw = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 28)
        f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 19)
    except Exception:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()
    draw.text((pad, 20), "Interactive Visual-Game Posters — Soft Pastel Previews (Low-Size for Founder Approval)", fill=(13, 43, 107), font=f_title)
    for i, (p, lbl) in enumerate(saved):
        r, c = divmod(i, 3)
        x = pad + c * (cw + pad)
        y = 66 + r * (ch + label_h + pad)
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + cw, y + ch], outline=(210, 218, 230), width=2)
        draw.text((x + 4, y + ch + 8), lbl, fill=(30, 41, 59), font=f_lbl)
    sheet.save(out_path, "JPEG", quality=88, optimize=True)


def write_viewer(saved: list[tuple[Path, str]]):
    cards = "\n".join(
        f'<div class="card"><a href="{p.name}" target="_blank"><img src="{p.name}" alt="{lbl}"/><div class="meta"><strong>{lbl}</strong><span>Zoom ↗</span></div></a></div>'
        for p, lbl in saved
    )
    html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Interactive Visual-Game Previews</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #F1F5F9; padding: 24px 18px 50px; }}
  .top {{ max-width: 1180px; margin: 0 auto 20px; text-align: center; }}
  h1 {{ font-size: 24px; color: #0D2B6B; }}
  p {{ margin-top: 6px; font-size: 13.5px; color: #475569; }}
  .pill {{ display: inline-block; margin-top: 10px; background: #FEF3C7; color: #92400E; padding: 5px 14px; border-radius: 999px; font-size: 12px; font-weight: 700; border: 1px solid #FCD34D; }}
  .grid {{ max-width: 1180px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 20px; }}
  .card {{ background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 6px 18px rgba(13,43,107,0.08); border: 1px solid #E2E8F0; }}
  .card a {{ text-decoration: none; color: inherit; display: block; }}
  .card img {{ width: 100%; display: block; aspect-ratio: 1/1; object-fit: cover; }}
  .meta {{ padding: 11px 14px; display: flex; justify-content: space-between; font-size: 13.5px; }}
  .meta strong {{ color: #0D2B6B; }}
  .meta span {{ color: #F97316; font-weight: 700; }}
</style></head>
<body>
  <div class="top">
    <h1>Interactive Visual-Game Posters — Soft Pastel Previews</h1>
    <p>Includes 2 NEW Times Tables Game Concepts + 4 Interactive Wall Games across All Programs</p>
    <div class="pill">LOW-SIZE PREVIEW ONLY — Existing 300 DPI files untouched until Founder approves</div>
  </div>
  <div class="grid">{cards}</div>
</body></html>"""
    (OUT_DIR / "OPEN_INTERACTIVE_PREVIEWS.html").write_text(html, encoding="utf-8")


def main():
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_int_work_"))
    saved = []
    try:
        for i, fn in enumerate(BUILDERS, start=1):
            fname, label, html_text = fn()
            out_jpg = OUT_DIR / fname
            render_700(browser, html_text, out_jpg, tmp_dir)
            print(f"PREVIEW {i}/6: {fname} ({out_jpg.stat().st_size/1024:.0f} KB)", flush=True)
            saved.append((out_jpg, label))
        sheet_path = OUT_DIR / "Interactive_Posters_Preview_Sheet.jpg"
        make_sheet(saved, sheet_path)
        write_viewer(saved)
        print(f"SHEET READY: {sheet_path.name} ({sheet_path.stat().st_size/1024:.0f} KB)", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
