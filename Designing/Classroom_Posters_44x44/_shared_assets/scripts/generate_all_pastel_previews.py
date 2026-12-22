"""Generate lightweight 700x700 px SOFT PASTEL background previews for:
  - Nursery (7 posters)
  - Junior KG (7 posters)
  - Senior KG (6 posters)
  - Softened pastel refresh of the 6 Interactive Visual-Game previews

Creates 1 single WhatsApp-ready comparison sheet per class + 1 master gallery:
  Designing/Classroom_Posters_44x44/_Pastel_Previews/OPEN_ALL_PASTEL_PREVIEWS.html

Leaves ALL existing 300 DPI final JPGs 100% untouched until Founder approves!
"""
import importlib.util
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent.parent          # Designing/Classroom_Posters_44x44
SHARED_DIR = ROOT_DIR / "_shared_assets"
PASTEL_ROOT = ROOT_DIR / "_Pastel_Previews"
INT_DIR = ROOT_DIR / "_Interactive_Previews"
PASTEL_ROOT.mkdir(parents=True, exist_ok=True)


def load_mod(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPT_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


b2 = load_mod("b2", "generate_batch2_posters.py")
b3 = load_mod("b3", "generate_batch3_posters.py")
f2 = load_mod("f2", "generate_final_2_posters.py")
ip = load_mod("ip", "generate_interactive_previews.py")


# ---------------------------------------------------------------------------
# Universal Soft Pastel Background Tints (Light Yellow, Light Blue, Light Pink,
# Light Lavender, Soft Mint, Soft Peach — calm, cohesive, clearly colourful!)
# ---------------------------------------------------------------------------
def apply_pastel_bg(html: str, kind: str) -> str:
    # Remove white/cream canvas fills and apply rich soft pastel washes
    palettes = {
        "yellow": "linear-gradient(170deg, #FFF3B0 0%, #FFF7CA 52%, #FFEFA3 100%)",
        "blue": "linear-gradient(170deg, #CBEBFF 0%, #DEF3FF 52%, #C5E8FF 100%)",
        "pink": "linear-gradient(170deg, #FFE0EC 0%, #FFECF3 52%, #FFD8E6 100%)",
        "lavender": "linear-gradient(170deg, #EAE0FF 0%, #F2EBFF 52%, #E2D4FF 100%)",
        "mint": "linear-gradient(170deg, #D5F5DF 0%, #E6FBEA 52%, #C9F0D6 100%)",
        "peach": "linear-gradient(170deg, #FFE4D1 0%, #FFF0E5 52%, #FFDAC2 100%)",
        "space": "linear-gradient(145deg, #2D2A5E 0%, #3E3A7A 52%, #2B3B6E 100%)",
    }
    bg_css = palettes[kind]

    # Watercolor image posters (multiply soft pastel tint preserving hand-painted texture!)
    if 'class="bg"' in html and ("bg_patterns.jpg" in html or "bg_fruits.jpg" in html or "bg_veg.jpg" in html):
        tints = {
            "blue": "linear-gradient(180deg, rgba(168,220,255,0.44) 0%, rgba(255,216,228,0.28) 44%, rgba(164,234,196,0.34) 76%, rgba(120,216,232,0.44) 100%)",
            "pink": "linear-gradient(180deg, rgba(255,204,224,0.56) 0%, rgba(255,222,232,0.50) 55%, rgba(255,198,218,0.58) 100%)",
            "yellow": "linear-gradient(180deg, rgba(255,238,158,0.50) 0%, rgba(220,248,198,0.40) 42%, rgba(152,226,172,0.34) 76%, rgba(196,142,102,0.22) 100%)",
            "lavender": "linear-gradient(180deg, rgba(214,194,255,0.48) 0%, rgba(255,214,234,0.44) 55%, rgba(206,228,255,0.46) 100%)",
        }
        tint = tints.get(kind, tints["pink"])
        html = html.replace(
            "</style>",
            f""".pastel-wash {{ position:absolute; inset:0; z-index:1; pointer-events:none; background:{tint}; mix-blend-mode:multiply; }}</style>""",
            1,
        )
        html = html.replace('<div class="canvas">', '<div class="canvas"><div class="pastel-wash"></div>', 1)
        return html

    # Replace .canvas { background: ...; } block cleanly
    html = re.sub(
        r"\.canvas\s*\{[^}]*\}",
        f".canvas {{ position: relative; width: 1200px; height: 1200px; overflow: hidden; background: {bg_css}; }}",
        html,
        count=1,
    )
    return html


def soften_interactive_accents(html: str) -> str:
    """Replace bright/punchy interactive accents with softer calming pastel tones."""
    swaps = [
        ("#E11D48", "#E36B88"),
        ("#0284C7", "#5EA8DC"),
        ("#7C3AED", "#9B7BE0"),
        ("#15803D", "#5DAE79"),
        ("#16A34A", "#68B884"),
        ("#EF4444", "#EA7777"),
        ("#F97316", "#F29D5C"),
        ("#EC4899", "#E682B4"),
        ("#8B5CF6", "#A488E8"),
        ("#0EA5E9", "#69B6E8"),
        ("#2563EB", "#6D9AE8"),
        ("#DC2626", "#E27676"),
        ("#EA580C", "#EE9458"),
        ("#D97706", "#E4A44D"),
        ("#CA8A04", "#DFB343"),
        ("#14B8A6", "#64C7BA"),
        ("#EAB308", "#ECC64D"),
        ("#FB7185", "#F399A8"),
        ("#6366F1", "#8C93E8"),
        ("#A855F7", "#B885EB"),
        ("background: #0D2B6B;", "background: #4B5D96;"),
        ("border: 4px solid #F97316;", "border: 4px solid #F2A874;"),
    ]
    for a, b in swaps:
        html = html.replace(a, b)
    return html


# Also include Playgroup's Veg mural preview for Nursery (starred Vegetables *)
pg_v2 = load_mod("pg_v2", "generate_playgroup_creative_previews.py")
pg_v2.ITEMS_DIR = SHARED_DIR / "items"
pg_v2.BG_DIR = SHARED_DIR / "mural_bgs"
pg_v2.LOGO_NO_R = ROOT_DIR.parent.parent / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
pg_v2.BOY_PNG = ROOT_DIR.parent.parent / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
pg_v2.GIRL_PNG = ROOT_DIR.parent.parent / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"


def get_jobs():
    nursery = [
        ("1_Patterns_and_Mountains.jpg", "1. Patterns & Mountains (Light Blue)", b2.build_n1_patterns()[1], "blue"),
        ("2_Numbers_1_to_50.jpg", "2. Numbers 1 to 50 (Light Yellow)", b2.build_n2_numbers50()[1], "yellow"),
        ("3_Big_and_Small.jpg", "3. Big & Small (Light Pink)", b2.build_n3_big_small()[1], "pink"),
        ("4_Colours_All_Around.jpg", "4. Colours All Around (Light Lavender)", b2.build_n4_colours()[1], "lavender"),
        ("5_Alphabet_Aa_to_Zz.jpg", "5. Capital & Small (Light Blue)", b2.build_n5_alpha_combined()[1], "blue"),
        ("6_Healthy_Vegetables.jpg", "6. Healthy Vegetables (Yellow-Mint)", pg_v2.build_6_vegetables()[1], "yellow"),
        ("7_Alphabet_A_to_Z_3_Words.jpg", "7. A to Z — 3 Words (Soft Peach)", f2.build_n7_az3()[2], "peach"),
    ]
    jrkg = [
        ("1_Alphabet_Aa_to_Zz.jpg", "1. Capital & Small (Light Blue)", b2.build_n5_alpha_combined()[1], "blue"),
        ("2_Flowers.jpg", "2. Beautiful Flowers (Light Pink)", b3.build_j1_flowers()[2], "pink"),
        ("3_Domestic_Animals.jpg", "3. Domestic Animals (Light Yellow)", b3.build_j2_domestic()[2], "yellow"),
        ("4_Wild_Animals.jpg", "4. Wild Animals (Soft Mint)", b3.build_j3_wild()[2], "mint"),
        ("5_Animals_and_Homes.jpg", "5. Animals & Homes (Soft Peach)", b3.build_j4_homes()[2], "peach"),
        ("6_Animals_and_Babies.jpg", "6. Animals & Babies (Light Pink)", b3.build_j5_babies()[2], "pink"),
        ("7_Hindi_Swar.jpg", "7. Hindi Swar (Light Lavender)", f2.build_j7_hindi_swar()[2], "lavender"),
    ]
    srkg = [
        ("1_Tables_2_to_5.jpg", "1. Times Tables 2–5 (Light Yellow)", b2.build_s1_tables()[1], "yellow"),
        ("2_Hindi_Varnmala.jpg", "2. Hindi Varnmala (Soft Peach)", b2.build_s2_varnmala()[1], "peach"),
        ("3_Sight_Words.jpg", "3. Sight Words (Light Blue)", b2.build_s3_sight_words()[1], "blue"),
        ("4_My_Body_Parts.jpg", "4. My Body Parts (Light Pink)", b2.build_s4_body_parts()[1], "pink"),
        ("5_Solar_System.jpg", "5. Solar System (Soft Pastel Space)", b2.build_s5_planets()[1], "space"),
        ("6_Means_of_Transport.jpg", "6. Means of Transport (Soft Blue-Sky)", b3.build_s6_transport()[2], "blue"),
    ]
    return {"Nursery": nursery, "Junior_KG": jrkg, "Senior_KG": srkg}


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
    profile = tempfile.mkdtemp(prefix="hg_ps_")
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
        Image.open(tmp_png).convert("RGB").save(out_jpg, "JPEG", quality=85, optimize=True)
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def make_sheet(title: str, saved: list[tuple[Path, str]], out_path: Path, cols: int = 3):
    cw, ch, pad, label_h = 520, 520, 22, 36
    rows = (len(saved) + cols - 1) // cols
    W = pad + cols * (cw + pad)
    H = 64 + rows * (ch + label_h + pad) + pad
    sheet = Image.new("RGB", (W, H), (245, 247, 250))
    draw = ImageDraw.Draw(sheet)
    try:
        f_title = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 26)
        f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 17)
    except Exception:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()
    draw.text((pad, 18), title, fill=(13, 43, 107), font=f_title)
    for i, (p, lbl) in enumerate(saved):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = 64 + r * (ch + label_h + pad)
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + cw, y + ch], outline=(210, 218, 230), width=2)
        draw.text((x + 4, y + ch + 8), lbl, fill=(30, 41, 59), font=f_lbl)
    sheet.save(out_path, "JPEG", quality=86, optimize=True)


def write_master_html():
    html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Hugs and Giggles — All Soft Pastel Previews</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: 'Segoe UI', Arial, sans-serif; background: #F1F5F9; padding: 26px 20px 60px; color: #0F172A; }
  .top { max-width: 1120px; margin: 0 auto 24px; text-align: center; }
  h1 { font-size: 26px; color: #0D2B6B; }
  p { margin-top: 6px; font-size: 14px; color: #475569; }
  .pill { display: inline-block; margin-top: 10px; background: #FEF3C7; color: #92400E; padding: 6px 16px; border-radius: 999px; font-size: 12px; font-weight: 700; border: 1px solid #FCD34D; }
  .list { max-width: 1120px; margin: 0 auto; display: flex; flex-direction: column; gap: 22px; }
  .sec { background: #fff; border-radius: 16px; padding: 18px; box-shadow: 0 6px 20px rgba(13,43,107,0.07); border: 1px solid #E2E8F0; }
  .sec h2 { font-size: 18px; color: #0D2B6B; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center; }
  .sec h2 a { font-size: 13px; color: #F97316; text-decoration: none; }
  .sec img { width: 100%; border-radius: 10px; display: block; border: 1px solid #E2E8F0; }
</style></head>
<body>
  <div class="top">
    <h1>Hugs and Giggles — Soft Pastel Poster Previews (All Programs)</h1>
    <p>Light Yellow • Light Blue • Light Pink • Light Lavender • Soft Mint • Soft Peach</p>
    <div class="pill">LOW-SIZE PREVIEW ONLY — Existing 300 DPI files untouched until Founder approves</div>
  </div>
  <div class="list">
    <div class="sec"><h2><span>1. Playgroup — 6 Soft Pastel Previews</span><a href="Playgroup/OPEN_PASTEL_PREVIEWS.html" target="_blank">Open Individual Zoom ↗</a></h2><img src="Playgroup/Playgroup_6_Pastel_Previews_Sheet.jpg"/></div>
    <div class="sec"><h2><span>2. Nursery — 7 Soft Pastel Previews</span><a href="Nursery/Nursery_Pastel_Previews_Sheet.jpg" target="_blank">Open Full Sheet ↗</a></h2><img src="Nursery/Nursery_Pastel_Previews_Sheet.jpg"/></div>
    <div class="sec"><h2><span>3. Junior KG — 7 Soft Pastel Previews</span><a href="Junior_KG/Junior_KG_Pastel_Previews_Sheet.jpg" target="_blank">Open Full Sheet ↗</a></h2><img src="Junior_KG/Junior_KG_Pastel_Previews_Sheet.jpg"/></div>
    <div class="sec"><h2><span>4. Senior KG — 6 Soft Pastel Previews</span><a href="Senior_KG/Senior_KG_Pastel_Previews_Sheet.jpg" target="_blank">Open Full Sheet ↗</a></h2><img src="Senior_KG/Senior_KG_Pastel_Previews_Sheet.jpg"/></div>
    <div class="sec"><h2><span>5. Interactive Visual-Game Posters (Soft Pastel Edition) — 6 Concepts</span><a href="../_Interactive_Previews/OPEN_INTERACTIVE_PREVIEWS.html" target="_blank">Open Individual Zoom ↗</a></h2><img src="../_Interactive_Previews/Interactive_Posters_Preview_Sheet.jpg"/></div>
  </div>
</body></html>"""
    (PASTEL_ROOT / "OPEN_ALL_PASTEL_PREVIEWS.html").write_text(html, encoding="utf-8")


def main():
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_allps_"))
    try:
        # 1. Refresh the 6 Interactive previews with even softer pastel tones
        int_saved = []
        for i, fn in enumerate(ip.BUILDERS, start=1):
            fname, label, html_text = fn()
            html_text = soften_interactive_accents(html_text)
            out_jpg = INT_DIR / fname
            render_700(browser, html_text, out_jpg, tmp_dir)
            int_saved.append((out_jpg, label))
            print(f"INTERACTIVE PASTEL {i}/6: {fname}", flush=True)
        ip.make_sheet(int_saved, INT_DIR / "Interactive_Posters_Preview_Sheet.jpg")
        ip.write_viewer(int_saved)

        # 2. Render Nursery, Junior_KG & Senior_KG soft pastel previews
        for cls_name, items in get_jobs().items():
            cls_dir = PASTEL_ROOT / cls_name
            cls_dir.mkdir(parents=True, exist_ok=True)
            saved = []
            for i, (fname, lbl, html_text, kind) in enumerate(items, start=1):
                patched = apply_pastel_bg(html_text, kind)
                out_jpg = cls_dir / fname
                render_700(browser, patched, out_jpg, tmp_dir)
                saved.append((out_jpg, lbl))
                print(f"{cls_name} {i}/{len(items)}: {fname}", flush=True)
            sheet_p = cls_dir / f"{cls_name}_Pastel_Previews_Sheet.jpg"
            make_sheet(f"{cls_name.replace('_', ' ')} — Soft Pastel Background Previews (Low-Size Draft)", saved, sheet_p, cols=3)
            print(f"SHEET READY: {sheet_p.name} ({sheet_p.stat().st_size/1024:.0f} KB)", flush=True)

        write_master_html()
        print("MASTER GALLERY READY: OPEN_ALL_PASTEL_PREVIEWS.html", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
