"""
Fast, zero-clipping 300 DPI exporter for the 3 × Office Glass Murals (44 × 44 in, 13,200 × 13,200 px).
Pre-blends watercolor art & botanical meadows onto warm cream via Pillow so Chrome emits a lean
pure-vector PDF (zero CSS mix-blend-mode / mask-image / grain bottlenecks), then pypdfium2
rasterizes exact 13,200 × 13,200 px @ 300 DPI JPGs in seconds!
"""

import html
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import pypdfium2 as pdfium

# Reuse design constants & SVG helpers from generate_3_glass_44x44.py
import sys
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
import generate_3_glass_44x44 as g

WORK_DIR = Path(r"C:\Users\Dell\.gemini\antigravity\brain\54ce6cb7-859f-4879-b3bc-b30b529c0b3e\scratch\hg_glass_baked")
WORK_DIR.mkdir(parents=True, exist_ok=True)

CREAM_BG = (249, 245, 234)  # #F9F5EA matches approved preview seamlessly
TARGET_PX = 13200           # Exact 44 in × 300 DPI
DPI = 300
CW, CH = 2400, 2400


def bake_tree(src_path: Path, out_path: Path, target_w: int = 2400) -> Path:
    """Multiply-blend watercolor tree onto #F9F5EA cream with soft elliptical edge feather."""
    src = Image.open(src_path).convert("RGB")
    ratio = target_w / src.width
    src = src.resize((target_w, int(round(src.height * ratio))), Image.Resampling.LANCZOS)
    w, h = src.size

    bg = Image.new("RGB", (w, h), CREAM_BG)
    blended = ImageChops.multiply(src, bg)

    # Smooth elliptical feather mask (matches CSS radial-gradient ellipse 52% 52%)
    mask = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(mask)
    dr.ellipse((int(w * 0.04), int(h * 0.04), int(w * 0.96), int(h * 0.96)), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius=int(min(w, h) * 0.06)))

    out = Image.composite(blended, bg, mask)
    out.save(out_path, "JPEG", quality=95, subsampling=0)
    return out_path


def bake_meadow_strip(slices: list[Path], out_path: Path, w: int, h: int, opacity: float = 0.72) -> Path:
    """Stitch 1 or 3 botanical slices onto cream with smooth top linear fade."""
    canvas = Image.new("RGB", (w, h), (255, 255, 255))
    sw = w // len(slices)
    for i, sp in enumerate(slices):
        im = Image.open(sp).convert("RGB")
        # Cover fit aligned bottom
        scale = max(sw / im.width, h / im.height)
        nw, nh = int(round(im.width * scale)), int(round(im.height * scale))
        im = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = (nw - sw) // 2
        y0 = nh - h
        crop = im.crop((x0, max(0, y0), x0 + sw, max(0, y0) + h))
        canvas.paste(crop, (i * sw, 0))

    bg = Image.new("RGB", (w, h), CREAM_BG)
    blended = ImageChops.multiply(canvas, bg)

    # Vertical alpha gradient (transparent top → opacity bottom)
    grad = Image.new("L", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        if t < 0.02:
            a = 0.0
        elif t < 0.44:
            a = (t - 0.02) / 0.42
        else:
            a = 1.0
        grad.putpixel((0, y), int(round(a * opacity * 255)))
    mask = grad.resize((w, h))

    out = Image.composite(blended, bg, mask)
    out.save(out_path, "JPEG", quality=95, subsampling=0)
    return out_path


def bake_arch(src_path: Path, out_path: Path, target_w: int = 1600) -> Path:
    """Multiply-blend temple arch onto cream with smooth bottom linear fade."""
    src = Image.open(src_path).convert("RGB")
    ratio = target_w / src.width
    src = src.resize((target_w, int(round(src.height * ratio))), Image.Resampling.LANCZOS)
    w, h = src.size

    bg = Image.new("RGB", (w, h), (251, 247, 238))  # matches #FBF7EE inside arch column
    blended = ImageChops.multiply(src, bg)

    grad = Image.new("L", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        if t <= 0.69:
            a = 1.0
        elif t >= 0.88:
            a = 0.0
        else:
            a = 1.0 - (t - 0.69) / (0.88 - 0.69)
        grad.putpixel((0, y), int(round(a * 255)))
    mask = grad.resize((w, h))

    out = Image.composite(blended, bg, mask)
    out.save(out_path, "JPEG", quality=95, subsampling=0)
    return out_path


def build_common_css() -> str:
    return f"""
  @page {{ size: {CW}px {CH}px; margin: 0; }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {CW}px;
    height: {CH}px;
    overflow: hidden;
    background: #F9F5EA;
    font-family: 'Inter', sans-serif;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  .canvas {{
    position: relative;
    width: {CW}px;
    height: {CH}px;
    background: #F9F5EA;
    overflow: hidden;
  }}
  .frame-outer {{
    position: absolute;
    inset: 46px;
    border: 3px solid #C89B4D;
    border-radius: 22px;
    z-index: 20;
  }}
  .frame-inner {{
    position: absolute;
    inset: 62px;
    border: 1.5px solid #D9B97E;
    border-radius: 14px;
    z-index: 20;
  }}
  .corner {{ position: absolute; z-index: 21; }}
  .c-tl {{ left: 38px; top: 38px; }}
  .c-tr {{ right: 38px; top: 38px; }}
  .c-bl {{ left: 38px; bottom: 38px; }}
  .c-br {{ right: 38px; bottom: 38px; }}
  .top-brand {{
    position: absolute;
    left: 110px;
    right: 110px;
    top: 94px;
    height: 150px;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 44px;
    z-index: 15;
  }}
  .brand-line {{
    flex: 1;
    height: 2px;
    background: linear-gradient(90deg, #F9F5EA, #CFA65E);
  }}
  .brand-line.right {{
    background: linear-gradient(90deg, #CFA65E, #F9F5EA);
  }}
  .brand-diamond {{
    width: 10px;
    height: 10px;
    background: #CFA65E;
    transform: rotate(45deg);
    flex-shrink: 0;
  }}
  .brand-logo-wrap {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    flex-shrink: 0;
  }}
  .brand-logo-wrap img {{
    width: 390px;
    height: auto;
    display: block;
  }}
  .brand-motto-top {{
    font-family: 'Inter', sans-serif;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 0.14em;
    color: #5C4938;
    text-transform: uppercase;
  }}
"""


def build_tree_html(cfg: dict, baked_tree: Path, baked_meadow: Path) -> str:
    logo_uri = g.LOGO_PATH.as_uri()
    sanskrit_html = "".join(f'<div class="sk-line">{html.escape(l)}</div>' for l in cfg["sanskrit_lines"])
    translit_html = "".join(f'<div class="tr-line">{html.escape(l)}</div>' for l in cfg["translit_lines"])
    english_html = "".join(f'<div class="en-line">{html.escape(l)}</div>' for l in cfg["english_lines"])

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link href="https://fonts.googleapis.com/css2?family=Dancing+Script:wght@700&family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400;1,500&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet"/>
<style>
{build_common_css()}
  .tree-wrap {{
    position: absolute;
    left: 20px;
    top: 325px;
    width: 1600px;
    height: 1590px;
    z-index: 4;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .tree-wrap img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .bottom-meadow-full {{
    position: absolute;
    left: 48px;
    right: 48px;
    bottom: 48px;
    height: 365px;
    z-index: 5;
  }}
  .bottom-meadow-full img {{
    width: 100%;
    height: 100%;
    display: block;
    object-fit: cover;
    object-position: center bottom;
  }}
  .quote-col {{
    position: absolute;
    right: 120px;
    top: 390px;
    width: 720px;
    height: 1470px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    z-index: 12;
  }}
  .sk-block {{ margin-bottom: 42px; }}
  .sk-line {{
    font-family: 'Noto Serif Devanagari', serif;
    font-size: 112px;
    font-weight: 700;
    line-height: 1.38;
    color: #341D11;
    white-space: nowrap;
  }}
  .tr-block {{ margin-bottom: 44px; }}
  .tr-line {{
    font-family: 'Inter', sans-serif;
    font-size: 46px;
    font-weight: 500;
    font-style: italic;
    line-height: 1.36;
    color: #5E402C;
    white-space: nowrap;
  }}
  .lotus-div {{ margin-bottom: 48px; }}
  .en-block {{ margin-bottom: 8px; }}
  .en-line {{
    font-family: 'Inter', sans-serif;
    font-size: 68px;
    font-weight: 600;
    line-height: 1.24;
    color: #341D11;
    letter-spacing: -0.015em;
  }}
  .script-accent {{
    font-family: 'Dancing Script', cursive;
    font-size: 158px;
    font-weight: 700;
    line-height: 1.05;
    color: {cfg['script_color']};
    margin-top: 6px;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="top-brand">
      <span class="brand-line"></span>
      <span class="brand-diamond"></span>
      <div class="brand-logo-wrap">
        <img src="{logo_uri}" alt="Hugs and Giggles"/>
        <div class="brand-motto-top">Play &bull; Learn &bull; Explore &bull; Grow</div>
      </div>
      <span class="brand-diamond"></span>
      <span class="brand-line right"></span>
    </div>
    <div class="tree-wrap"><img src="{baked_tree.as_uri()}" alt=""/></div>
    <div class="quote-col">
      <div class="sk-block">{sanskrit_html}</div>
      <div class="tr-block">{translit_html}</div>
      <div class="lotus-div">{g.lotus_divider_svg(cfg['accent_gold'], cfg['script_color'], width=280)}</div>
      <div class="en-block">{english_html}</div>
      <div class="script-accent">{html.escape(cfg['script_word'])}</div>
    </div>
    <div class="bottom-meadow-full"><img src="{baked_meadow.as_uri()}" alt=""/></div>
    <div class="frame-outer"></div>
    <div class="frame-inner"></div>
    <div class="corner c-tl">{g.corner_ornament_svg("#C89B4D", "rotate(0deg)")}</div>
    <div class="corner c-tr">{g.corner_ornament_svg("#C89B4D", "rotate(90deg)")}</div>
    <div class="corner c-bl">{g.corner_ornament_svg("#C89B4D", "rotate(-90deg)")}</div>
    <div class="corner c-br">{g.corner_ornament_svg("#C89B4D", "rotate(180deg)")}</div>
  </div>
</body>
</html>"""


def build_glass3_html(baked_arches: list[Path], baked_gardens: list[Path]) -> str:
    logo_uri = g.LOGO_PATH.as_uri()
    col_w = 696
    art_w = 668
    art_h = int(round(art_w * 1344 / 756))
    art_top = 42

    cols_html = ""
    for i, p in enumerate(g.MANTRA_PANELS):
        om_center_y = art_top + art_h * (p["om_top_pct"] / 100.0)
        sanskrit_html = "".join(f'<div class="m-sk">{html.escape(l)}</div>' for l in p["sanskrit_lines"])
        translit_html = "".join(f'<div class="m-tr">{html.escape(l)}</div>' for l in p["translit_lines"])
        gold = p["border_gold"]

        cols_html += f"""
        <div class="m-col" style="--gold:{gold}; --accent:{p['accent']};">
          <div class="m-sub-frame"></div>
          <div class="m-arch-wrap" style="top:{art_top}px; width:{art_w}px; height:{art_h}px;">
            <img src="{baked_arches[i].as_uri()}" alt=""/>
          </div>
          <div class="m-om-halo" style="top:{om_center_y:.1f}px; width:{p['om_halo_px']}px; height:{p['om_halo_px']}px;"></div>
          <div class="m-om" style="top:{om_center_y - 2:.1f}px; font-size:{p['om_size_px']}px;">ॐ</div>
          <div class="m-text-zone">
            <div class="m-eyebrow-row">
              <span class="m-eb-line"></span>
              <span class="m-eyebrow">{html.escape(p['eyebrow'])}</span>
              <span class="m-eb-line right"></span>
            </div>
            <div class="m-sk-block" style="font-size:{p['sanskrit_px']}px;">{sanskrit_html}</div>
            <div class="m-div">{g.lotus_divider_svg(gold, p['accent_soft'], width=176)}</div>
            <div class="m-tr-block">{translit_html}</div>
            <div class="m-meaning-wrap"><div class="m-meaning">{p['meaning_html']}</div></div>
          </div>
          <div class="m-garden-wrap"><img src="{baked_gardens[i].as_uri()}" alt=""/></div>
        </div>"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Noto+Serif+Devanagari:wght@600;700&display=swap" rel="stylesheet"/>
<style>
{build_common_css()}
  .triptych-row {{
    position: absolute;
    left: 108px;
    right: 108px;
    top: 288px;
    bottom: 102px;
    display: flex;
    align-items: stretch;
    justify-content: space-between;
    gap: 48px;
    z-index: 6;
  }}
  .m-col {{
    position: relative;
    width: {col_w}px;
    background: #FBF7EE;
    border-radius: 16px;
    overflow: hidden;
  }}
  .m-sub-frame {{
    position: absolute;
    inset: 14px;
    border: 2px solid var(--gold);
    border-radius: 12px;
    z-index: 12;
  }}
  .m-arch-wrap {{
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
    z-index: 3;
  }}
  .m-arch-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }}
  .m-om-halo {{
    position: absolute;
    left: 50%;
    transform: translate(-50%, -50%);
    border-radius: 50%;
    background: radial-gradient(circle, #FFF8DE 0%, #FBEBC0 55%, #FBF7EE 74%);
    z-index: 4;
  }}
  .m-om {{
    position: absolute;
    left: 50%;
    transform: translate(-50%, -50%);
    font-family: 'Noto Serif Devanagari', serif;
    font-weight: 700;
    line-height: 1;
    color: #B47B1E;
    z-index: 5;
  }}
  .m-text-zone {{
    position: absolute;
    left: 34px;
    right: 34px;
    top: 970px;
    bottom: 295px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    z-index: 10;
  }}
  .m-eyebrow-row {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 12px;
    margin-bottom: 26px;
    width: 100%;
  }}
  .m-eb-line {{ width: 44px; height: 1.5px; background: var(--gold); }}
  .m-eyebrow {{
    font-family: 'Inter', sans-serif;
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: var(--accent);
    white-space: nowrap;
  }}
  .m-sk-block {{
    font-family: 'Noto Serif Devanagari', serif;
    font-weight: 700;
    line-height: 1.56;
    color: #341D11;
    margin-bottom: 24px;
  }}
  .m-sk {{ white-space: nowrap; }}
  .m-div {{ margin-bottom: 22px; display: flex; justify-content: center; }}
  .m-tr-block {{ margin-bottom: 28px; }}
  .m-tr {{
    font-family: 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 500;
    line-height: 1.58;
    color: #5E402C;
    white-space: nowrap;
  }}
  .m-meaning-wrap {{
    max-width: 520px;
    padding: 16px 24px;
    border-top: 1.5px solid #D9B97E;
    border-bottom: 1.5px solid #D9B97E;
  }}
  .m-meaning {{
    font-family: 'Inter', sans-serif;
    font-size: 23px;
    font-weight: 500;
    font-style: italic;
    line-height: 1.48;
    color: var(--accent);
  }}
  .m-garden-wrap {{
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    height: 330px;
    z-index: 4;
  }}
  .m-garden-wrap img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center bottom;
    display: block;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="top-brand">
      <span class="brand-line"></span>
      <span class="brand-diamond"></span>
      <div class="brand-logo-wrap">
        <img src="{logo_uri}" alt="Hugs and Giggles"/>
        <div class="brand-motto-top">Play &bull; Learn &bull; Explore &bull; Grow</div>
      </div>
      <span class="brand-diamond"></span>
      <span class="brand-line right"></span>
    </div>
    <div class="triptych-row">{cols_html}</div>
    <div class="frame-outer"></div>
    <div class="frame-inner"></div>
    <div class="corner c-tl">{g.corner_ornament_svg("#C89B4D", "rotate(0deg)")}</div>
    <div class="corner c-tr">{g.corner_ornament_svg("#C89B4D", "rotate(90deg)")}</div>
    <div class="corner c-bl">{g.corner_ornament_svg("#C89B4D", "rotate(-90deg)")}</div>
    <div class="corner c-br">{g.corner_ornament_svg("#C89B4D", "rotate(180deg)")}</div>
  </div>
</body>
</html>"""


def render_fast_300dpi(browser: Path, html_str: str, out_jpg: Path) -> None:
    t0 = time.time()
    tmp_pdf = WORK_DIR / (out_jpg.stem + ".pdf")
    tmp_pdf.unlink(missing_ok=True)
    out_jpg.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(html_str)
        tmp_html = Path(f.name)
    try:
        cmd = [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=8000",
            f"--print-to-pdf={tmp_pdf}",
            tmp_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if not tmp_pdf.exists():
            raise RuntimeError(f"PDF failed: {res.stderr}")
        t1 = time.time()
        doc = pdfium.PdfDocument(str(tmp_pdf))
        page = doc[0]
        pw, _ = page.get_size()
        scale = TARGET_PX / pw
        im = page.render(scale=scale, may_draw_forms=False).to_pil().convert("RGB")
        doc.close()
        t2 = time.time()
        if im.size != (TARGET_PX, TARGET_PX):
            im = im.resize((TARGET_PX, TARGET_PX), Image.Resampling.LANCZOS)
        im.save(out_jpg, "JPEG", quality=93, subsampling=0, dpi=(DPI, DPI))
        t3 = time.time()
        mb = out_jpg.stat().st_size / 1048576
        print(f"  [SAVED] {out_jpg.name} | {im.size} | {mb:.2f} MB | pdf={t1-t0:.1f}s render={t2-t1:.1f}s save={t3-t2:.1f}s")
        # Save verification thumbnail in scratch
        thumb = WORK_DIR.parent / f"verify_FINAL_{out_jpg.name}"
        im.resize((1100, 1100), Image.Resampling.LANCZOS).save(thumb, "JPEG", quality=90)
    finally:
        tmp_html.unlink(missing_ok=True)


def main():
    print("1) Pre-blending watercolor assets onto warm cream...")
    t0 = time.time()
    t1 = bake_tree(g.TREE_1_PATH, WORK_DIR / "tree1.jpg")
    t2 = bake_tree(g.TREE_2_PATH, WORK_DIR / "tree2.jpg")
    slices = [g.MANTRA_ASSETS / f"_garden_slice_{i}.jpg" for i in (1, 2, 3)]
    meadow_full = bake_meadow_strip(slices, WORK_DIR / "meadow_full.jpg", 2304, 365, opacity=0.72)
    arches = [
        bake_arch(g.MANTRA_ASSETS / p["art"], WORK_DIR / f"arch_{p['id']}.jpg")
        for p in g.MANTRA_PANELS
    ]
    gardens = [
        bake_meadow_strip([g.MANTRA_ASSETS / p["garden_slice"]], WORK_DIR / f"garden_{p['id']}.jpg", 1044, 495, opacity=0.92)
        for p in g.MANTRA_PANELS
    ]
    print(f"   Baked all assets in {time.time()-t0:.1f}s")

    browser = g.find_browser()
    print("2) Rendering all 3 FINAL 44×44 in @ 300 DPI (13,200×13,200 px) JPGs...")
    render_fast_300dpi(browser, build_tree_html(g.TREE_GLASSES[0], t1, meadow_full), BASE_DIR / "Glass_1_Creativity_Joy_44x44_300DPI.jpg")
    render_fast_300dpi(browser, build_tree_html(g.TREE_GLASSES[1], t2, meadow_full), BASE_DIR / "Glass_2_Learning_Growth_44x44_300DPI.jpg")
    render_fast_300dpi(browser, build_glass3_html(arches, gardens), BASE_DIR / "Glass_3_Spiritual_Mantras_44x44_300DPI.jpg")

    # Clean up stale temp PDF in output folder if any
    for stale in BASE_DIR.glob("*.tmp.pdf"):
        stale.unlink(missing_ok=True)
    print("ALL DONE!")


if __name__ == "__main__":
    main()
