"""Generate lightweight 700x700 px SOFT PASTEL background previews for Playgroup (6 posters)
WITHOUT touching any existing 300 DPI final files!

Also creates a single 1800x1200 side-by-side comparison JPG (Playgroup_6_Pastel_Previews_Sheet.jpg)
for easy WhatsApp sharing + 1-click OPEN_PASTEL_PREVIEWS.html.
"""
import importlib.util
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPT_DIR.parent.parent          # Designing/Classroom_Posters_44x44
SHARED_DIR = ROOT_DIR / "_shared_assets"
WORKSPACE_DIR = ROOT_DIR.parent.parent
OUT_DIR = ROOT_DIR / "_Pastel_Previews" / "Playgroup"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original V2 generator cleanly and point its paths to _shared_assets
spec = importlib.util.spec_from_file_location("pg_v2", SCRIPT_DIR / "generate_playgroup_creative_previews.py")
pg_v2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg_v2)

pg_v2.WORKSPACE_DIR = WORKSPACE_DIR
pg_v2.ITEMS_DIR = SHARED_DIR / "items"
pg_v2.BG_DIR = SHARED_DIR / "mural_bgs"
pg_v2.LOGO_NO_R = WORKSPACE_DIR / "Designing" / "Name_Display_Board_50x4ft" / "assets" / "logo_top_noR.png"
pg_v2.BOY_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_boy_clean.png"
pg_v2.GIRL_PNG = WORKSPACE_DIR / "Designing" / "Free_Admission_Kit_Pack" / "assets" / "orig_girl_clean.png"

# Soft Pastel Background Overrides (unmistakably colourful, yet calm & soothing!)
# 1. Alphabet A-Z   -> Soft Pastel Light Yellow + sunny cream-blue glow
# 2. Count 1 to 10  -> Soft Pastel Light Blue sky + richer pastel yellow/peach/lavender/mint hills
# 3. Shapes         -> Soft Pastel Light Lavender
# 4. Trace & Play   -> Soft Pastel Light Blue / Aqua watercolor wash
# 5. Yummy Fruits   -> Soft Pastel Light Pink / Blush watercolor wash
# 6. Vegetables     -> Soft Pastel Butter-Yellow + Fresh Mint pastel watercolor wash

PATCHES = [
    # 1. Alphabet A to Z — Soft Pastel Light Yellow
    (
        "1_Alphabet_A_to_Z_Pastel_PREVIEW.jpg",
        "1. Alphabet A to Z (Light Yellow)",
        pg_v2.build_1_alphabet,
        [
            (
                """    .canvas {
      background:
        radial-gradient(circle at 12% 18%, rgba(254,240,138,0.65) 0%, transparent 40%),
        radial-gradient(circle at 88% 14%, rgba(186,230,253,0.65) 0%, transparent 42%),
        linear-gradient(180deg, #E8F6FF 0%, #FFFDF2 45%, #FFF8E1 86%, #DCFCE7 100%);
    }""",
                """    .canvas {
      background:
        radial-gradient(circle at 14% 16%, rgba(255,232,122,0.85) 0%, transparent 42%),
        radial-gradient(circle at 86% 14%, rgba(255,214,228,0.55) 0%, transparent 40%),
        linear-gradient(180deg, #FFF3B0 0%, #FFF6C7 48%, #FFEFA3 86%, #C8F2D1 100%);
    }""",
            ),
            ('fill="#BBF7D0"', 'fill="#A7ECBA"'),
            ('fill="#86EFAC"', 'fill="#86E3A5"'),
        ],
    ),
    # 2. Count 1 to 10 — Soft Pastel Light Blue + Pastel Rainbow Hills
    (
        "2_Count_1_to_10_Pastel_PREVIEW.jpg",
        "2. Count 1 to 10 (Light Blue & Pastel Hills)",
        pg_v2.build_2_numbers,
        [
            ('<rect width="1200" height="1200" fill="#E6F4FE"/>', '<rect width="1200" height="1200" fill="#C9E9FF"/>'),
            ('fill="#FFF7D6"', 'fill="#FFF0B0"'),
            ('fill="#FFE8DC"', 'fill="#FFD4C8"'),
            ('fill="#F0E8FF"', 'fill="#DFD0FF"'),
            ('fill="#DCFCE7"', 'fill="#C3F2D2"'),
            ('fill="#86EFAC" opacity="0.65"', 'fill="#8BE3A9" opacity="0.8"'),
        ],
    ),
    # 3. Shapes All Around — Soft Pastel Light Lavender
    (
        "3_Shapes_All_Around_Pastel_PREVIEW.jpg",
        "3. Shapes All Around (Light Lavender)",
        pg_v2.build_3_shapes,
        [
            (
                ".canvas { background: #FCF8F1; }",
                """.canvas {
      background:
        radial-gradient(circle at 12% 16%, rgba(216,196,255,0.75) 0%, transparent 42%),
        radial-gradient(circle at 88% 82%, rgba(255,212,232,0.55) 0%, transparent 42%),
        linear-gradient(160deg, #EFE5FF 0%, #E7DAFF 52%, #F3E8FF 100%);
    }""",
            ),
            ('opacity: 0.52;', 'opacity: 0.78;'),
        ],
    ),
    # 4. Trace & Play Lines — Soft Pastel Light Blue / Aqua watercolor tint
    (
        "4_Trace_and_Play_Lines_Pastel_PREVIEW.jpg",
        "4. Trace & Play Lines (Light Blue Pastel)",
        pg_v2.build_4_patterns,
        [
            (
                ".pt-bg {",
                """.pt-pastel-tint {
      position: absolute; inset: 0; z-index: 1; pointer-events: none;
      background: linear-gradient(180deg, rgba(168,220,255,0.42) 0%, rgba(255,216,228,0.28) 44%, rgba(164,234,196,0.34) 76%, rgba(120,216,232,0.42) 100%);
      mix-blend-mode: multiply;
    }
    .pt-bg {""",
            ),
            (
                '<img class="pt-bg"',
                '<div class="pt-pastel-tint"></div><img class="pt-bg"',
            ),
        ],
    ),
    # 5. Yummy Fruits — Soft Pastel Light Pink watercolor wash
    (
        "5_Yummy_Fruits_Pastel_PREVIEW.jpg",
        "5. Yummy Fruits (Light Pink Pastel)",
        pg_v2.build_5_fruits,
        [
            (
                ".fr-bg {",
                """.fr-pastel-tint {
      position: absolute; inset: 0; z-index: 1; pointer-events: none;
      background:
        radial-gradient(circle at 20% 25%, rgba(255,190,214,0.52) 0%, transparent 55%),
        radial-gradient(circle at 80% 75%, rgba(255,210,190,0.48) 0%, transparent 55%),
        linear-gradient(180deg, rgba(255,208,224,0.55) 0%, rgba(255,222,232,0.52) 55%, rgba(255,204,220,0.58) 100%);
      mix-blend-mode: multiply;
    }
    .fr-bg {""",
            ),
            (
                '<img class="fr-bg"',
                '<div class="fr-pastel-tint"></div><img class="fr-bg"',
            ),
            ('opacity: 0.65;', 'opacity: 0.35;'),
        ],
    ),
    # 6. Healthy Vegetables — Soft Pastel Light Yellow-Green & Sky
    (
        "6_Healthy_Vegetables_Pastel_PREVIEW.jpg",
        "6. Healthy Vegetables (Soft Pastel Yellow & Mint)",
        pg_v2.build_6_vegetables,
        [
            (
                ".vg-bg {",
                """.vg-pastel-tint {
      position: absolute; inset: 0; z-index: 1; pointer-events: none;
      background: linear-gradient(180deg, rgba(255,238,158,0.50) 0%, rgba(220,248,198,0.40) 42%, rgba(152,226,172,0.34) 76%, rgba(196,142,102,0.22) 100%);
      mix-blend-mode: multiply;
    }
    .vg-bg {""",
            ),
            (
                '<img class="vg-bg"',
                '<div class="vg-pastel-tint"></div><img class="vg-bg"',
            ),
        ],
    ),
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
    # Scale 1200x1200 layout cleanly down to 700x700 viewport for tiny crisp previews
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
    profile = tempfile.mkdtemp(prefix="hg_pastel_")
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


def make_sheet(saved_paths: list[tuple[Path, str]], out_path: Path):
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
    draw.text((pad, 20), "Playgroup — Soft Pastel Background Previews (Low-Size Draft for Approval)", fill=(13, 43, 107), font=f_title)
    for i, (p, lbl) in enumerate(saved_paths):
        r, c = divmod(i, 3)
        x = pad + c * (cw + pad)
        y = 66 + r * (ch + label_h + pad)
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x, y, x + cw, y + ch], outline=(210, 218, 230), width=2)
        draw.text((x + 4, y + ch + 8), lbl, fill=(30, 41, 59), font=f_lbl)
    sheet.save(out_path, "JPEG", quality=88, optimize=True)


def write_viewer(saved_paths: list[tuple[Path, str]]):
    cards = "\n".join(
        f'<div class="card"><a href="{p.name}" target="_blank"><img src="{p.name}" alt="{lbl}"/><div class="meta"><strong>{lbl}</strong><span>Zoom ↗</span></div></a></div>'
        for p, lbl in saved_paths
    )
    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Playgroup — Soft Pastel Previews</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #F1F5F9; color: #0F172A; padding: 24px 18px 50px; }}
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
    <h1>Playgroup — Soft Pastel Background Previews</h1>
    <p>Light Yellow • Light Blue • Light Lavender • Light Pink • Soft Yellow-Mint</p>
    <div class="pill">LOW-SIZE PREVIEW ONLY — Existing 300 DPI files untouched until Founder approves</div>
  </div>
  <div class="grid">{cards}</div>
</body></html>"""
    (OUT_DIR / "OPEN_PASTEL_PREVIEWS.html").write_text(html, encoding="utf-8")


def main():
    browser = find_browser()
    tmp_dir = Path(tempfile.mkdtemp(prefix="hg_pastel_work_"))
    saved = []
    try:
        for i, (out_name, label, builder, repls) in enumerate(PATCHES, start=1):
            _, html_text = builder()
            for old, new in repls:
                if old not in html_text:
                    print(f"WARN [{i}]: snippet not found: {old[:60]}", flush=True)
                html_text = html_text.replace(old, new)
            out_jpg = OUT_DIR / out_name
            render_700(browser, html_text, out_jpg, tmp_dir)
            kb = out_jpg.stat().st_size / 1024
            print(f"PREVIEW {i}/6: {out_name} ({kb:.0f} KB)", flush=True)
            saved.append((out_jpg, label))
        sheet_path = OUT_DIR / "Playgroup_6_Pastel_Previews_Sheet.jpg"
        make_sheet(saved, sheet_path)
        write_viewer(saved)
        print(f"SHEET READY: {sheet_path.name} ({sheet_path.stat().st_size/1024:.0f} KB)", flush=True)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
