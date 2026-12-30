"""
HTML/CSS poster builder for Hugs and Giggles — 16 Corridor Posters (3 x 3 ft).
Every poster is 1200x1200 logical pixels (scaled cleanly to 10,800x10,800 px @ 300 DPI later).
"""

import base64
from pathlib import Path
import svg_art as art

BASE_DIR = Path(__file__).resolve().parent
ART_DIR = BASE_DIR / "artwork"
LOGO_PATH = BASE_DIR.parent / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"


def _b64(path: Path) -> str:
    data = path.read_bytes()
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


LOGO_URI = _b64(LOGO_PATH)


def _bg_img(filename: str) -> str:
    uri = _b64(ART_DIR / filename)
    return f'<img class="bg-art" src="{uri}" alt=""/>'


def _shell(body_html: str, extra_css: str = "", dark_footer: bool = False) -> str:
    fc = "#FFFFFF" if dark_footer else "#0D2B6B"
    fsub = "rgba(255,255,255,0.88)" if dark_footer else "#475569"
    footer_bg = "rgba(13,43,107,0.48)" if dark_footer else "rgba(255,255,255,0.72)"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com"/>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1200px; height: 1200px; overflow: hidden;
    font-family: 'Inter', 'Segoe UI', Arial, sans-serif;
    background: #FEFCE8;
  }}
  .canvas {{
    position: relative; width: 1200px; height: 1200px; overflow: hidden;
  }}
  .bg-art {{
    position: absolute; inset: 0; width: 1200px; height: 1200px;
    object-fit: cover; z-index: 0; pointer-events: none;
  }}
  .bg-svg {{
    position: absolute; inset: 0; width: 1200px; height: 1200px; z-index: 0; pointer-events: none;
  }}
  .layer {{
    position: relative; z-index: 2; width: 1200px; height: 1200px;
  }}
  .hg-logo-wrap {{
    position: absolute; top: 26px; left: 50%; transform: translateX(-50%);
    z-index: 10; display: flex; align-items: center; justify-content: center;
    background: rgba(255,255,255,0.82); backdrop-filter: blur(4px);
    padding: 5px 14px; border-radius: 999px;
    box-shadow: 0 3px 12px rgba(13,43,107,0.08);
  }}
  .hg-logo-wrap img {{ height: 34px; width: auto; display: block; }}
  .title-block {{
    position: absolute; top: 76px; left: 60px; right: 60px; text-align: center; z-index: 5;
  }}
  .title {{
    font-size: 72px; font-weight: 900; letter-spacing: -0.03em; line-height: 1.02;
    color: #0D2B6B;
  }}
  .subtitle {{
    margin-top: 8px; font-size: 24px; font-weight: 700; color: #F97316;
    letter-spacing: 0.01em;
  }}
  .hg-footer {{
    position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%);
    z-index: 12; display: flex; align-items: center; gap: 14px;
    background: {footer_bg}; backdrop-filter: blur(4px);
    padding: 7px 26px; border-radius: 999px;
    font-size: 18px; font-weight: 800; color: {fc}; letter-spacing: 0.02em;
    white-space: nowrap;
    box-shadow: 0 3px 12px rgba(13,43,107,0.08);
  }}
  .hg-footer .dot {{ color: #F97316; font-size: 20px; }}
  .hg-footer .motto {{ font-weight: 600; color: {fsub}; letter-spacing: 0.03em; }}
  {extra_css}
</style>
</head>
<body>
<div class="canvas">
  {body_html}
  <div class="hg-logo-wrap"><img src="{LOGO_URI}" alt="Hugs and Giggles"/></div>
  <div class="hg-footer">
    <span>Hugs and Giggles</span><span class="dot">&bull;</span>
    <span class="motto">Play &bull; Learn &bull; Explore &bull; Grow</span>
  </div>
</div>
</body>
</html>"""


# ---------------------------------------------------------------------------
# 1. Parts of a Plant
# ---------------------------------------------------------------------------
def poster_01_plant() -> str:
    extra = """
      .ptr {
        position: absolute; display: flex; align-items: center; gap: 10px;
        background: rgba(255,255,255,0.92); padding: 12px 24px; border-radius: 999px;
        font-size: 30px; font-weight: 900; color: #0D2B6B;
        box-shadow: 0 8px 22px rgba(13,43,107,0.12);
        border: 3px solid var(--c, #16A34A);
      }
      .ptr small { display: block; font-size: 15px; font-weight: 700; color: #475569; margin-top: 1px; }
      .need {
        position: absolute; background: rgba(255,255,255,0.88);
        padding: 8px 18px; border-radius: 999px; font-size: 20px; font-weight: 800;
        box-shadow: 0 5px 14px rgba(0,0,0,0.08);
      }
    """
    arrows = """
    <svg class="layer" viewBox="0 0 1200 1200" style="position:absolute;inset:0;pointer-events:none">
      <g fill="none" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 0">
        <!-- Flower -->
        <path d="M396,294 Q444,294 492,292" stroke="#EAB308"/>
        <circle cx="492" cy="292" r="8" fill="#EAB308"/>
        <!-- Leaf (left) -->
        <path d="M294,492 L352,492" stroke="#16A34A"/>
        <circle cx="352" cy="492" r="8" fill="#16A34A"/>
        <!-- Stem (left) -->
        <path d="M306,722 Q452,728 588,690" stroke="#15803D"/>
        <circle cx="588" cy="690" r="8" fill="#15803D"/>
        <!-- Leaf (right) -->
        <path d="M902,452 L848,438" stroke="#16A34A"/>
        <circle cx="848" cy="438" r="8" fill="#16A34A"/>
        <!-- Fruit (right) -->
        <path d="M895,585 L832,585" stroke="#EF4444"/>
        <circle cx="832" cy="585" r="8" fill="#EF4444"/>
        <!-- Roots (left underground) -->
        <path d="M312,990 Q415,990 480,965" stroke="#F59E0B"/>
        <circle cx="480" cy="965" r="8" fill="#F59E0B"/>
        <!-- Seed (right underground) -->
        <path d="M936,1022 Q912,995 896,966" stroke="#D97706"/>
        <circle cx="896" cy="966" r="8" fill="#D97706"/>
      </g>
    </svg>"""
    body = f"""
      <div class="bg-svg">{art.PLANT_SCENE_SVG}</div>
      {arrows}
      <div class="title-block" style="top:70px">
        <div class="title" style="font-size:66px;color:#14532D">Parts of a Plant</div>
        <div class="subtitle" style="color:#D97706">Plants need Sunlight, Water, Air &amp; Soil to Grow!</div>
      </div>
      <div class="need" style="top:308px;left:58px;color:#B45309;border:2px solid #FACC15">Sunlight</div>
      <div class="need" style="top:340px;right:92px;color:#0284C7;border:2px solid #38BDF8">Water</div>

      <div class="ptr" style="top:256px;left:228px;--c:#EAB308"><div>Flower<small>Makes seeds</small></div></div>
      <div class="ptr" style="top:454px;left:108px;--c:#16A34A"><div>Leaf<small>Makes food</small></div></div>
      <div class="ptr" style="top:686px;left:110px;--c:#15803D"><div>Stem<small>Holds plant up</small></div></div>

      <div class="ptr" style="top:418px;right:104px;--c:#16A34A"><div>Leaf<small>Breathes air</small></div></div>
      <div class="ptr" style="top:548px;right:116px;--c:#EF4444"><div>Fruit<small>Holds seeds</small></div></div>

      <div class="ptr" style="top:952px;left:110px;--c:#F59E0B"><div>Roots<small>Drink water</small></div></div>
      <div class="ptr" style="top:1004px;right:92px;--c:#D97706"><div>Seed<small>Starts new life</small></div></div>
    """
    return _shell(body, extra, dark_footer=False)


# ---------------------------------------------------------------------------
# 2. Odd & Even Numbers
# ---------------------------------------------------------------------------
def poster_02_odd_even() -> str:
    extra = """
      .rule-row {
        position: absolute; top: 196px; left: 72px; right: 72px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 24px;
      }
      .rule-pill {
        border-radius: 28px; padding: 14px 24px; text-align: center;
        box-shadow: 0 8px 20px rgba(0,0,0,0.06);
      }
      .rule-pill h3 { font-size: 28px; font-weight: 900; letter-spacing: 0.02em; }
      .rule-pill p { font-size: 18px; font-weight: 600; margin-top: 2px; }
      .cols {
        position: absolute; top: 300px; left: 70px; right: 70px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 26px;
      }
      .col-stack { display: flex; flex-direction: column; gap: 12px; }
      .num-row {
        display: flex; align-items: center; gap: 14px;
        background: rgba(255,255,255,0.92); border-radius: 999px;
        padding: 8px 18px 8px 10px;
        box-shadow: 0 6px 16px rgba(13,43,107,0.06);
      }
      .badge {
        width: 58px; height: 58px; border-radius: 50%; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center;
        font-size: 32px; font-weight: 900; color: #FFF;
      }
      .dots { display: flex; flex-wrap: nowrap; gap: 8px; align-items: center; }
      .pair {
        display: inline-flex; gap: 5px; padding: 5px 7px; border-radius: 999px;
        background: rgba(14,165,233,0.12);
      }
      .solo {
        display: inline-flex; padding: 5px 7px; border-radius: 999px;
        background: rgba(249,115,22,0.18); border: 2px dashed #F97316;
      }
      .dotc { width: 19px; height: 19px; border-radius: 50%; }
      .quick-strip {
        position: absolute; top: 758px; left: 66px; right: 66px;
        background: rgba(255,255,255,0.94); border-radius: 30px;
        padding: 20px 24px 24px; text-align: center;
        box-shadow: 0 10px 24px rgba(13,43,107,0.08);
        border: 3px solid #E2E8F0;
      }
      .quick-strip .lbl { font-size: 20px; font-weight: 800; color: #0D2B6B; margin-bottom: 14px; }
      .q-row { display: flex; justify-content: center; gap: 8px; flex-wrap: nowrap; }
      .q-num {
        width: 42px; height: 42px; border-radius: 50%; flex-shrink: 0;
        display: flex; align-items: center; justify-content: center;
        font-size: 19px; font-weight: 900; color: #FFF;
      }
    """

    def make_dots(n: int, is_even: bool) -> str:
        col = "#0EA5E9" if is_even else "#F97316"
        pairs = n // 2
        rem = n % 2
        out = ""
        for _ in range(pairs):
            out += f'<span class="pair"><span class="dotc" style="background:{col}"></span><span class="dotc" style="background:{col}"></span></span>'
        if rem:
            out += f'<span class="solo"><span class="dotc" style="background:#EA580C"></span></span>'
        return out

    odd_rows = "".join(
        f'<div class="num-row" style="border:3px solid #FDBA74">'
        f'<div class="badge" style="background:#F97316">{n}</div>'
        f'<div class="dots">{make_dots(n, False)}</div></div>'
        for n in [1, 3, 5, 7, 9]
    )
    even_rows = "".join(
        f'<div class="num-row" style="border:3px solid #7DD3FC">'
        f'<div class="badge" style="background:#0D2B6B">{n}</div>'
        f'<div class="dots">{make_dots(n, True)}</div></div>'
        for n in [2, 4, 6, 8, 10]
    )
    strip_1_20 = "".join(
        f'<div class="q-num" style="background:{"#0D2B6B" if i % 2 == 0 else "#F97316"}">{i}</div>'
        for i in range(1, 21)
    )
    body = f"""
      {_bg_img("p02_odd_even.jpg")}
      <div class="title-block">
        <div class="title">Odd &amp; Even Numbers</div>
        <div class="subtitle">Count in pairs to see if everyone has a buddy!</div>
      </div>
      <div class="rule-row">
        <div class="rule-pill" style="background:#FFF7ED;border:3px solid #F97316">
          <h3 style="color:#EA580C">ODD NUMBERS</h3>
          <p style="color:#7C2D12">1 left alone! &nbsp;•&nbsp; Ends in 1, 3, 5, 7, 9</p>
        </div>
        <div class="rule-pill" style="background:#EFF6FF;border:3px solid #0D2B6B">
          <h3 style="color:#0D2B6B">EVEN NUMBERS</h3>
          <p style="color:#1E3A8A">Everyone has a buddy! &nbsp;•&nbsp; Ends in 0, 2, 4, 6, 8</p>
        </div>
      </div>
      <div class="cols">
        <div class="col-stack">{odd_rows}</div>
        <div class="col-stack">{even_rows}</div>
      </div>
      <div class="quick-strip">
        <div class="lbl">Numbers 1 to 20 — Spot the Pattern! (Orange = Odd &nbsp;•&nbsp; Navy = Even)</div>
        <div class="q-row">{strip_1_20}</div>
      </div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 3. Near & Far (Perspective Scene)
# ---------------------------------------------------------------------------
def poster_03_near_far() -> str:
    extra = """
      .tag {
        position: absolute; display: inline-flex; flex-direction: column; align-items: center;
        padding: 12px 26px; border-radius: 26px;
        box-shadow: 0 10px 26px rgba(13,43,107,0.18);
        border: 4px solid #FFFFFF;
      }
      .tag b { font-size: 40px; font-weight: 900; line-height: 1; letter-spacing: 0.02em; }
      .tag span { font-size: 18px; font-weight: 700; margin-top: 4px; }
      .mini-tag {
        position: absolute; padding: 7px 18px; border-radius: 999px;
        font-size: 20px; font-weight: 900; color: #FFFFFF;
        box-shadow: 0 6px 14px rgba(0,0,0,0.16); border: 3px solid #FFF;
      }
    """
    body = f"""
      {_bg_img("p03_near_far.jpg")}
      <div class="title-block" style="top:72px">
        <div class="title" style="color:#0D2B6B;text-shadow:0 3px 0 rgba(255,255,255,0.85)">Near &amp; Far</div>
        <div class="subtitle" style="color:#0369A1;background:rgba(255,255,255,0.78);display:inline-block;padding:5px 22px;border-radius:999px">Things near us look BIG &bull; Things far away look SMALL!</div>
      </div>
      <!-- Far badge -->
      <div class="tag" style="top:365px;right:88px;background:#0EA5E9;color:#FFF">
        <b>FAR</b><span>Looks small &amp; distant</span>
      </div>
      <!-- Near badge -->
      <div class="tag" style="bottom:112px;left:64px;background:#F97316;color:#FFF">
        <b>NEAR</b><span>Looks big &amp; close!</span>
      </div>
      <div class="mini-tag" style="top:492px;left:656px;background:#0D2B6B;font-size:17px">Far Balloon</div>
      <div class="mini-tag" style="top:720px;left:692px;background:#0284C7;font-size:17px">Far Car</div>
      <div class="mini-tag" style="bottom:356px;left:368px;background:#DC2626">Near Car</div>
      <div class="mini-tag" style="bottom:320px;right:56px;background:#16A34A">Near Flower</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 4. Phonics Song (A–Z Sing-Along Trail)
# ---------------------------------------------------------------------------
def poster_04_phonics_song() -> str:
    items = [
        ("A", "/a/", "ant", "#EF4444"), ("B", "/b/", "bat", "#F97316"), ("C", "/c/", "cat", "#F59E0B"),
        ("D", "/d/", "dog", "#16A34A"), ("E", "/e/", "egg", "#0EA5E9"), ("F", "/f/", "fan", "#0D2B6B"),
        ("G", "/g/", "gap", "#9333EA"), ("H", "/h/", "hat", "#EC4899"), ("I", "/i/", "ink", "#EF4444"),
        ("J", "/j/", "jam", "#F97316"), ("K", "/k/", "kid", "#F59E0B"), ("L", "/l/", "log", "#16A34A"),
        ("M", "/m/", "map", "#0EA5E9"), ("N", "/n/", "net", "#0D2B6B"), ("O", "/o/", "owl", "#9333EA"),
        ("P", "/p/", "pen", "#EC4899"), ("Q", "/q/", "quiz", "#EF4444"), ("R", "/r/", "rug", "#F97316"),
        ("S", "/s/", "sun", "#F59E0B"), ("T", "/t/", "top", "#16A34A"), ("U", "/u/", "up", "#0EA5E9"),
        ("V", "/v/", "van", "#0D2B6B"), ("W", "/w/", "web", "#9333EA"), ("X", "/x/", "box", "#EC4899"),
        ("Y", "/y/", "yak", "#EF4444"), ("Z", "/z/", "zip", "#16A34A"),
    ]
    extra = """
      .staff-wrap {
        position: absolute; top: 210px; left: 76px; right: 76px; bottom: 138px;
        display: flex; flex-direction: column; justify-content: space-between;
      }
      .staff-row {
        position: relative; display: flex; justify-content: center; gap: 16px;
        align-items: center;
      }
      .staff-row::before {
        content: ""; position: absolute; left: 10px; right: 10px; top: 50%;
        height: 4px; background: repeating-linear-gradient(90deg, rgba(13,43,107,0.16) 0 10px, transparent 10px 18px);
        z-index: 0;
      }
      .note-pill {
        position: relative; z-index: 1; width: 160px; height: 148px;
        background: rgba(255,255,255,0.92); border-radius: 34px;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        box-shadow: 0 7px 18px rgba(13,43,107,0.08);
        border: 3.5px solid var(--c);
      }
      .note-pill .ltr { font-size: 56px; font-weight: 900; line-height: 1; color: var(--c); }
      .note-pill .snd {
        margin-top: 4px; padding: 2px 12px; border-radius: 999px;
        font-size: 20px; font-weight: 800; color: #FFF; background: var(--c);
      }
      .note-pill .wrd { margin-top: 4px; font-size: 20px; font-weight: 700; color: #334155; }
      .sing-tip {
        position: absolute; bottom: 76px; left: 50%; transform: translateX(-50%);
        background: #0D2B6B; color: #FFF; padding: 10px 28px; border-radius: 999px;
        font-size: 20px; font-weight: 800; white-space: nowrap;
        box-shadow: 0 6px 16px rgba(13,43,107,0.18);
      }
    """
    rows = [items[0:6], items[6:12], items[12:18], items[18:23], items[23:26]]
    rows_html = ""
    for r in rows:
        cells = "".join(
            f'<div class="note-pill" style="--c:{c}">'
            f'<div class="ltr">{l}</div><div class="snd">{s}</div><div class="wrd">{w}</div></div>'
            for l, s, w, c in r
        )
        rows_html += f'<div class="staff-row">{cells}</div>'
    body = f"""
      {_bg_img("p04_phonics_song.jpg")}
      <div class="title-block" style="top:76px">
        <div class="title" style="color:#0D2B6B">Phonics Song &bull; A to Z</div>
        <div class="subtitle">Sing the letter sounds: &ldquo;A says /a/ /a/ ant!&rdquo;</div>
      </div>
      <div class="staff-wrap">{rows_html}</div>
      <div class="sing-tip">Clap &bull; Tap &bull; Sing Every Sound Out Loud!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 5. Phonics: Vowels & Sound Blending
# ---------------------------------------------------------------------------
def poster_05_vowels() -> str:
    vowels = [
        ("a", "/a/", "#EF4444", "c", "a", "t", "cat", "mat • hat • bag • jam"),
        ("e", "/e/", "#F97316", "p", "e", "n", "pen", "bed • net • hen • ten"),
        ("i", "/i/", "#16A34A", "p", "i", "g", "pig", "pin • lip • sit • bib"),
        ("o", "/o/", "#0EA5E9", "d", "o", "g", "dog", "pot • box • mop • fox"),
        ("u", "/u/", "#9333EA", "s", "u", "n", "sun", "cup • bus • rug • mug"),
    ]
    extra = """
      .v-badges {
        position: absolute; top: 205px; left: 90px; right: 90px;
        display: flex; justify-content: center; gap: 28px;
      }
      .v-orb {
        width: 150px; height: 150px; border-radius: 50%;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        color: #FFF; box-shadow: 0 12px 24px rgba(0,0,0,0.12);
        border: 6px solid #FFFFFF;
      }
      .v-orb b { font-size: 74px; font-weight: 900; line-height: 0.95; }
      .v-orb span { font-size: 20px; font-weight: 700; opacity: 0.95; margin-top: 2px; }
      .blend-list {
        position: absolute; top: 388px; left: 78px; right: 78px;
        display: flex; flex-direction: column; gap: 18px;
      }
      .blend-row {
        display: flex; align-items: center; justify-content: space-between;
        background: rgba(255,255,255,0.92); border-radius: 999px;
        padding: 14px 28px 14px 18px;
        box-shadow: 0 8px 20px rgba(13,43,107,0.08);
        border: 3px solid var(--c);
      }
      .eq { display: flex; align-items: center; gap: 12px; }
      .tile {
        width: 72px; height: 72px; border-radius: 20px;
        display: flex; align-items: center; justify-content: center;
        font-size: 42px; font-weight: 900; color: #0D2B6B; background: #F1F5F9;
      }
      .tile.v { background: var(--c); color: #FFF; border-radius: 50%; }
      .op { font-size: 32px; font-weight: 900; color: #94A3B8; }
      .word-out {
        padding: 8px 26px; border-radius: 999px;
        background: var(--c); color: #FFF;
        font-size: 44px; font-weight: 900; letter-spacing: 0.02em;
        min-width: 145px; text-align: center;
      }
      .more {
        font-size: 24px; font-weight: 800; color: #334155; text-align: right; min-width: 280px;
      }
      .footer-tip {
        position: absolute; bottom: 86px; left: 50%; transform: translateX(-50%);
        font-size: 24px; font-weight: 800; color: #0D2B6B;
        background: #FEF08A; padding: 10px 30px; border-radius: 999px;
        white-space: nowrap; box-shadow: 0 6px 14px rgba(0,0,0,0.08);
      }
    """
    orbs = "".join(
        f'<div class="v-orb" style="background:{c}"><b>{v}</b><span>{snd}</span></div>'
        for v, snd, c, *_ in vowels
    )
    rows_html = "".join(
        f'<div class="blend-row" style="--c:{c}">'
        f'<div class="eq">'
        f'<div class="tile">{c1}</div><span class="op">+</span>'
        f'<div class="tile v">{v}</div><span class="op">+</span>'
        f'<div class="tile">{c2}</div><span class="op" style="color:{c}">&rarr;</span>'
        f'<div class="word-out">{w}</div>'
        f'</div>'
        f'<div class="more">{more}</div></div>'
        for v, _, c, c1, _, c2, w, more in vowels
    )
    body = f"""
      <div class="bg-svg">{art.FELT_BG_SVG}</div>
      <div class="title-block">
        <div class="title">Vowels &amp; Sound Blending</div>
        <div class="subtitle">Meet the 5 Magic Vowels &amp; Blend Your First Words!</div>
      </div>
      <div class="v-badges">{orbs}</div>
      <div class="blend-list">{rows_html}</div>
      <div class="footer-tip">Say each sound slowly &bull; Slide them together &bull; Read the word!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 6. Magic Words & Polite Habits (100% English-only)
# ---------------------------------------------------------------------------
def poster_06_magic_words() -> str:
    words = [
        ("Please", "When you ask nicely", "#F97316", "top:226px;left:108px;transform:rotate(-2deg)"),
        ("Thank You", "When someone helps you", "#F43F5E", "top:216px;right:108px;transform:rotate(2deg)"),
        ("Sorry", "When you make a mistake", "#0EA5E9", "top:418px;left:74px;transform:rotate(1.5deg)"),
        ("Excuse Me", "To pass or get attention", "#16A34A", "top:410px;right:74px;transform:rotate(-1.5deg)"),
        ("May I?", "Before taking or entering", "#0D2B6B", "top:618px;left:102px;transform:rotate(-1.5deg)"),
        ("You&rsquo;re Welcome", "When someone thanks you", "#EAB308", "top:612px;right:102px;transform:rotate(2deg)"),
        ("Good Morning!", "Greet everyone with a big smile", "#9333EA", "top:824px;left:50%;transform:translateX(-50%)"),
    ]
    icon_keys = ["Please", "Thank You", "Sorry", "Excuse Me", "May I?", "Welcome", "Welcome"]
    extra = """
      .mw-cloud {
        position: absolute; width: 472px;
        display: flex; align-items: center; gap: 20px;
        background: rgba(255,255,255,0.95);
        padding: 20px 26px; border-radius: 56px;
        border: 4px solid var(--c);
        box-shadow: 0 12px 28px rgba(13,43,107,0.1);
      }
      .mw-cloud.wide { width: 650px; justify-content: center; }
      .mw-ico { width: 92px; height: 92px; flex-shrink: 0; }
      .mw-ico svg { width: 100%; height: 100%; }
      .mw-txt b { display: block; font-size: 38px; font-weight: 900; color: var(--c); line-height: 1.05; }
      .mw-txt span { display: block; font-size: 20px; font-weight: 600; color: #475569; margin-top: 4px; }
      .mw-note {
        position: absolute; bottom: 88px; left: 50%; transform: translateX(-50%);
        font-size: 22px; font-weight: 800; color: #0D2B6B;
        white-space: nowrap;
      }
    """
    clouds = ""
    for (label, desc, col, pos), ik in zip(words, icon_keys):
        wide = " wide" if "Morning" in label else ""
        clouds += (
            f'<div class="mw-cloud{wide}" style="{pos};--c:{col}">'
            f'<div class="mw-ico">{art.MAGIC_ICONS[ik]}</div>'
            f'<div class="mw-txt"><b>{label}</b><span>{desc}</span></div></div>'
        )
    body = f"""
      {_bg_img("p06_magic_words.jpg")}
      <div class="title-block" style="top:84px">
        <div class="title">Magic Words</div>
        <div class="subtitle">Kind words make every single day brighter!</div>
      </div>
      {clouds}
      <div class="mw-note">Use a magic word today &amp; watch someone smile!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 7. Opposites World
# ---------------------------------------------------------------------------
def poster_07_opposites() -> str:
    pairs = [
        ("up_down", "UP", "DOWN", "#0D2B6B", "#F97316"),
        ("hot_cold", "HOT", "COLD", "#EA580C", "#0EA5E9"),
        ("fast_slow", "FAST", "SLOW", "#EF4444", "#16A34A"),
        ("day_night", "DAY", "NIGHT", "#0284C7", "#0D2B6B"),
        ("open_close", "OPEN", "CLOSE", "#16A34A", "#B45309"),
        ("full_empty", "FULL", "EMPTY", "#0284C7", "#64748B"),
        ("heavy_light", "HEAVY", "LIGHT", "#1E293B", "#EC4899"),
        ("wet_dry", "WET", "DRY", "#0EA5E9", "#EA580C"),
    ]
    extra = """
      .opp-grid {
        position: absolute; top: 215px; left: 108px; right: 108px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 22px 28px;
      }
      .opp-card {
        background: rgba(255,255,255,0.92); border-radius: 34px;
        padding: 18px 20px; display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 8px 22px rgba(13,43,107,0.08);
        border: 3px solid #E2E8F0;
      }
      .opp-half { display: flex; flex-direction: column; align-items: center; width: 170px; }
      .opp-half svg { width: 112px; height: 112px; }
      .opp-half b { margin-top: 8px; font-size: 24px; font-weight: 900; letter-spacing: 0.04em; }
      .vs {
        width: 44px; height: 44px; border-radius: 50%; background: #FEF08A;
        display: flex; align-items: center; justify-content: center;
        font-size: 18px; font-weight: 900; color: #713F12; flex-shrink: 0;
      }
    """
    cards = ""
    for key, l1, l2, c1, c2 in pairs:
        s1, s2 = art.OPPOSITE_SCENES[key]
        cards += (
            f'<div class="opp-card">'
            f'<div class="opp-half">{s1}<b style="color:{c1}">{l1}</b></div>'
            f'<div class="vs">&harr;</div>'
            f'<div class="opp-half">{s2}<b style="color:{c2}">{l2}</b></div></div>'
        )
    body = f"""
      {_bg_img("p07_opposites.jpg")}
      <div class="title-block" style="top:92px">
        <div class="title" style="font-size:66px">Opposites World</div>
        <div class="subtitle">Two words that are totally different!</div>
      </div>
      <div class="opp-grid">{cards}</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 8. Days of the Week & Seasons
# ---------------------------------------------------------------------------
def poster_08_days_seasons() -> str:
    days = [
        ("1", "Sunday", "#EF4444"), ("2", "Monday", "#F97316"), ("3", "Tuesday", "#F59E0B"),
        ("4", "Wednesday", "#16A34A"), ("5", "Thursday", "#0EA5E9"), ("6", "Friday", "#0D2B6B"),
        ("7", "Saturday", "#9333EA"),
    ]
    seasons = [
        ("SPRING", "Flowers bloom &amp; breezes blow", "#EC4899", "#FDF2F8",
         '<svg viewBox="0 0 80 80"><circle cx="40" cy="22" r="14" fill="#F472B6"/><circle cx="57" cy="35" r="14" fill="#F472B6"/><circle cx="50" cy="56" r="14" fill="#F472B6"/><circle cx="30" cy="56" r="14" fill="#F472B6"/><circle cx="23" cy="35" r="14" fill="#F472B6"/><circle cx="40" cy="40" r="11" fill="#FACC15"/></svg>'),
        ("SUMMER", "Bright sun &amp; yummy mangoes", "#F59E0B", "#FFFBEB",
         '<svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="19" fill="#FACC15"/><g stroke="#F97316" stroke-width="5" stroke-linecap="round"><line x1="40" y1="8" x2="40" y2="16"/><line x1="40" y1="64" x2="40" y2="72"/><line x1="8" y1="40" x2="16" y2="40"/><line x1="64" y1="40" x2="72" y2="40"/><line x1="17" y1="17" x2="23" y2="23"/><line x1="57" y1="57" x2="63" y2="63"/><line x1="63" y1="17" x2="57" y2="23"/><line x1="23" y1="57" x2="17" y2="63"/></g></svg>'),
        ("MONSOON", "Rainclouds, frogs &amp; umbrellas", "#0EA5E9", "#F0F9FF",
         '<svg viewBox="0 0 80 80"><path d="M16 42 Q18 16 40 16 Q62 16 64 42 Z" fill="#0EA5E9"/><path d="M40 42 L40 60 Q40 68 32 68" fill="none" stroke="#0D2B6B" stroke-width="5" stroke-linecap="round"/><path d="M22 54 C19 60 19 64 22 66 C25 64 25 60 22 54Z" fill="#38BDF8"/><path d="M58 52 C55 58 55 62 58 64 C61 62 61 58 58 52Z" fill="#38BDF8"/></svg>'),
        ("WINTER", "Cool mornings &amp; cosy sweaters", "#0D2B6B", "#EFF6FF",
         '<svg viewBox="0 0 80 80"><g stroke="#3B82F6" stroke-width="5" stroke-linecap="round"><line x1="40" y1="12" x2="40" y2="68"/><line x1="12" y1="40" x2="68" y2="40"/><line x1="20" y1="20" x2="60" y2="60"/><line x1="60" y1="20" x2="20" y2="60"/></g><circle cx="40" cy="40" r="8" fill="#BAE6FD"/></svg>'),
    ]
    extra = """
      .sec-label {
        position: absolute; left: 50%; transform: translateX(-50%);
        padding: 6px 26px; border-radius: 999px; font-size: 20px; font-weight: 900;
        letter-spacing: 0.06em; color: #FFF;
      }
      .days-wrap {
        position: absolute; top: 256px; left: 62px; right: 62px;
        display: flex; flex-wrap: wrap; justify-content: center; gap: 16px 16px;
      }
      .day-pill {
        display: flex; align-items: center; gap: 10px;
        background: rgba(255,255,255,0.95); padding: 12px 22px 12px 12px;
        border-radius: 999px; border: 4px solid var(--c);
        box-shadow: 0 8px 18px rgba(13,43,107,0.08);
      }
      .day-pill .dn {
        width: 44px; height: 44px; border-radius: 50%; background: var(--c);
        color: #FFF; font-size: 24px; font-weight: 900;
        display: flex; align-items: center; justify-content: center;
      }
      .day-pill b { font-size: 26px; font-weight: 900; color: #0D2B6B; white-space: nowrap; }
      .ytt {
        position: absolute; top: 444px; left: 50%; transform: translateX(-50%);
        font-size: 22px; font-weight: 800; color: #475569;
        background: rgba(255,255,255,0.94); padding: 10px 30px; border-radius: 999px;
        border: 2.5px solid #E2E8F0; white-space: nowrap;
        box-shadow: 0 6px 14px rgba(0,0,0,0.06);
      }
      .seasons-grid {
        position: absolute; top: 584px; left: 128px; right: 128px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 22px;
      }
      .sea-card {
        border-radius: 36px; padding: 20px 26px;
        display: flex; align-items: center; gap: 20px;
        border: 4px solid var(--c);
        box-shadow: 0 10px 24px rgba(13,43,107,0.08);
      }
      .sea-card svg { width: 96px; height: 96px; flex-shrink: 0; }
      .sea-card b { display: block; font-size: 32px; font-weight: 900; color: var(--c); }
      .sea-card span { display: block; font-size: 19px; font-weight: 600; color: #334155; margin-top: 4px; }
    """
    days_html = "".join(
        f'<div class="day-pill" style="--c:{c}"><div class="dn">{i}</div><b>{d}</b></div>'
        for i, d, c in days
    )
    sea_html = "".join(
        f'<div class="sea-card" style="--c:{c};background:{bg}">{ico}<div><b>{n}</b><span>{desc}</span></div></div>'
        for n, desc, c, bg, ico in seasons
    )
    body = f"""
      {_bg_img("p08_days_seasons.jpg")}
      <div class="title-block" style="top:84px">
        <div class="title" style="font-size:66px">Days &amp; Seasons</div>
        <div class="subtitle">7 Days Make a Week &bull; 4 Seasons Around the Year!</div>
      </div>
      <div class="sec-label" style="top:202px;background:#0D2B6B">7 DAYS OF THE WEEK</div>
      <div class="days-wrap">{days_html}</div>
      <div class="ytt">Yesterday &nbsp;&rarr;&nbsp; <b style="color:#F97316">TODAY</b> &nbsp;&rarr;&nbsp; Tomorrow</div>
      <div class="sec-label" style="top:534px;background:#F97316">4 SEASONS OF THE YEAR</div>
      <div class="seasons-grid">{sea_html}</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 9. My Feelings & Emotions
# ---------------------------------------------------------------------------
def poster_09_feelings() -> str:
    feelings = [
        ("Happy", "Warm &amp; smiley", "#CA8A04"),
        ("Sad", "It&rsquo;s okay to cry", "#0284C7"),
        ("Angry", "Stop &amp; breathe", "#DC2626"),
        ("Excited", "Ready for fun!", "#EA580C"),
        ("Scared", "Ask for a hug", "#7C3AED"),
        ("Calm", "Peaceful &amp; quiet", "#15803D"),
        ("Proud", "I did my best!", "#DB2777"),
        ("Shy", "Take your time", "#D97706"),
    ]
    extra = """
      .f-grid {
        position: absolute; top: 222px; left: 96px; right: 96px;
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 34px 26px;
      }
      .f-item {
        display: flex; flex-direction: column; align-items: center; text-align: center;
      }
      .f-ring {
        width: 210px; height: 210px; border-radius: 50%;
        padding: 10px; background: rgba(255,255,255,0.92);
        box-shadow: 0 12px 26px rgba(13,43,107,0.09);
      }
      .f-ring svg { width: 100%; height: 100%; display: block; }
      .f-item b { margin-top: 14px; font-size: 32px; font-weight: 900; }
      .f-item span { font-size: 18px; font-weight: 600; color: #475569; margin-top: 3px; }
      .calm-bar {
        position: absolute; bottom: 100px; left: 104px; right: 104px;
        background: rgba(255,255,255,0.92); border-radius: 999px;
        padding: 20px 36px; text-align: center;
        border: 4px solid #86EFAC;
        box-shadow: 0 10px 24px rgba(22,163,74,0.1);
      }
      .calm-bar b { font-size: 28px; font-weight: 900; color: #14532D; }
      .calm-bar span { display: block; font-size: 20px; font-weight: 700; color: #475569; margin-top: 4px; }
    """
    grid = "".join(
        f'<div class="f-item"><div class="f-ring">{art.FEELING_FACES[name]}</div>'
        f'<b style="color:{col}">{name}</b><span>{sub}</span></div>'
        for name, sub, col in feelings
    )
    body = f"""
      {_bg_img("p09_feelings.jpg")}
      <div class="title-block" style="top:86px">
        <div class="title">My Feelings</div>
        <div class="subtitle">Every feeling is okay &mdash; notice it &amp; share it!</div>
      </div>
      <div class="f-grid">{grid}</div>
      <div class="calm-bar">
        <b>When big feelings come:</b>
        <span>1. Take 3 deep breaths &nbsp;&bull;&nbsp; 2. Talk to a grown-up &nbsp;&bull;&nbsp; 3. Get a big hug!</span>
      </div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 10. Good Habits & Handwashing (Golden Corridor Rules + 6-Step Wash)
# ---------------------------------------------------------------------------
def poster_10_good_habits() -> str:
    rules = [
        ("Walking Feet", "Walk calmly in halls", "#0D2B6B", '<path d="M9 19c1.5-2.5 1-6-1-8.5S7 5 9 4c2.5 0 4 2.5 4 5.5 0 2.2-.8 5.5-1.5 9.5M16 20c-.8-3-.5-6 .8-8.2 1.2-2 1.5-4.5 0-5.8-1.8 0-3 2-3.2 4.5"/>'),
        ("Gentle Hands", "Keep hands to yourself", "#16A34A", '<path d="M12 20S5 15.2 5 9.8A4 4 0 0 1 12 7a4 4 0 0 1 7 2.8c0 5.4-7 10.2-7 10.2z"/>'),
        ("Listening Ears", "Listen with kindness", "#F97316", '<path d="M7 10a5 5 0 0 1 10 0c0 3-2 4-2.5 6.5a2.5 2.5 0 0 1-5 0"/>'),
        ("Share & Care", "Take turns & help", "#EC4899", '<circle cx="9" cy="9" r="3"/><circle cx="16" cy="10" r="2.5"/><path d="M3.5 19c0-2.8 2.4-5 5.5-5s5.5 2.2 5.5 5M15.5 14.5c2.2.3 4 2 4 4.5"/>'),
        ("Tidy Up", "Put toys & bags away", "#0EA5E9", '<path d="M4 10h16l-1.6 9.2A2 2 0 0 1 16.4 21H7.6a2 2 0 0 1-2-1.8L4 10zM8 10V7a4 4 0 0 1 8 0v3"/>'),
    ]
    steps = [
        ("1", "Wet Hands", "Clean water", "#0EA5E9"),
        ("2", "Add Soap", "Make bubbles", "#14B8A6"),
        ("3", "Rub Palms", "Nice & foamy", "#16A34A"),
        ("4", "Between Fingers", "Scrub 20 sec!", "#F59E0B"),
        ("5", "Rinse Well", "Wash away germs", "#0284C7"),
        ("6", "Dry Hands", "Use a clean towel", "#0D2B6B"),
    ]
    extra = """
      .sec-tag {
        position: absolute; left: 50%; transform: translateX(-50%);
        padding: 7px 28px; border-radius: 999px; color: #FFF;
        font-size: 20px; font-weight: 900; letter-spacing: 0.06em;
      }
      .rules-row {
        position: absolute; top: 266px; left: 74px; right: 74px;
        display: flex; flex-wrap: wrap; justify-content: center; gap: 18px 20px;
      }
      .rule-card {
        width: 318px; display: flex; align-items: center; gap: 16px;
        background: rgba(255,255,255,0.94); border-radius: 30px;
        padding: 16px 20px; border: 3.5px solid var(--c);
        box-shadow: 0 8px 18px rgba(13,43,107,0.07);
      }
      .rule-ico {
        width: 62px; height: 62px; border-radius: 50%; flex-shrink: 0;
        background: var(--c); display: flex; align-items: center; justify-content: center;
      }
      .rule-card b { display: block; font-size: 24px; font-weight: 900; color: var(--c); }
      .rule-card span { display: block; font-size: 16px; font-weight: 600; color: #475569; margin-top: 2px; }
      .wash-grid {
        position: absolute; top: 612px; left: 96px; right: 96px;
        display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px 26px;
      }
      .wash-card {
        background: rgba(255,255,255,0.95); border-radius: 34px;
        padding: 20px 16px; text-align: center;
        border: 4px solid var(--c);
        box-shadow: 0 8px 20px rgba(13,43,107,0.08);
      }
      .wash-num {
        width: 64px; height: 64px; border-radius: 50%; margin: 0 auto 10px;
        background: var(--c); color: #FFF; font-size: 36px; font-weight: 900;
        display: flex; align-items: center; justify-content: center;
      }
      .wash-card b { display: block; font-size: 26px; font-weight: 900; color: #0D2B6B; }
      .wash-card span { display: block; font-size: 18px; font-weight: 600; color: #475569; margin-top: 4px; }
      .sing-hb {
        position: absolute; bottom: 86px; left: 50%; transform: translateX(-50%);
        background: #DCFCE7; color: #14532D; border: 3px solid #16A34A;
        padding: 10px 28px; border-radius: 999px; font-size: 21px; font-weight: 800;
        white-space: nowrap;
      }
    """
    r_html = "".join(
        f'<div class="rule-card" style="--c:{c}">'
        f'<div class="rule-ico"><svg viewBox="0 0 24 24" width="32" height="32" fill="none" stroke="#FFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">{p}</svg></div>'
        f'<div><b>{t}</b><span>{s}</span></div></div>'
        for t, s, c, p in rules
    )
    w_html = "".join(
        f'<div class="wash-card" style="--c:{c}"><div class="wash-num">{n}</div><b>{t}</b><span>{s}</span></div>'
        for n, t, s, c in steps
    )
    body = f"""
      {_bg_img("p10_good_habits.jpg")}
      <div class="title-block" style="top:80px">
        <div class="title" style="font-size:62px;color:#0F766E">Good Habits &amp; Clean Hands</div>
        <div class="subtitle" style="color:#0EA5E9">Happy, Safe &amp; Healthy Every Single Day!</div>
      </div>
      <div class="sec-tag" style="top:212px;background:#0D2B6B">GOLDEN CORRIDOR RULES</div>
      <div class="rules-row">{r_html}</div>
      <div class="sec-tag" style="top:556px;background:#0D9488">6 EASY HANDWASH STEPS</div>
      <div class="wash-grid">{w_html}</div>
      <div class="sing-hb">Tip: Wash hands before eating, after play &amp; after the washroom!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 11. Community Helpers (7 bespoke portraits over village backdrop)
# ---------------------------------------------------------------------------
def poster_11_community() -> str:
    helpers = [
        ("Doctor", "Helps us stay healthy", "#2563EB"),
        ("Teacher", "Helps us learn &amp; grow", "#D97706"),
        ("Firefighter", "Saves us from fire", "#DC2626"),
        ("Police", "Keeps our town safe", "#1E3A8A"),
        ("Farmer", "Grows our fresh food", "#16A34A"),
        ("Chef", "Cooks yummy meals", "#EA580C"),
        ("Postman", "Brings letters &amp; parcels", "#0284C7"),
    ]
    extra = """
      .h-row-top {
        position: absolute; top: 224px; left: 66px; right: 66px;
        display: flex; justify-content: center; gap: 36px;
      }
      .h-row-bot {
        position: absolute; top: 538px; left: 140px; right: 140px;
        display: flex; justify-content: center; gap: 58px;
      }
      .h-card {
        width: 242px; display: flex; flex-direction: column; align-items: center; text-align: center;
      }
      .h-card svg {
        width: 196px; height: 196px;
        filter: drop-shadow(0 12px 22px rgba(13,43,107,0.14));
      }
      .h-pill {
        margin-top: 12px; background: rgba(255,255,255,0.95);
        padding: 8px 20px; border-radius: 999px; border: 3px solid var(--c);
        box-shadow: 0 5px 14px rgba(0,0,0,0.06);
      }
      .h-pill b { display: block; font-size: 26px; font-weight: 900; color: var(--c); line-height: 1.05; }
      .h-pill span { display: block; font-size: 16px; font-weight: 600; color: #475569; margin-top: 2px; white-space: nowrap; }
    """
    top_h = "".join(
        f'<div class="h-card" style="--c:{c}">{art.HELPER_PORTRAITS[n]}<div class="h-pill"><b>{n}</b><span>{d}</span></div></div>'
        for n, d, c in helpers[:4]
    )
    bot_h = "".join(
        f'<div class="h-card" style="--c:{c}">{art.HELPER_PORTRAITS[n]}<div class="h-pill"><b>{n}</b><span>{d}</span></div></div>'
        for n, d, c in helpers[4:]
    )
    body = f"""
      {_bg_img("p11_community_bg.jpg")}
      <div class="title-block" style="top:84px">
        <div class="title">Community Helpers</div>
        <div class="subtitle">Always say &ldquo;Thank You!&rdquo; to the heroes who help us!</div>
      </div>
      <div class="h-row-top">{top_h}</div>
      <div class="h-row-bot">{bot_h}</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 12. Months of the Year (Separate botanical calendar poster)
# ---------------------------------------------------------------------------
def poster_12_months() -> str:
    months = [
        ("1", "January", "Winter • New Year", "#1D4ED8"),
        ("2", "February", "Winter • Cool Breeze", "#2563EB"),
        ("3", "March", "Spring • Flowers Bloom", "#EC4899"),
        ("4", "April", "Spring • Warm Days", "#F472B6"),
        ("5", "May", "Summer • Sunny &amp; Hot", "#F59E0B"),
        ("6", "June", "Summer • Mangoes", "#F97316"),
        ("7", "July", "Monsoon • Rainy Days", "#0EA5E9"),
        ("8", "August", "Monsoon • Lush Green", "#0284C7"),
        ("9", "September", "Monsoon • Fresh Air", "#16A34A"),
        ("10", "October", "Autumn • Festive Glow", "#EA580C"),
        ("11", "November", "Autumn • Crisp Days", "#D97706"),
        ("12", "December", "Winter • Cosy Nights", "#0D2B6B"),
    ]
    extra = """
      .m-grid {
        position: absolute; top: 238px; left: 84px; right: 84px;
        display: grid; grid-template-columns: repeat(3, 1fr); gap: 38px 26px;
      }
      .m-card {
        background: rgba(255,255,255,0.95); border-radius: 34px;
        padding: 34px 24px; display: flex; align-items: center; gap: 18px;
        border: 4px solid var(--c);
        box-shadow: 0 10px 22px rgba(13,43,107,0.07);
      }
      .m-num {
        width: 68px; height: 68px; border-radius: 50%; flex-shrink: 0;
        background: var(--c); color: #FFF; font-size: 32px; font-weight: 900;
        display: flex; align-items: center; justify-content: center;
      }
      .m-card b { display: block; font-size: 30px; font-weight: 900; color: #0D2B6B; line-height: 1.05; }
      .m-card span { display: block; font-size: 16px; font-weight: 700; color: var(--c); margin-top: 4px; }
      .year-fact {
        position: absolute; bottom: 92px; left: 50%; transform: translateX(-50%);
        display: flex; gap: 24px; align-items: center;
        background: #0D2B6B; color: #FFF; padding: 14px 36px; border-radius: 999px;
        font-size: 24px; font-weight: 800; white-space: nowrap;
        box-shadow: 0 10px 24px rgba(13,43,107,0.18);
      }
      .year-fact .hi { color: #FACC15; }
    """
    cards = "".join(
        f'<div class="m-card" style="--c:{c}"><div class="m-num">{n}</div><div><b>{name}</b><span>{sub}</span></div></div>'
        for n, name, sub, c in months
    )
    body = f"""
      <div class="bg-svg">{art.BOTANICAL_MONTHS_BG_SVG}</div>
      <div class="title-block" style="top:84px">
        <div class="title">Months of the Year</div>
        <div class="subtitle">Count all 12 months that make one wonderful year!</div>
      </div>
      <div class="m-grid">{cards}</div>
      <div class="year-fact"><span class="hi">12 Months</span> = 1 Year &nbsp;&bull;&nbsp; <span class="hi">365 Days</span></div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 13. Healthy Food vs Junk Food (Tiffin-Time Split Mural)
# ---------------------------------------------------------------------------
def poster_13_healthy_junk() -> str:
    extra = """
      .split-hdr {
        position: absolute; top: 206px; left: 58px; right: 58px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 40px;
      }
      .col-banner {
        border-radius: 999px; padding: 14px 24px; text-align: center; color: #FFF;
        box-shadow: 0 10px 22px rgba(0,0,0,0.1);
      }
      .col-banner b { font-size: 32px; font-weight: 900; display: block; line-height: 1.05; }
      .col-banner span { font-size: 18px; font-weight: 700; opacity: 0.95; }
      .food-cols {
        position: absolute; top: 320px; left: 58px; right: 58px;
        display: grid; grid-template-columns: 1fr 1fr; gap: 44px;
      }
      .food-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 22px 20px; }
      .food-item {
        background: rgba(255,255,255,0.92); border-radius: 32px;
        padding: 16px 14px 12px; text-align: center;
        border: 3.5px solid var(--c);
        box-shadow: 0 8px 18px rgba(0,0,0,0.07);
      }
      .food-item svg { width: 132px; height: 112px; display: block; margin: 0 auto; }
      .food-item b { display: block; margin-top: 4px; font-size: 26px; font-weight: 900; color: #0D2B6B; }
      .divider-vs {
        position: absolute; top: 230px; left: 50%; transform: translateX(-50%);
        width: 72px; height: 72px; border-radius: 50%; background: #FACC15;
        color: #0D2B6B; font-size: 26px; font-weight: 900;
        display: flex; align-items: center; justify-content: center;
        border: 6px solid #FFFFFF; box-shadow: 0 8px 18px rgba(0,0,0,0.14);
        z-index: 6;
      }
      .tiffin-note {
        position: absolute; bottom: 86px; left: 50%; transform: translateX(-50%);
        background: rgba(255,255,255,0.94); padding: 10px 32px; border-radius: 999px;
        font-size: 21px; font-weight: 800; color: #14532D; white-space: nowrap;
        box-shadow: 0 6px 16px rgba(0,0,0,0.1);
      }
    """
    h_html = "".join(
        f'<div class="food-item" style="--c:#22C55E">{svg}<b>{n}</b></div>'
        for n, svg in art.FOOD_HEALTHY
    )
    j_html = "".join(
        f'<div class="food-item" style="--c:#FB923C">{svg}<b>{n}</b></div>'
        for n, svg in art.FOOD_JUNK
    )
    body = f"""
      {_bg_img("p13_healthy_junk.jpg")}
      <div class="title-block" style="top:76px">
        <div class="title" style="font-size:62px">Healthy Food vs. Junk Food</div>
        <div class="subtitle">Choose foods that help your brain &amp; body grow strong!</div>
      </div>
      <div class="divider-vs">VS</div>
      <div class="split-hdr">
        <div class="col-banner" style="background:#16A34A"><b>YES! Every Day</b><span>Strong body &bull; Sharp brain</span></div>
        <div class="col-banner" style="background:#EF4444"><b>Only Sometimes!</b><span>Keep treats very small</span></div>
      </div>
      <div class="food-cols">
        <div class="food-grid">{h_html}</div>
        <div class="food-grid">{j_html}</div>
      </div>
      <div class="tiffin-note">Pack a colorful, healthy tiffin every day!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 14. Life Cycle of a Butterfly
# ---------------------------------------------------------------------------
def poster_14_butterfly() -> str:
    positions = [
        "top:248px;left:130px",
        "top:248px;right:130px",
        "top:666px;right:130px",
        "top:666px;left:130px",
    ]
    colors = ["#16A34A", "#CA8A04", "#0284C7", "#F97316"]
    extra = """
      .bf-stage {
        position: absolute; width: 390px;
        display: flex; flex-direction: column; align-items: center; text-align: center;
      }
      .bf-stage svg {
        width: 248px; height: 248px;
        filter: drop-shadow(0 14px 26px rgba(13,43,107,0.12));
      }
      .bf-lbl {
        margin-top: 14px; background: rgba(255,255,255,0.95);
        padding: 10px 28px; border-radius: 999px;
        border: 4px solid var(--c);
        box-shadow: 0 8px 18px rgba(0,0,0,0.07);
      }
      .bf-lbl b { display: block; font-size: 32px; font-weight: 900; color: var(--c); line-height: 1.05; }
      .bf-lbl span { display: block; font-size: 19px; font-weight: 600; color: #475569; margin-top: 3px; }
      .center-badge {
        position: absolute; top: 536px; left: 50%; transform: translate(-50%, -50%);
        width: 170px; height: 170px; border-radius: 50%;
        background: #FEF9C3; border: 6px solid #FACC15;
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        text-align: center; font-size: 23px; font-weight: 900; color: #0D2B6B;
        box-shadow: 0 10px 24px rgba(234,179,8,0.22);
      }
    """
    arrows = """
    <svg class="layer" viewBox="0 0 1200 1200" style="position:absolute;inset:0;pointer-events:none">
      <defs>
        <marker id="arw" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M 0 0 L 10 5 L 0 10 z" fill="#F97316"/>
        </marker>
      </defs>
      <g fill="none" stroke="#F97316" stroke-width="8" stroke-linecap="round" stroke-dasharray="14 14" marker-end="url(#arw)">
        <path d="M512,358 Q600,322 688,358"/>
        <path d="M876,600 L876,646"/>
        <path d="M688,808 Q600,846 512,808"/>
        <path d="M324,650 L324,606"/>
      </g>
    </svg>"""
    stages = ""
    for (title, desc, svg), pos, col in zip(art.BUTTERFLY_STAGES, positions, colors):
        stages += (
            f'<div class="bf-stage" style="{pos};--c:{col}">'
            f'{svg}<div class="bf-lbl"><b>{title}</b><span>{desc}</span></div></div>'
        )
    body = f"""
      {_bg_img("p14_butterfly.jpg")}
      {arrows}
      <div class="title-block" style="top:84px">
        <div class="title" style="font-size:62px;color:#14532D">Life Cycle of a Butterfly</div>
        <div class="subtitle">From tiny egg to soaring colorful wings!</div>
      </div>
      {stages}
      <div class="center-badge"><span>4 Magic<br/>Stages<br/>Repeat!</span></div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 15. Action Words / Verbs
# ---------------------------------------------------------------------------
def poster_15_action_words() -> str:
    actions = [
        ("Jump", "Bounce up high!", "#F97316"),
        ("Clap", "Clap your hands!", "#EC4899"),
        ("Read", "Open a book!", "#0EA5E9"),
        ("Sing", "La la la!", "#9333EA"),
        ("Hop", "On one foot!", "#16A34A"),
        ("Smile", "Show your grin!", "#CA8A04"),
        ("Run", "Fast &amp; safe!", "#EA580C"),
        ("Dance", "Move to music!", "#0284C7"),
    ]
    extra = """
      .act-grid {
        position: absolute; top: 222px; left: 82px; right: 82px;
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 30px 26px;
      }
      .act-card {
        background: rgba(255,255,255,0.95); border-radius: 38px;
        padding: 20px 16px 22px; text-align: center;
        border: 4.5px solid var(--c);
        box-shadow: 0 12px 24px rgba(13,43,107,0.09);
      }
      .act-card svg { width: 162px; height: 162px; display: block; margin: 0 auto; }
      .act-card b { display: block; margin-top: 10px; font-size: 38px; font-weight: 900; color: var(--c); line-height: 1.05; }
      .act-card span { display: block; font-size: 18px; font-weight: 600; color: #475569; margin-top: 4px; }
      .try-pill {
        position: absolute; bottom: 112px; left: 50%; transform: translateX(-50%);
        background: #F97316; color: #FFF; padding: 14px 40px; border-radius: 999px;
        font-size: 28px; font-weight: 900; white-space: nowrap;
        border: 5px solid #FFFFFF;
        box-shadow: 0 10px 24px rgba(249,115,22,0.28);
      }
    """
    cards = "".join(
        f'<div class="act-card" style="--c:{c}">{art.ACTION_ICONS[n]}<b>{n}</b><span>{d}</span></div>'
        for n, d, c in actions
    )
    body = f"""
      {_bg_img("p15_action_words.jpg")}
      <div class="title-block" style="top:84px">
        <div class="title">Action Words</div>
        <div class="subtitle">Verbs are doing words &mdash; read one &amp; act it out!</div>
      </div>
      <div class="act-grid">{cards}</div>
      <div class="try-pill">Stop &amp; Try One Action With Your Friend!</div>
    """
    return _shell(body, extra)


# ---------------------------------------------------------------------------
# 16. 3D Shapes & Telling Time
# ---------------------------------------------------------------------------
def poster_16_shapes_time() -> str:
    extra = """
      .zone-lbl {
        position: absolute; left: 50%; transform: translateX(-50%);
        padding: 6px 26px; border-radius: 999px; color: #FFF;
        font-size: 19px; font-weight: 900; letter-spacing: 0.06em;
      }
      .shapes-row {
        position: absolute; top: 244px; left: 76px; right: 76px;
        display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px 22px;
      }
      .sh-card {
        background: rgba(255,255,255,0.95); border-radius: 28px;
        padding: 12px 18px; display: flex; align-items: center; gap: 16px;
        border: 3.5px solid #E2E8F0;
        box-shadow: 0 8px 18px rgba(13,43,107,0.06);
      }
      .sh-card svg { width: 102px; height: 90px; flex-shrink: 0; }
      .sh-card b { display: block; font-size: 28px; font-weight: 900; color: #0D2B6B; line-height: 1.05; }
      .sh-card span { display: block; font-size: 16px; font-weight: 600; color: #64748B; margin-top: 3px; }
      .clock-zone {
        position: absolute; top: 586px; left: 82px; right: 82px;
        display: flex; align-items: center; justify-content: space-between; gap: 36px;
        background: rgba(255,255,255,0.94); border-radius: 46px;
        padding: 26px 42px; border: 4px solid #FACC15;
        box-shadow: 0 14px 32px rgba(13,43,107,0.09);
      }
      .clock-info { flex: 1; display: flex; flex-direction: column; gap: 14px; }
      .hand-tip {
        display: flex; align-items: center; gap: 14px;
        padding: 12px 20px; border-radius: 22px; font-size: 22px; font-weight: 800;
      }
      .hand-bar { width: 42px; height: 12px; border-radius: 999px; flex-shrink: 0; }
      .mini-clocks {
        display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 4px;
      }
      .mc {
        text-align: center; background: #F8FAFC; border-radius: 20px; padding: 10px 6px;
        border: 2px solid #E2E8F0;
      }
      .mc b { display: block; font-size: 20px; font-weight: 900; color: #0D2B6B; margin-top: 4px; }
      .mc span { display: block; font-size: 13px; font-weight: 700; color: #64748B; }
    """
    sh_html = "".join(
        f'<div class="sh-card">{svg}<div><b>{n}</b><span>{ex}</span></div></div>'
        for n, ex, svg in art.SHAPES_3D
    )
    mini_data = [
        (8, 0, "8:00", "Wake Up"),
        (12, 0, "12:00", "Lunch Time"),
        (3, 30, "3:30", "Play Time"),
        (9, 0, "9:00", "Bedtime"),
    ]
    mc_html = "".join(
        f'<div class="mc">{art.analog_clock_svg(h, m, size=82, mini=True)}<b>{t}</b><span>{lbl}</span></div>'
        for h, m, t, lbl in mini_data
    )
    body = f"""
      <div class="bg-svg">{art.BAUHAUS_BG_SVG}</div>
      <div class="title-block" style="top:80px">
        <div class="title" style="font-size:62px">3D Shapes &amp; Telling Time</div>
        <div class="subtitle">Spot shapes in real life &amp; learn to read the clock!</div>
      </div>
      <div class="zone-lbl" style="top:198px;background:#0D2B6B">3D SHAPES ALL AROUND US</div>
      <div class="shapes-row">{sh_html}</div>
      <div class="zone-lbl" style="top:534px;background:#F97316">HOW TO TELL TIME</div>
      <div class="clock-zone">
        <div style="flex-shrink:0">{art.analog_clock_svg(10, 0, size=340)}</div>
        <div class="clock-info">
          <div class="hand-tip" style="background:#FFF7ED;color:#C2410C">
            <div class="hand-bar" style="background:#F97316;width:30px"></div>
            <span>Short Hand = <b style="color:#EA580C">HOUR</b></span>
          </div>
          <div class="hand-tip" style="background:#EFF6FF;color:#0D2B6B">
            <div class="hand-bar" style="background:#0D2B6B;width:48px"></div>
            <span>Long Hand = <b style="color:#0D2B6B">MINUTES</b></span>
          </div>
          <div style="font-size:20px;font-weight:800;color:#15803D;padding-left:6px">
            Long hand on 12 = &ldquo;O&rsquo;Clock!&rdquo; &nbsp;&bull;&nbsp; On 6 = &ldquo;Half Past!&rdquo;
          </div>
          <div class="mini-clocks">{mc_html}</div>
        </div>
      </div>
    """
    return _shell(body, extra)


ALL_POSTERS = [
    ("01_Parts_of_a_Plant", "Parts of a Plant", poster_01_plant),
    ("02_Odd_and_Even_Numbers", "Odd & Even Numbers", poster_02_odd_even),
    ("03_Near_and_Far", "Near & Far (Perspective Scene)", poster_03_near_far),
    ("04_Phonics_Song_A_to_Z", "Phonics Song (A–Z Sing-Along)", poster_04_phonics_song),
    ("05_Vowels_and_Sound_Blending", "Phonics: Vowels & Sound Blending", poster_05_vowels),
    ("06_Magic_Words", "Magic Words & Polite Habits", poster_06_magic_words),
    ("07_Opposites_World", "Opposites World", poster_07_opposites),
    ("08_Days_and_Seasons", "Days of the Week & Seasons", poster_08_days_seasons),
    ("09_My_Feelings", "My Feelings & Emotions", poster_09_feelings),
    ("10_Good_Habits_and_Handwashing", "Good Habits & Clean Hands", poster_10_good_habits),
    ("11_Community_Helpers", "Community Helpers", poster_11_community),
    ("12_Months_of_the_Year", "Months of the Year", poster_12_months),
    ("13_Healthy_vs_Junk_Food", "Healthy Food vs. Junk Food", poster_13_healthy_junk),
    ("14_Butterfly_Life_Cycle", "Life Cycle of a Butterfly", poster_14_butterfly),
    ("15_Action_Words", "Action Words / Verbs", poster_15_action_words),
    ("16_3D_Shapes_and_Time", "3D Shapes & Telling Time", poster_16_shapes_time),
]
