"""Generate the LAST 2 Creative V2 classroom posters (44x44 in @ 300 DPI JPGs ONLY):
  1. Junior_KG/7_Hindi_Swar_with_Objects_44x44in_300DPI.jpg
  2. Nursery/7_Alphabet_A_to_Z_3_Objects_44x44in_300DPI.jpg

Modes:
  python generate_final_2_posters.py preview
  python generate_final_2_posters.py export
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
ROOT_DIR = SCRIPT_DIR.parent.parent
WORKSPACE_DIR = ROOT_DIR.parent.parent
ITEMS_DIR = ROOT_DIR / "_shared_assets" / "items"
SCRATCH_PREV = Path(r"C:\Users\Dell\.gemini\antigravity\brain\0bf97a1b-e99f-40d0-8599-7d803d188fcb\scratch\final2_previews")
SCRATCH_PREV.mkdir(parents=True, exist_ok=True)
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
.mini-logo img { height: 42px; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(255,255,255,0.9)); }
.mini-footer {
  position: absolute; bottom: 13px; left: 34px; right: 34px; z-index: 40;
  display: flex; align-items: center; justify-content: space-between;
  font-size: 13px; font-weight: 800; letter-spacing: 0.03em;
}
.sticker {
  filter: drop-shadow(0 0 1.5px #fff) drop-shadow(0 0 1.5px #fff) drop-shadow(0 4px 6px rgba(13,43,107,0.14));
}
"""


def html_wrap(title: str, body: str, extra_css: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"/><title>{title}</title><style>{BASE_CSS}{extra_css}</style></head>
<body><div class="canvas">{body}</div></body></html>"""


# ===========================================================================
# 1. JUNIOR KG: Hindi Swar with Objects (All 13 Swar!)
# ===========================================================================
def build_j7_hindi_swar() -> tuple[str, str, str]:
    swars = [
        ("अ", "अनार", "fr_pomegranate", "#E11D48", "#FFF1F2"),
        ("आ", "आम", "fr_mango", "#D97706", "#FFFBEB"),
        ("इ", "इमली", "hi_imli", "#92400E", "#FEFCE8"),
        ("ई", "ईख", "hi_eekh", "#16A34A", "#F0FDF4"),

        ("उ", "उल्लू", "wld_owl", "#7C3AED", "#F5F3FF"),
        ("ऊ", "ऊन", "hi_oon", "#EC4899", "#FDF2F8"),
        ("ऋ", "ऋषि", "hi_rishi", "#EA580C", "#FFF7ED"),
        ("ए", "एड़ी", "hi_edi", "#0284C7", "#F0F9FF"),

        ("ऐ", "ऐनक", "hi_ainak", "#2563EB", "#EFF6FF"),
        ("ओ", "ओखली", "hi_okhli", "#B45309", "#FEF3C7"),
        ("औ", "औरत", "hi_aurat", "#DB2777", "#FDF2F8"),
        ("अं", "अंगूर", "fr_grapes", "#7C3AED", "#F5F3FF"),
    ]
    cards = []
    for i, (ch, word, st, col, soft) in enumerate(swars):
        tilt = ((i * 5) % 7) - 3
        cards.append(f"""
        <div class="sw-c" style="background:{soft}; border-color:{col}55; transform:rotate({tilt*0.55:.1f}deg);">
          <div class="sw-ch hi" style="background:{col};">{ch}</div>
          <img class="sticker sw-pic" src="{item(st)}" alt="{word}"/>
          <div class="sw-w hi" style="color:{NAVY};">{word}</div>
        </div>""")

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 12% 10%, #FDE68A88 0%, transparent 40%),
        radial-gradient(circle at 90% 90%, #FED7AA77 0%, transparent 42%),
        #FFFBF2;
    }
    .frame { position: absolute; inset: 20px; border-radius: 40px; border: 4px solid #F59E0B55; pointer-events: none; z-index: 1; }
    .hdr { text-align: center; padding-top: 26px; position: relative; z-index: 10; }
    .title { font-size: 58px; font-weight: 900; color: #9A3412; line-height: 1.08; text-shadow: 0 3px 0 #fff; }
    .sub { display: inline-block; margin-top: 2px; background: #0D2B6B; color: #FACC15; font-size: 13px; font-weight: 800; letter-spacing: 0.22em; padding: 4px 18px; border-radius: 999px; text-transform: uppercase; }
    .grid {
      position: relative; z-index: 10;
      margin: 22px 44px 0 44px;
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 22px 24px;
    }
    .sw-c {
      position: relative; height: 260px;
      border-radius: 36px 22px 36px 22px;
      border: 4.5px solid;
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      padding: 12px 10px 14px 10px;
      box-shadow: 0 7px 0 rgba(13,43,107,0.06);
    }
    .sw-ch {
      position: absolute; top: -12px; left: -10px;
      width: 68px; height: 68px;
      border-radius: 22px;
      border: 4px solid #fff;
      color: #fff; font-size: 38px; font-weight: 900;
      display: flex; align-items: center; justify-content: center;
      box-shadow: 0 5px 0 rgba(13,43,107,0.14);
      z-index: 4;
    }
    .sw-pic { width: 158px; height: 158px; object-fit: contain; margin-top: 18px; }
    .sw-w {
      font-size: 29px; font-weight: 800;
      background: rgba(255,255,255,0.92);
      padding: 2px 20px; border-radius: 999px;
      box-shadow: 0 2px 6px rgba(13,43,107,0.08);
    }
    .ah-bar {
      position: relative; z-index: 10;
      margin: 22px auto 0 auto;
      width: 390px; height: 84px;
      background: linear-gradient(90deg, #FEF3C7, #FDE68A);
      border: 4px solid #F59E0B;
      border-radius: 999px;
      display: flex; align-items: center; justify-content: center; gap: 18px;
      box-shadow: 0 7px 0 rgba(217,119,6,0.22);
    }
    .ah-ch { width: 64px; height: 64px; border-radius: 50%; background: #EA580C; color: #fff; font-size: 34px; font-weight: 900; display: flex; align-items: center; justify-content: center; }
    .ah-tx { font-size: 28px; font-weight: 900; color: #9A3412; }
    .mini-logo { top: 32px; left: 38px; }
    """
    body = f"""
    <div class="frame"></div>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title hi">हिन्दी स्वर</div>
      <div class="sub">Hindi Vowels With Pictures</div>
    </div>
    <div class="grid">{"".join(cards)}</div>
    <div class="ah-bar">
      <div class="ah-ch hi">अः</div>
      <div class="ah-tx hi">खाली! (बोलो, सीखो)</div>
    </div>
    <div class="mini-footer" style="color:#9A3412; bottom:26px;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "Junior_KG", "7_Hindi_Swar_with_Objects_44x44in_300DPI.jpg", html_wrap("Hindi Swar", body, extra_css)


# ===========================================================================
# 2. NURSERY: A to Z with 3 Objects Each (78 Crisp Illustrated Objects!)
# ===========================================================================
def build_n7_az3() -> tuple[str, str, str]:
    # (Upper, lower, color, tint, [(label, stem), (label, stem), (label, stem)])
    data = [
        ("A", "a", "#EF4444", "#FEF2F2", [("Apple", "az_a_apple"), ("Ant", "az2_ant"), ("Airplane", "tr_airplane")]),
        ("B", "b", "#0EA5E9", "#F0F9FF", [("Ball", "az_b_ball"), ("Bus", "tr_bus"), ("Bear", "wld_bear")]),
        ("C", "c", "#F97316", "#FFF7ED", [("Cat", "az_c_cat"), ("Cow", "dom_cow"), ("Car", "num_4_car")]),
        ("D", "d", "#D97706", "#FFFBEB", [("Dog", "az_d_dog"), ("Duck", "dom_duck"), ("Deer", "wld_deer")]),

        ("E", "e", "#64748B", "#F8FAFC", [("Elephant", "az_e_elephant"), ("Egg", "sh_oval_egg"), ("Eagle", "az2_eagle")]),
        ("F", "f", "#EA580C", "#FFF7ED", [("Fish", "az_f_fish"), ("Fox", "wld_fox"), ("Flower", "num_6_flower")]),
        ("G", "g", "#8B5CF6", "#F5F3FF", [("Grapes", "az_g_grapes"), ("Giraffe", "wld_giraffe"), ("Goat", "dom_goat")]),
        ("H", "h", "#0284C7", "#F0F9FF", [("Hat", "az_h_hat"), ("Horse", "dom_horse"), ("Hen", "dom_hen")]),

        ("I", "i", "#EC4899", "#FDF2F8", [("Ice Cream", "az_i_icecream"), ("Igloo", "az2_igloo"), ("Ink", "az2_ink")]),
        ("J", "j", "#2563EB", "#EFF6FF", [("Jug", "az_j_jug"), ("Jam", "az2_jam"), ("Jeep", "az2_jeep")]),
        ("K", "k", "#14B8A6", "#F0FDFA", [("Kite", "az_k_kite"), ("Key", "az2_key"), ("Kangaroo", "wld_kangaroo")]),
        ("L", "l", "#D97706", "#FFFBEB", [("Lion", "az_l_lion"), ("Lotus", "fl_lotus"), ("Ladybug", "num_10_ladybug")]),

        ("M", "m", "#EA580C", "#FFF7ED", [("Mango", "az_m_mango"), ("Monkey", "wld_monkey"), ("Marigold", "fl_marigold")]),
        ("N", "n", "#92400E", "#FEFCE8", [("Nest", "az_n_nest"), ("Net", "az2_net"), ("Nut", "az2_nut")]),
        ("O", "o", "#F97316", "#FFF7ED", [("Orange", "az_o_orange"), ("Owl", "wld_owl"), ("Onion", "vg_onion")]),
        ("P", "p", "#16A34A", "#F0FDF4", [("Parrot", "az_p_parrot"), ("Panda", "wld_panda"), ("Pig", "dom_pig")]),

        ("Q", "q", "#7C3AED", "#F5F3FF", [("Queen", "az_q_queen"), ("Quill", "az2_quill"), ("Quilt", "az2_quilt")]),
        ("R", "r", "#DB2777", "#FDF2F8", [("Rabbit", "az_r_rabbit"), ("Rose", "fl_rose"), ("Rocket", "tr_rocket")]),
        ("S", "s", "#EAB308", "#FEFCE8", [("Sun", "az_s_sun"), ("Sheep", "dom_sheep"), ("Ship", "tr_ship")]),
        ("T", "t", "#F97316", "#FFF7ED", [("Tiger", "az_t_tiger"), ("Train", "tr_train"), ("Truck", "tr_truck")]),

        ("U", "u", "#2563EB", "#EFF6FF", [("Umbrella", "az_u_umbrella"), ("Unicorn", "az2_unicorn"), ("Urn", "az2_urn")]),
        ("V", "v", "#CA8A04", "#FEFCE8", [("Van", "az_v_van"), ("Vase", "az2_vase"), ("Violin", "az2_violin")]),
        ("W", "w", "#0EA5E9", "#F0F9FF", [("Watch", "az_w_watch"), ("Whale", "az2_whale"), ("Watermelon", "fr_watermelon")]),
        ("X", "x", "#9333EA", "#F5F3FF", [("Xylophone", "az_x_xylophone"), ("X-mas Tree", "az2_xmas_tree"), ("X-ray", "az2_xray")]),

        ("Y", "y", "#78350F", "#FEF3C7", [("Yak", "az_y_yak"), ("Yacht", "az2_yacht"), ("Yo-Yo", "az2_yoyo")]),
        ("Z", "z", "#0D2B6B", "#EFF6FF", [("Zebra", "az_z_zebra"), ("Zip", "az2_zip"), ("Zero", "az2_zero")]),
    ]

    def tile(up, lo, col, tint, objs, big=False):
        o_html = "".join(
            f'<div class="ob"><img class="sticker" src="{item(st)}" alt="{lbl}"/><span>{lbl}</span></div>'
            for lbl, st in objs
        )
        cls = "azt azt-big" if big else "azt"
        return f"""
        <div class="{cls}" style="background:{tint}; border-color:{col}55;">
          <div class="az-lt" style="color:{col};">{up}<small>{lo}</small></div>
          <div class="az-objs">{o_html}</div>
        </div>"""

    main_grid = "".join(tile(*d) for d in data[:24])
    last_row = f"""
    <div class="bot-row">
      <img class="mascot" src="{uri(BOY_PNG)}" alt="Boy"/>
      {tile(*data[24], big=True)}
      {tile(*data[25], big=True)}
      <img class="mascot" src="{uri(GIRL_PNG)}" alt="Girl"/>
    </div>"""

    extra_css = """
    .canvas {
      background:
        radial-gradient(circle at 10% 10%, #FEF08A66 0%, transparent 38%),
        radial-gradient(circle at 90% 12%, #BAE6FD66 0%, transparent 38%),
        linear-gradient(180deg, #FFFDF5 0%, #F0F9FF 82%, #DCFCE7 100%);
    }
    .hdr { text-align: center; padding-top: 18px; position: relative; z-index: 10; }
    .title { font-size: 56px; font-weight: 900; color: #0D2B6B; letter-spacing: -0.03em; line-height: 1; text-shadow: 0 3px 0 #fff; }
    .title span { color: #F97316; }
    .sub { display: inline-block; margin-top: 5px; background: #0D2B6B; color: #FACC15; font-size: 13px; font-weight: 800; letter-spacing: 0.2em; padding: 4px 16px; border-radius: 999px; text-transform: uppercase; }
    .grid {
      position: relative; z-index: 10;
      margin: 10px 26px 0 26px;
      display: grid; grid-template-columns: repeat(4, 1fr); gap: 9px 12px;
    }
    .azt {
      height: 138px;
      border-radius: 22px 14px 22px 14px;
      border: 3px solid;
      padding: 6px 8px 6px 8px;
      display: flex; align-items: center; gap: 4px;
      box-shadow: 0 4px 0 rgba(13,43,107,0.06);
    }
    .azt-big { width: 344px; height: 148px; border-width: 4px; padding: 8px 12px; }
    .az-lt {
      width: 58px; flex: 0 0 58px;
      text-align: center;
      font-size: 36px; font-weight: 900; line-height: 0.9;
    }
    .az-lt small { display: block; font-size: 27px; font-weight: 800; opacity: 0.85; }
    .azt-big .az-lt { width: 68px; flex: 0 0 68px; font-size: 42px; }
    .az-objs { flex: 1; display: grid; grid-template-columns: repeat(3, 1fr); gap: 3px; height: 100%; align-items: center; }
    .ob { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100%; gap: 2px; }
    .ob img { width: 62px; height: 64px; object-fit: contain; }
    .azt-big .ob img { width: 72px; height: 74px; }
    .ob span {
      font-size: 11px; font-weight: 800; color: #0D2B6B;
      text-align: center; line-height: 1.05; white-space: nowrap;
      letter-spacing: -0.02em;
    }
    .azt-big .ob span { font-size: 12.5px; }
    .bot-row {
      position: relative; z-index: 12;
      margin: 10px 44px 0 44px;
      display: flex; align-items: flex-end; justify-content: space-between;
      height: 152px;
    }
    .mascot { height: 146px; object-fit: contain; filter: drop-shadow(0 8px 12px rgba(13,43,107,0.14)); }
    .mini-logo { top: 18px; left: 26px; }
    .mini-logo img { height: 38px; }
    """
    body = f"""
    <svg style="position:absolute;inset:0;z-index:0;" viewBox="0 0 1200 1200">
      <path d="M0,1095 Q320,1055 640,1095 T1200,1075 L1200,1200 L0,1200 Z" fill="#86EFAC" opacity="0.65"/>
    </svg>
    <div class="mini-logo"><img src="{uri(LOGO_NO_R)}" alt="H&G"/></div>
    <div class="hdr">
      <div class="title"><span>A</span> to <span>Z</span> — 3 Words Each</div>
      <div class="sub">78 Picture Words to Read &amp; Discover!</div>
    </div>
    <div class="grid">{main_grid}</div>
    {last_row}
    <div class="mini-footer" style="color:#14532D;">
      <span>Hugs and Giggles</span><span>Play • Learn • Explore • Grow</span>
    </div>
    """
    return "Nursery", "7_Alphabet_A_to_Z_3_Objects_44x44in_300DPI.jpg", html_wrap("A to Z — 3 Objects Each", body, extra_css)


BUILDERS = [build_j7_hindi_swar, build_n7_az3]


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
    profile = tempfile.mkdtemp(prefix="hg_f2_")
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
                "--virtual-time-budget=10000",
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
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_f2_work_"))
    try:
        for idx, fn in enumerate(BUILDERS, start=1):
            folder, fname, html_text = fn()
            html_file = tmp_dir / f"f{idx}.html"
            html_file.write_text(html_text, encoding="utf-8")
            if mode == "preview":
                out_png = SCRATCH_PREV / f"{idx:02d}_{fname.replace('.jpg', '_PREVIEW.png')}"
                run_chrome(browser, html_file, out_png, dsf=1, timeout_s=90)
                print(f"PREVIEW {idx}/2: {out_png.name}", flush=True)
            else:
                raw_png = tmp_dir / f"raw_{idx}.png"
                run_chrome(browser, html_file, raw_png, dsf=4, timeout_s=150)
                with Image.open(raw_png) as raw:
                    hi = raw.convert("RGB").resize((13200, 13200), Image.Resampling.LANCZOS)
                    dest = ROOT_DIR / folder / fname
                    hi.save(dest, "JPEG", quality=92, subsampling=0, dpi=(300, 300), optimize=True)
                    print(f"EXPORT {idx}/2 -> {folder}/{fname} | 13200x13200 @ 300 DPI | {dest.stat().st_size/1024/1024:.2f} MB", flush=True)
                if raw_png.exists():
                    raw_png.unlink()
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
